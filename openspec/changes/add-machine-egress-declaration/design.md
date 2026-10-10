# Design

## Context

动机见 `proposal.md - Why`。设计所需的现状（本轮实测 + 源码）：

- 声明面消费：`scripts/lib/common.sh` 把 `K8S_VERSION / HELM_VERSION / BUILD_HOST / PROXY_ENABLE / PROXY / MONITOR` 从 `.opencode/machines/<machine>.env` 导出；**无 DNS 键**。
- DNS 自愈现状：`scripts/lib/netprep.lib.sh` 的 `netprep_heal_dns()` 探测 `NETPREP_PROBE_DOMAIN`（默认 `mirrors.aliyun.com`）不可解析时执行 `resolvectl dns <dev> <NETPREP_DNS_FALLBACK>`（默认 `223.5.5.5 119.29.29.29`）——**运行时生效、不持久**；调用点仅 `provision/prepare-runtime.sh`（首个出网段）与 `provision/configure-buildkit.sh`。
- 代理现状：`baseline.env` 的下载助手在 `PROXY_ENABLE=on` 时先经代理、失败回落直连（带警告）；`configure-runtime.sh` / `configure-buildkit.sh` 以 systemd drop-in 注入 containerd / buildkitd 代理（`PROXY` 为空则移除 drop-in）。
- 就绪判定：`checks/check.sh` 已有 DNS 探针（`mirrors.aliyun.com 可解析`）。
- 标准现状：`references/machine-standards.md` §四能力面（runtime / registry / k8s / 验证 / 监控 / buildkit / age / 基础镜像 seed / 就绪判定）与 §三机器配置（`CARRIER … PROXY_ENABLE / PROXY / MONITOR`）**都没有"出网 / DNS"**。
- 被测机为 Ubuntu（netplan + systemd-resolved）。

## Goals / Non-Goals

**Goals:**

- 出网事实（DNS / 代理）成为**声明面一等键**，并让 DNS 自愈**持久化 + 可重复触发**（故障当天能被修，且修完不被 DHCP 续约/重启打回）。
- 规则与键进标准，脚本不再是唯一事实来源。

**Non-Goals:**

- **不**改宿主 hypervisor 的 NAT DHCP 配置（最小人工修复，另记；不在本仓管辖）。
- **不**引入默认网关声明（`GATEWAY`）与"宿主即默认网关 / DNS"架构。
- **不**改代理的**策略**（维持显式开关 + 失败回落直连），只把口径写进标准并在同处声明 DNS。

## Decisions

### D1：持久化用 netplan 独立文件，而非 resolved 全局 DNS

写入**独立** netplan 文件（如 `/etc/netplan/99-andops-dns.yaml`）为该网卡声明 `nameservers`；不改 subiquity 生成的既有文件。

- 理由：(a) systemd-resolved 的**全局** `DNS=` 会被 per-link（DHCP / networkd）配置压过，改全局无效；(b) 运行时 `resolvectl dns` 不持久，DHCP 续约即被覆盖——这正是本次故障"没被自愈兜住"的原因；(c) 独立文件 + `99-` 前缀保证优先级，且不与机器自带 netplan 文件互相覆盖。
- 备选"改既有 netplan 文件"——否决：会与 `subiquity` 生成内容纠缠，且 diff 噪声大。
- 备选"networkd drop-in（`/etc/systemd/network/*.network.d/`）"——保留为**无 netplan 机器**的兜底分支。

### D2：触发点为 provision + repair，检查只报不修

`provision`（首段出网前）与 **`repair`** 均执行自愈；`check` 只判定与提示。

- 理由：现状只有 provision 期调用，故障发生在两天后就没人修；把自愈挂到 `repair` 使"发现不可解析 → 可修"闭环存在，且不违反"回收/修复为用户输入驱动"的既有纪律（`repair` 已是显式动作）。
- 备选"check 里自愈"——否决：就绪判定是只读读面，混入写操作会破坏其语义。

### D3：保留"先探测、后注入、幂等"语义

只在探测到不可解析时注入；可解析时**不动**既有配置（避免把机器本来正确的 DNS 改掉）。

- 理由：机器面上"不折腾"比"统一"重要；DHCP 正常工作的机器不该被本 skill 改写网络配置。
- 幂等判据：目标文件内容与期望一致即跳过写入；不一致才重写并 `netplan apply`。

### D4：键与标准

`DNS_SERVERS`（单数键、空格分隔多值、默认 `223.5.5.5 114.114.114.114`）进 §三（机器配置）与 `.opencode/machines/README.md`；§四（能力面）补"出网 / 网络预处理（DNS 自愈 + 代理注入）"。

- 理由：键清单是声明面的契约面；能力面缺席会让"出网"成为标准外的暗行为。
- 备选"沿用 `NETPREP_DNS_FALLBACK` 环境变量名"——否决：它是**实现内**变量名（`netprep` 内部约定），不是声明面契约；保留为可覆盖的内部默认即可。

### D5：行为标准变更不产生 spec delta

按本仓既有规则（`and-machine` spec：行为标准变更只维护在 skill 内部 `references/`，不产生 spec delta），本 change 设 `skip_specs: true`。

## Risks / Trade-offs

- [`netplan apply` 造成网络瞬断] → 只写独立文件、只声明 `nameservers`（不改地址/路由）；失败即回滚该文件并报告。
- [机器无 netplan（非 Ubuntu / 被裁剪）] → 走 networkd drop-in 兜底分支；两者都不可用则**报告**而非静默。
- [DNS 与代理耦合：代理可通但 DNS 死时仍然连不上] → 二者在同一键块声明、同一动作族应用（标准写明）；不自作聪明地"用代理解析 DNS"。
- [把机器上正确的 DNS 改坏] → D3 探测门 + 幂等判据；仅在不可解析时动作。

## Open Questions

- 是否需要支持多 DNS 的 `search` 域或 DoT/DoH（现方案只声明解析器地址列表）——不影响 spec、方案与任务分解，实现期按需再定。

## 验证与遗留（2026-10-09 实现期补充）

- **已在共享测试机 101 验证**：2.1（`netprep_heal_dns` 写入独立 netplan 文件 `/etc/netplan/99-andops-dns.yaml`；`systemctl restart systemd-networkd` 后 `resolvectl dns enp0s3` 仍含 `DNS_SERVERS`，`getent` 恢复）与 2.3（DNS 指坏 → `check` 报 `FAIL` 且提示可经 `repair` 修复）。
- **2.2 / 3.1 已解除并验证（2026-10-10，101）**：阻塞根因（既有 `configure-helm` 缓存口径缺陷）已由 change `fix-and-machine-provision-cache-contract` 修复；并新增 `resolvectl revert <dev>`（任务 2.4）在持久化应用后清除陈旧运行时 per-link override。实测：指坏 DNS → `repair` "DNS 自愈生效" + `就绪判定` PASS；重复 `repair` → "DNS 正常" + `就绪判定` PASS。
- **验证手法注记**：以运行时 `resolvectl dns` 模拟死 DNS 时，其 per-link override 会被 2.4 的 `resolvectl revert` 清除，故 repair 后即恢复；真实故障在 DHCP 层，`netplan apply` 本就会覆盖。
- **环境注记**：Windows 下 `core.autocrlf=true` 会把仓库 LF 脚本检出为 CRLF，直接管道至目标机 bash 触发 `$'\r'` 语法错误；本次验证经"LF 归一化临时副本"完成（未改仓库）。
