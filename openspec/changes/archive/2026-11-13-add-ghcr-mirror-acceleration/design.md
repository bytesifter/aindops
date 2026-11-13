# Design

> 2026-11-13 观测轮实测改向：初稿 D3（certs.d 挂公共 ghcr 加速源）的可用性前提被实测推翻，方案改向 D7（PROXY 声明链激活）。决策演进如实保留（D3）。

## Context

机器域出网预处理能力（机器域标准 §4.3）已实现 `PROXY_ENABLE` 显式开关 + `configure-runtime` / `configure-buildkit` 的 systemd 代理 drop-in 注入（`NO_PROXY` 豁免本地 registry 与内网段：`NO_PROXY_LIST="127.0.0.1,localhost,${NODE_IP},${SERVICE_CIDR},${POD_SUBNET}"`、buildkit 侧含 RFC1918 三段）——运行期与构建期对本地 registry 恒直连，代理只影响公网出网。115 的 `115.env` 早已声明 `PROXY=http://192.168.31.4:10811`（`PROXY_ENABLE=off`：该端口在 101 实测不可达）。观测轮实测终局：ghcr.io 直连 blob 停摆（56 分钟零进展）、`ghcr.nju.edu.cn` 透传回源失败（两次各 ~20 分钟零产出）、`ghcr.m.daocloud.io` 匿名 403（`authentication required`）、旧 PROXY 端口 10811 refused；宿主 192.168.31.4 的 xray 混合入站 10808（SOCKS5+HTTP 双模式、监听全接口）在宿主与 115 LAN 双视角均实测可用（manifest 401 = 匿名预期）。动机与五链路证据见 proposal.md（Why）。执行面 `act` 机制闭集只有回收/停止类动词，配置供给的合法落点只有 provision 能力单元。

## Goals / Non-Goals

**Goals:**

- 115 的公网容器镜像出网（build 期第三方本地化拉取）经宿主 xray 代理可用，且随声明面版本化（`PROXY` / `PROXY_ENABLE` 两键）可复现
- 运行期与构建期对本地 registry 的直连不变量在代理激活路径下有静态守卫（防回归）
- 五链路实测证据落声明面注释与迭代 dev-notes，可考古

**Non-Goals:**

- 不扩 `act` 机制闭集（write / restart 不进回收面动词集）
- 不做镜像本体补齐：应用镜像（含第三方本地化）的生产归入口第三方段，机器域不生产应用制品（机器域标准 §五）
- 不改规范正文：出网事实声明义务（机器域标准 §三 / §4.3）与缺省值权威已覆盖本 change 全部规则面，零新增条文
- 不治理宿主 xray 自身（代理客户端是宿主桌面软件，非机器域供给对象；其可用性以声明面注释记录为环境事实）

## Decisions

- **D1 落点 = provision 能力单元（`configure-runtime` / `configure-buildkit` 既有代理注入），不扩 `act`**。备选「act 增 `fs:write` / `service:restart` 动词」——否决：act 是回收/收敛面（机器域标准 §4.2），配置供给是能力单元职责（§4.1）。代理激活零新代码：`PROXY_ENABLE=on` 即走既有 drop-in 注入路径，随段内既有 containerd / buildkitd 重启生效。
- **D2（撤销初稿的键流转方案）**：初稿拟新增 `ghcr_mirror` 键 + `AM_MACHINE_ENV_KEYS` 增 token + certs.d `ghcr.io/hosts.toml` 段——实测证明公共加速源当前均不可用（daocloud 匿名 403、nju 回源失败），配 mirror 反而每次 pull 先撞 403 再回落官方（净劣化）。三项全部撤销，defaults 与转发清单零改动。
- **D3 端点选型实测终局（原判据与结论，留档）**：原候选 `ghcr.m.daocloud.io`（握手 0.24s）/ `ghcr.nju.edu.cn`（握手 0.11s / HTTP 200）。实测结论：握手快 ≠ blob 可用——nju 两次 ~20 分钟零产出退出（透传缓存未命中回源慢），daocloud manifest HEAD 即 403（匿名透传收紧）。判据教训：**镜像源选型必须 blob 级实测，握手级数据无判别力**。
- **D4 `skip_specs: true`**：本仓 `openspec/` 不承载 specs（`./AGENTS.md` §六.9），本 change 无 spec 级行为变化。
- **D5 声明面只改 `115.env` 两键值 + 注释**：出网事实归机器声明面（机器域标准 §4.3）；端口修正（10811 → 10808，实测）与开关（off → on）都是该机事实的错正；注释记录五链路证据（环境事实纪律，`./AGENTS.md` §六.6：已核实事实）。
- **D6 上游边界**：上游 = 机器域标准 §4.3（出网事实声明与代理注入）、§4.5（本地 registry 为运行期/构建期唯一镜像来源——代理只改变公网链路，不变量不受影响）、`./norms/AGENTS-deploy.md` §九（机器声明面）。本 change 属声明面错正 + 防回归守卫档，无新技术方案层，显式标注该层不存在（`./norms/AGENTS-project.md` §6.3）。
- **D7 PROXY 声明链激活（改向后主决策）**：`PROXY=http://192.168.31.4:10808` + `PROXY_ENABLE=on`。备选比较：① certs.d mirror（初稿）——前提失效，撤销；② 一次性命令注入代理环境（不动声明面）——机器配置漂移，[禁止]（写动作一律经供给面）；③ 宿主中转（宿主拉镜像推 115）——宿主无容器运行时（无 docker / WSL / podman），不可行。选 D7：声明面版本化 + 既有供给路径 + `NO_PROXY` 豁免保障运行期不变量。

## Risks / Trade-offs

- [代理可用性依赖宿主桌面在线（xray 是宿主桌面软件）] → 影响面被 `NO_PROXY` 收窄到「build 期公网拉取」：运行期与构建期对本地 registry 恒直连，代理断不伤集群；声明面注释记录该依赖（环境事实）
- [代理客户端端口漂移（10811 → 10808 无告知）] → 声明面值修正后经供给幂等收敛；未来再漂移时供给失败给出可操作原因（drop-in 指向不可达代理 → containerd 出网报错，check 的出网段可判）
- [containerd / buildkitd 重启窗口] → 生效路径是 provision 供给轮（init 型幂等语义内），Pod 不杀、断连秒级；不在有在途 pull 的窗口执行（观测轮已确认无在途）
- [镜像源选型教训沉淀不足] → blob 级实测判据写入 D3 留档，替代「握手级选型」的反模式

## Migration Plan

- 生效：目标机经 `machine.sh provision --only ensure-runtime --machine 115`（含 `pre` 闭包；调用方按标准注入 defaults machine 段 env）重收 runtime 段
- 回滚：`115.env` 两键还原（`PROXY_ENABLE=off` / 旧端口注释）+ 重收同段，可逆、零数据迁移

## Open Questions

（无——链路选型已由五链路实测闭环）
