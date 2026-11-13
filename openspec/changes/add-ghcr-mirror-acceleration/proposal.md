# Proposal

## Why

115（192.168.31.115）拉取 ghcr.io 容器镜像只能走直连慢链路：本会话实测 TLS 握手 1.33s，blob 吞吐 9.8 KiB/s，第三方本地化 `nerdctl pull ghcr.io/stacklok/thv-registry-api:v1.5.3` 挂 45 分钟未完成；而 `ghcr.m.daocloud.io`（TLS 0.24s）与 `ghcr.nju.edu.cn`（TLS 0.11s / HTTP 200）两条加速链路实测可用。机器域已有 docker.io 加速先例（`docker_mirror` 键经声明链注入 `configure-runtime.sh` 写 certs.d），ghcr.io 无对应配置——每轮第三方本地化（pull → retag → push）都会撞慢链路，本轮 myagent/toolhive-registry:v1.5.3 补齐即被卡住。

## What Changes

- `norms/agents-defaults.yaml` machine 段「出网解析与加速源」小节新增 `ghcr_mirror` 键（缺省端点以实测结论落值，判据见 design D3）
- `skills/and-machine-manage/scripts/lib/common.sh` 的 `AM_MACHINE_ENV_KEYS` 转发清单增 `GHCR_MIRROR`（声明链补一 token）
- `skills/and-machine-manage/scripts/provision/configure-runtime.sh` certs.d 段增 `ghcr.io/hosts.toml`（形态同 docker.io 先例：`server = "https://ghcr.io"` + `[host."${GHCR_MIRROR}"]`，随段内既有 containerd 重启生效）
- `.dsh/machines/115.env` 出网段补注释，记录实测环境事实（ghcr 直连慢、加速源可用、`PROXY_ENABLE` 维持 `off`）——键不新增
- 新增静态守卫测试 `skills/and-machine-manage/tests/runtime-ghcr-mirror.test.sh`

## Capabilities

### New Capabilities

（无——ghcr.io 加速是既有 `ensure-runtime` 能力单元内 certs.d 配置的实例增补，与 docker.io 加速同构，不构成新能力）

### Modified Capabilities

（无 spec 级行为变化。本 change 设 `skip_specs: true`——本仓 `openspec/` 不承载 specs（唯一权威 `./AGENTS.md` §六.9；`./norms/AGENTS-openspec.md` §一），且本 change 为配置实例增补，无 spec 级需求变化）

## Impact

- 改动面：`norms/agents-defaults.yaml`（一键）、`skills/and-machine-manage/scripts/lib/common.sh`（转发清单）、`skills/and-machine-manage/scripts/provision/configure-runtime.sh`（certs.d 一段）、`skills/and-machine-manage/tests/runtime-ghcr-mirror.test.sh`（新增）、`.dsh/machines/115.env`（注释）
- 下游生效：已供给目标机经 `provision --only ensure-runtime`（含 `pre` 闭包）重收 runtime 段后，ghcr.io 引用的拉取自动走加速链；无接口 / 协议变化
- 边界：本 change 只修机器层网络根因；应用镜像本体（含第三方本地化）的生产仍归入口第三方段，机器域不生产应用制品（机器域标准 §五）
