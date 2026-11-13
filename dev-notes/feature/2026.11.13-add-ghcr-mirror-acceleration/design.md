# 迭代技术方案：add-ghcr-mirror-acceleration

- 分支：feature/add-ghcr-mirror-acceleration
- 批次：2026.11.13

## 背景与约束

- 五链路实测终局（观测轮，2026-11-13）：ghcr.io 直连 blob 停摆（56 分钟零进展）、`ghcr.nju.edu.cn` 透传回源失败（两次各 ~20 分钟零产出）、`ghcr.m.daocloud.io` 匿名 403（`authentication required`）、旧 PROXY 端口 10811 refused、Windows 宿主直连同质无优势
- 可用链路：宿主 192.168.31.4 的 xray 混合入站 10808（SOCKS5+HTTP 双模式、`::` 全接口监听），宿主与 115 LAN 双视角 manifest 实测通（401 = 匿名预期）
- 既有机制边界：代理注入（containerd / buildkitd 的 systemd drop-in）是 `configure-runtime` / `configure-buildkit` 既有实现，`NO_PROXY` 已豁免本地 registry 与内网段；`act` 机制闭集只有回收/停止类动词，配置供给合法落点只有 provision 能力单元；机器域不生产应用制品（toolhive 补齐归入口第三方段语义，本迭代以应用面手工替身完成，经用户授权）

## 决策摘要

| 序号 | 决策 | 理由 | 备选与否决原因 |
|------|------|------|----------------|
| D1 | PROXY 声明链激活（`115.env` 两键值 + 供给生效） | 唯一实测可用链路；零代码改动（走既有注入路径） | certs.d 挂公共 mirror——前提失效（daocloud 403 / nju 失败），配了净劣化，撤销；命令行临时注入——机器配置漂移，[禁止]；宿主中转——宿主无容器运行时，不可行 |
| D2 | 撤销初稿的 `ghcr_mirror` 键 / 转发 token / certs.d 段 | 公共加速源当前均不可用，mirror 失败回落官方 = 每次 pull 先吃 403 延迟 | 保留为将来公共源恢复的加速层——未核实的可用性不进配置（AGENTS.md §六.6），且净劣化 |
| D3 | 不变量守卫以静态断言落 `tests/proxy-no-proxy-invariant.test.sh` | `NO_PROXY` 豁免面是运行期不变量的机器可判形态；护栏测试防回归 | 行为腿（真机断网验证直连）——成本高且 3.3 实拉已证；静态腿为主证（对齐机器域 observe-readonly 的静态主证形态） |
| D4 | 五链路证据落声明面注释 + change design（blob 级实测判据留档） | 环境事实纪律（已核实事实）；选型教训沉淀 | 只留会话记录——会话不可考古 |

## 关键取舍

- 代理可用性依赖宿主桌面在线（xray 是宿主桌面软件）：代价 = build 期公网拉取可用性绑定桌面在线；被放弃路径 = 公共 mirror（不可用）与自建机房代理（超出测试机现实）；收窄手段 = `NO_PROXY` 豁免面使运行期与构建期对本地 registry 恒直连，代理断不伤集群
- 端口漂移（10811 → 10808）未经声明面告知：代价 = 供给前探测/实测成本；收窄手段 = 声明面值修正后随供给幂等收敛，未来漂移由 check 出网段给出可操作原因

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无（零下游契约变更） | 否 | 无 |
