# Design

## Context

动机见 `proposal.md - Why`。设计所需的现状（源码）：

- `baseline.env:90-91` 原口径："`bl_satisfied` → prepare 免下载（缓存可后补）；prepare 是备料（只增不清），configure 才是硬要求"。
- `prepare-helm` / `prepare-buildkit` / `prepare-monitor` 据此在"机器已具备"时 `exit 0`，不落缓存。
- `configure-helm.sh:31`、`configure-buildkit.sh:43`、`configure-monitor.sh:95/118/165` 却**无条件** `from_cache`，缓存缺包即 `die`。
- `configure-runtime.sh:100-102`、`configure-k8s` 是另一口径：目标已具备即跳过安装（容忍缓存缺失）。
- **`configure-monitor` 的 `[1/9]` 会删掉 `/usr/local/bin/{prometheus,promtool,node_exporter}`（init 型重置）**——其 `[5/9]/[6/9]` 处"机器已具备"必然为假，故 **configure 侧容错对 node_exporter/prometheus 不可达**（已实测）。
- 实测：101 全组件已装、`/var/cache/myagent-prep/` 基本为空 → `repair` 在 `configure-helm` 必失败；且即便修了 helm，`configure-monitor` 仍会失败（自删后再要缓存）。
- **`grafana_<ver>_amd64.deb` 实测 ~376MB**——prepare 强下不可行（当前网格 ~25KB/s，4 小时级）；注意 `configure-monitor [1/9]` **不删** grafana。

## Goals / Non-Goals

**Goals:**

- 让 **`prepare` 确保制品缓存就绪**，使 `provision` / `repair` 在"已装但未缓存"的机器上可收敛（消除 configure 段因缺缓存的失败）。
- 统一缓存契约：**prepare 保证缓存，configure 从缓存安装**（缓存命中即跳过下载）。
- 保持幂等与**锁定版本**安装（缓存总有 → configure 始终按锁定版本装）。

**Non-Goals:**

- 不改 `configure-runtime` / `configure-k8s`（已容忍"已具备即跳装"，其 prepare 早退自洽）。
- 不引入制品版本探测 / 自动回退下载。
- 不改 `references/machine-standards.md`（行为标准已要求 repair 幂等；本 change 是让实现对齐，不产生 spec delta / 标准改写）。
- 不改 `grafana` 制品的来源 / 体积（376MB deb 属制品选型，另议）。

## Decisions

### D1：主修在 prepare 侧（确保制品缓存），configure 守卫降为次级防御

- 理由：monitor 的 configure 自删二进制 → configure 侧容错对 node_exporter/prometheus 不可达（已实测）；缓存只能由 prepare 保证。"prepare 是备料"的正确含义是**确保缓存就绪**，而非"可跳过"。
- 备选"仅 configure 侧缺失容忍"——否决：覆盖面不全（monitor 漏），无法消除失败。
- 保留已加的 `configure-{helm,buildkit,monitor}` "缺缓存且已具备 → 保留现版本"守卫作为**防御性次级保险**（非主机制；对 monitor.neo/prom 为死分支，明记不误导）。

### D2：prepare 判据改为"缓存命中即跳过，否则下载"（去掉 `bl_satisfied` 早退；`grafana` 例外见 D3）

- 理由：configure 硬依赖缓存；prepare 必须确保其存在。用 `bl_cache_has`（含"同名变体"兜底）命中才 `continue`；否则**无条件下载**，不再因"机器已具备"跳过。
- 备选"保留 `bl_satisfied` 早退 + 仅 configure 容错"——否决（见 D1）。

### D3：范围限 helm / buildkit / monitor；其中 grafana 例外

- `helm` / `buildkit`：prepare 去早退（确保缓存；制品小，~18MB / ~50MB）。
- `monitor`：`node_exporter` / `prometheus` 去早退（configure `[1/9]` 自删二进制 → 缓存是硬需求）；
  **`grafana` 例外**——`grafana_<ver>_amd64.deb` 实测 ~376MB、按当前网格 ~25KB/s 计不可行，且 `configure-monitor [1/9]` **不删** grafana，故 prepare 保留 `bl_satisfied` 已装免下载，由 configure 守卫（缺缓存且已装 → 保留现版本）保底。
- `configure-runtime` / `configure-k8s` 已容忍"已具备即跳装"，其 prepare 早退自洽，不动。

### D4：报错文案指向 prepare

configure 缺缓存且未具备时 `die` 明确提示"制品缓存缺 X 且机器未具备——先执行 provision/repair 的 prepare 段"。

## Risks / Trade-offs

- [已装机器缓存空 → prepare 一次性重下制品（helm ~18MB / buildkit ~50MB / prometheus ~102MB）] → 一次性成本；之后命中缓存即跳过；可接受。
- [grafana deb ~376MB、下载不可行] → 保留"已装免下载"，由 configure 守卫保留现版本；仅机器**未装** grafana 时才需下载（已知代价）。
- [prepare 下载失败] → 保留原 `am_dl … || 警告`；configure 缺缓存会 `die` 并指向 prepare（不再静默）。
- [版本锁定] → 缓存可得时按锁定版本安装；**grafana 已装且未缓存时保留现版本**（例外，非锁定）。
- [configure 守卫对 monitor.node_exporter/prometheus 为死分支] → 明记为防御性；主保障在 prepare。
