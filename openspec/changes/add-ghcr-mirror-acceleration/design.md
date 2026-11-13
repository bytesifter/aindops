# Design

## Context

机器域在 `/etc/containerd/certs.d/` 已有两条 mirror 配置先例：`docker.io`（`server` 官方 + `[host."${DOCKER_MIRROR}"]`，端点经 `AM_MACHINE_ENV_KEYS` 声明链注入）与 `docker.m.daocloud.io` 自身段；`containerd` 的 CRI 与 transfer 两处 `config_path` 均指向 certs.d，certs.d 变更随 `configure-runtime.sh` 段内既有的 containerd systemd 重启生效。ghcr.io 目前无 certs.d 段——115 实测直连 TLS 1.33s、blob 9.8 KiB/s（第三方本地化 pull 挂 45 分钟），两条候选加速链路握手可用（daocloud 0.24s / nju 0.11s），但 nju 上一次实拉 12 分钟未完成 30 MiB（透传缓存未命中回源慢的间接证据）。执行面 `act` 机制闭集只有回收/停止类动词（`fs:rm` / `service:stop|disable` / `runtime:rmi|prune` 等），不含写配置与重启——配置增补的合法落点只有 provision 能力单元。动机与实测数据见 proposal.md（Why）。

## Goals / Non-Goals

**Goals:**

- ghcr.io 的容器镜像拉取（build 期第三方本地化）在本机 certs.d 具备加速路由，mirror 失败回落官方直连
- 加速源端点成为可迭代缺省值（defaults 唯一落点），经既有声明链流转，机器面只在偏离缺省时覆盖
- 115 的出网环境事实（ghcr 直连慢 / 加速源可用）落到机器声明面注释，可考古

**Non-Goals:**

- 不扩 `act` 机制闭集（write / restart 不进回收面动词集）
- 不新增声明面键（`PROXY_ENABLE` 维持 `off`，115 直连 + mirror 可用）
- 不做镜像本体补齐：应用镜像（含第三方本地化）的生产归入口第三方段，机器域不生产应用制品（机器域标准 §五）；在途 pull（应用域对象）不碰
- 不改规范正文：缺省值权威（agents-defaults.yaml machine 段）与出网事实声明义务（机器域标准 §三 / §4.3）已覆盖本 change 全部规则面，零新增条文

## Decisions

- **D1 落点 = provision 能力单元（`configure-runtime.sh`），不扩 `act`**。备选「act 增 `fs:write` / `service:restart` 动词」——否决：act 是回收/收敛面（机制闭集 §4.2），配置供给是能力单元职责（§4.1）；扩闭集属能力面变更且重启语义与 prepare↔configure 契约交织，引入即越界。certs.d 写入 + 段内既有 containerd 重启使 provision 幂等语义天然覆盖生效路径。
- **D2 键流转与 docker.io 先例同构**：`agents-defaults.yaml` machine 段 `ghcr_mirror` → `common.sh` `AM_MACHINE_ENV_KEYS` 增 `GHCR_MIRROR` → `configure-runtime.sh` payload 消费。备选「payload 写死端点」——否决：脱离声明链，违反 defaults 分离（`./AGENTS.md` §六.5）。
- **D3 缺省端点以 blob 实测结论落值**。候选：`https://ghcr.m.daocloud.io`（与 `docker_mirror` 同源，握手 0.24s）与 `https://ghcr.nju.edu.cn`（握手 0.11s / HTTP 200，blob 疑回源慢）。判据 = blob 吞吐 + 二次拉取时长（缓存命中）。实测均不达标时缺省值仍落 daocloud（配置形态正确性不依赖端点速度），PROXY 根因（192.168.31.4:10811，101 实测不可达、115 未验）另立提案。
- **D4 `skip_specs: true`**：本仓 `openspec/` 不承载 specs（`./AGENTS.md` §六.9），本 change 无 spec 级行为变化，属配置实例增补。
- **D5 115.env 只补注释、零新键**：加速源端点是体系缺省（defaults 唯一权威），机器面仅在偏离缺省时覆盖；注释记录的是本机实测事实（环境事实纪律，`./AGENTS.md` §六.6：已核实事实可入声明面注释）。
- **D6 上游边界**：上游 = 机器域标准 §4.3（出网事实）与 §4.5（本地 registry 为运行期/构建期唯一镜像来源——mirror 仅加速 build 期第三方拉取，运行期仍仅本地 registry，不变量不受影响）、`./norms/AGENTS-deploy.md` §九（机器声明面）、`./AGENTS.md` §六.5（defaults 分离）。本 change 属能力配置实例增补档，无新技术方案层，显式标注该层不存在（`./norms/AGENTS-project.md` §6.3）。

## Risks / Trade-offs

- [mirror 透传缓存未命中，回源官方仍慢] → hosts.toml 形态保留官方 `server` 兜底（containerd hosts 语义：mirror 失败回落官方直连，不会比现状更差）；端点选型过 blob 实测判据（D3）
- [certs.d 生效需 containerd 重启，影响在途 pull 与集群短暂断连] → 生效路径是 provision 供给轮（`--only ensure-runtime` 或整轮），configure-runtime 的 init 型幂等与重启语义本在其流程内，非本 change 新增破坏面；不在有在途 pull 的窗口执行
- [mirror 服务可用性波动] → 官方 server 兜底 + 端点是可迭代键（改 defaults 一处即全局调整）
- [单源依赖 daocloud（与 docker.io 加速同源）] → 备选 nju 已实测记录，键值切换零代码改动

## Migration Plan

- 生效：目标机经 `machine.sh provision --only ensure-runtime --machine <名>`（含 `pre` 闭包）重收 runtime 段；新 pull 即走加速链
- 回滚：删除 `/etc/containerd/certs.d/ghcr.io/` + 还原三处声明链（键 / 转发 / payload 段），可逆、零数据迁移

## Open Questions

（无——端点选型已由 D3 判据闭环，属实测定值而非方案未决）
