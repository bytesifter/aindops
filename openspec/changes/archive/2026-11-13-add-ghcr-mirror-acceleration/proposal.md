# Proposal

> 2026-11-13 观测轮实测改向：本 change 初稿为「certs.d 挂公共 ghcr 加速源」；实测终局推翻其可用性前提（daocloud 匿名 403 / nju 透传回源失败 / ghcr 直连 blob 停摆），唯一可用链路为机器声明面预留的 PROXY 设计。方案改向详见 design.md D3/D7。

## Why

115（192.168.31.115）拉取 ghcr.io 容器镜像无任何可用公网链路：观测轮五条链路全部实测失败——ghcr.io 直连 blob 停摆（进程 56 分钟零进展）、`ghcr.nju.edu.cn` 透传回源失败（两次各 ~20 分钟零产出退出）、`ghcr.m.daocloud.io` 匿名 403（`authentication required`，透传已收紧）、声明面旧 PROXY 端口 10811 refused、Windows 宿主直连同质无优势。每轮第三方本地化（pull → retag → push）因此卡死，本轮 myagent/toolhive-registry:v1.5.3 补齐被阻。实测同时证实：宿主 192.168.31.4 的 xray 混合入站 10808（SOCKS5+HTTP 双模式、监听全接口）在宿主与 115 LAN 双视角均可用——机器声明面预留的 PROXY 语义（`configure-runtime` 的 containerd 代理注入）是现成的、零代码改动的解法，唯端口漂移与开关未翻。

## What Changes

- `.dsh/machines/115.env` 出网段两键值修正：`PROXY=http://192.168.31.4:10811` → `http://192.168.31.4:10808`（实测端口）、`PROXY_ENABLE=off` → `on`；注释记录五链路实测证据与 NO_PROXY 豁免说明
- 新增静态守卫测试：断言代理激活路径的**本地直连不变量**——`configure-runtime` 的 `NO_PROXY_LIST` 含 `NODE_IP` / `SERVICE_CIDR` / `POD_SUBNET`、`configure-buildkit` 的 `NO_PROXY` 含 RFC1918 三段（防未来改动把运行期 / 构建期对本地 registry 的直连绑死到代理可用性上）
- 撤销初稿的 `ghcr_mirror` 键 / 转发清单 token / certs.d `ghcr.io/hosts.toml` 段三项（前提失效，配了反而每次 pull 先吃一个 403 再回落，净劣化）
- 零代码改动：PROXY 注入（containerd / buildkitd 的 systemd 代理 drop-in）是 `configure-runtime` / `configure-buildkit` 既有实现

## Capabilities

### New Capabilities

（无——PROXY 激活走既有出网预处理能力（机器域标准 §4.3），零新能力）

### Modified Capabilities

（无 spec 级行为变化。本 change 设 `skip_specs: true`——本仓 `openspec/` 不承载 specs（唯一权威 `./AGENTS.md` §六.9；`./norms/AGENTS-openspec.md` §一），且本 change 为声明面值修正 + 防回归守卫，无 spec 级需求变化）

## Impact

- 改动面：`.dsh/machines/115.env`（两键值 + 注释）、`skills/and-machine-manage/tests/`（新增守卫测试）、迭代 `dev-notes/`（实测证据归档）
- 下游生效：目标机经 `provision --only ensure-runtime`（含 `pre` 闭包）重收 runtime 段后，containerd / buildkitd 出公网走代理；运行期与构建期对本地 registry 仍直连（`NO_PROXY` 豁免，不变量不受影响）
- 边界：本 change 只修机器层网络根因；应用镜像本体（含第三方本地化）的生产归入口第三方段，机器域不生产应用制品（机器域标准 §五）；代理可用性依赖宿主桌面在线（风险与收窄见 design.md Risks）
