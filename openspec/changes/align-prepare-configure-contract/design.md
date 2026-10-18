# Design

## Context

（动机与实测事故链见 `proposal.md` — Why，此处只列约束。）

- **能力形态**：供给 = 一组带 `pre` 的能力单元（`scripts/provision/capabilities.tsv`），偏序执行；每个单元的 payload 是一串 `prepare-*` / `configure-*` 脚本，经 `am_pipe_payload` 在目标机执行（前置注入 `lib/baseline.env` + 各 `lib/*.lib.sh`）。
- **判据**：`provision.sh` 的 `am_step` 以 **payload 脚本的退出码**记 PASS/FAIL；单步失败即停（`break`），后续能力不再执行。
- **缓存契约（既有声明）**：`lib/baseline.env` 头部明确——「prepare [必须] 确保**制品缓存就绪**（`bl_cache_has` 命中才跳过下载，否则下载）；**configure 硬依赖缓存**（`from_cache`），缓存由 prepare 保证」。本次事故的本质是**该契约未被实现遵守**。
- **既有判据原语**：`bl_cache_has <缓存文件名>`（缓存命中，含同名变体兜底）、`bl_satisfied <制品名>`（机器已具备）。二者语义不同：前者="有包可装"，后者="机上已有可用副本"。
- **顺序现状**：`capabilities.tsv` 的偏序为 `ensure-network → ensure-artifacts（prepare-* 全放此段）→ ensure-runtime → ensure-registry-ui → ensure-k8s → ensure-logging/helm/buildkit → ensure-monitor`。故 `ensure-artifacts` 失败会**先于** `ensure-k8s` 的任何破坏性动作发生——这是"fail-closed 即可防倒退"的结构基础。
- **事故现场量化**：`am_dl` 失败被吞共 **7 处**（`prepare-buildkit` / `prepare-helm` 为 `|| { log; exit 0; }`；`prepare-runtime` / `prepare-monitor`×2 / `prepare-k8s` 为 `|| log`）；`configure-monitor` 的破坏性清理在 L56-59，稳定性校验在 L93-131。

## Goals / Non-Goals

**Goals:**

- 让「prepare 保证缓存」这条**既有契约在实现上成立**：准备失败 ⇒ 能力 FAIL ⇒ 后续 configure 不执行。
- 让配置段的**破坏性动作**只能发生在稳定性校验**通过之后**，且判据与其后动作**自洽**。
- 判据口径统一（"已缓存 / 已具备"是合法免准备；除此之外失败即失败）。
- 把上述两点写成**不变量 + 离线确定性守卫**（含负向），防回归。

**Non-Goals:**

- 不改 `am_dl` 的速度护栏阈值 / 重试 / 代理回落策略，也不新增"加速器→上游直连"回退（属**手段**；劣质加速器是上游条件，非本次根因）。
- 不改 `configure-k8s` 的集群重置语义与 provision 的破坏半径表达（**另一主题**：护栏一致性）。
- 不改观测视点（判定只测目标机回环）——**另一主题**。
- 不把"恢复 `101` 监控"作为交付物（属**环境收敛**，经 `and-machine-manage repair` 显式驱动）；本次只保证**不倒退**。

## Decisions

### D1 · 准备段失败的语义：**fail-closed（`die`）**，非 fail-open（`log`）

`prepare-*` 中制品准备失败一律 `die`；[禁止] `|| log`、[禁止] `|| { log …; exit 0; }`。
**替代**：(a) 保持 fail-open，改让 configure 更宽容——把不确定性下推，且永远无法排除"已倒退"；(b) 记 FAIL 但继续执行后续能力——违反既有「单步失败即停」。
**理由**：缓存契约已声明 configure 硬依赖 prepare 的保证；prepare 允许软失败，契约即不成立。`die` 使契约成立，并由既有 `单步失败即停` 自然阻断 → 机器**不倒退**（`ensure-artifacts` 位于所有破坏性 configure 之前）。
**边界**：「制品已缓存」或「机器已具备」是**合法豁免**，不记失败——否则会把"无需下载"误判为失败（回归 `bl_cache_has` / `bl_satisfied`）。

### D2 · 「机器已具备」的语义边界：属 prepare 的**免下载豁免**，不属 configure 的**安装前提**

configure 的安装路径只从**缓存**读（`from_cache`）。故 configure 的稳定性校验 [必须] 表达为"**能否在不破坏的前提下达成目标态**"，而不是"缓存有 或 已具备"。
**替代**：把 configure 改为"已具备则跳过安装"——会把**版本漂移**固化（机上版本 ≠ 声明版本），与"收敛到机器基线"冲突，故不采用。

### D3 · 顺序：破坏性动作 [必须] 在稳定性校验**之后**，且校验须覆盖「装 / 保」两条路径

`configure-monitor` 的前置判据提到 `[1/9]` 之前，形成**三态**（消除现存的不可达分支）：

| 稳定性校验结果 | 行为 |
|---|---|
| 缓存就绪（`bl_cache_has`） | 允许清理 → 从缓存安装（收敛到声明版本） |
| 缓存缺但机器已具备（`bl_satisfied`） | **保留现版本**：不清安装物，仅重写单元 / 配置 |
| 两者皆无 | `die`——**不动任何东西**（失败发生在破坏之前） |

**理由**：把"失败"移动到破坏之前；同时让"保留现版本"分支**可达**（它现在被自己的 `rm -f` 提前杀死）。
**注**：本判据是**通用的 prepare↔configure 契约**在 `configure-monitor` 上的实例化，不为其单独追条款。

### D4 · 判据一致：`prepare-monitor` 补 `bl_satisfied`

`prepare-monitor` 的 `node_exporter` / `prometheus` 由"只查缓存"改为"缓存 → 已具备 → 下载"，与同文件 `grafana`（L46-49）及 `prepare-runtime` / `prepare-k8s` 对齐。
**理由**：避免"机器已具备却去下载、下载失败反而更糟"（本次事故的直接前因）；同时使 D1 的 fail-closed 不会误伤"已具备"场景。

### D5 · 不变量与守卫落点

- **不变量**入 `references/machine-standards.md` **§四 能力面**（新增 `4.8 prepare↔configure 契约`），而非 §五 不变量地板——本次不新增地板护栏（G1-G6 不变），只细化「不可逆动作交人 / 失败即停」在两段之间的**应用**。
- **确定性校验**：新增 `tests/prepare-configure-contract.test.sh`（离线）：
  - (a) `prepare-*` 中 `am_dl` 失败 [禁止] 被吞（静态断言 `|| log` / `|| { log …; exit 0; }` 形态）；
  - (b) `configure-monitor` 的稳定性校验（`bl_cache_has` / `bl_satisfied`）行序 [必须] 先于其破坏性动作（`mt_stop_monitor` / `rm -f /usr/...` / `rm -rf /etc|/var`）；
  - (c) **负向**：注入"吞失败"或"校验后置" → 守卫 [必须] 失败。
- **诚实边界**：守卫覆盖**已实测的两类回归形态**；泛化判据（"还有没有别的段间契约缺口"）不在确定性校验内，交 AI 依 `base-definition`（产物必达 / 正确 / 失败即停）裁决。此为已知覆盖边界，非遗漏。

### D6 · spec 边界：`skip_specs: true`

本 change 是**把实现拉回既有声明**的合规修复（`and-machine-manage` spec 已声明「不可逆动作交人（失败即停）」；`base-definition` §二 已声明「产物必达」），**不改变采用范围枚举**；行为标准变更按该 spec 自身场景「行为标准变更不同步 spec」**不产生 spec delta**。
**替代**：新增"prepare↔configure 契约"行为 requirement——与该 spec 的**指针式**定位（「仅保留采用声明与指针，不复述行为规则正文」）冲突，故不采用。（先例：`align-machine-component-image-names` 同为合规修复并设 `skip_specs: true`。）

## Risks / Trade-offs

- **[fail-closed 会更早中止供给]** → 预期行为：宁可停在"未准备好"，不可停在"已倒退"。失败信息 [必须] 指明"先跑 prepare 段"（沿用既有文案），使运行者一眼定位。
- **[上游制品可得性]** → 验收 ②（正常路径恢复监控）依赖 `prometheus` 可入缓存；本次不改 `am_dl` 策略，故若加速器持续劣质，以**运维手段**先入缓存（择时重试 / 换源）；若长期不可得，另开 change 处理"下载源回退"（出网主题）。此风险**不影响**验收 ①（不倒退证明）。
- **[破坏性前置的通用性]** → 本 change 只在 `configure-monitor` 实测到"倒退"实例；其余 configure 段的 `rm` 多为临时目录 / `STAGE_DIR`（无害）或数据保全型（registry 容器重建保留 `${REGISTRY_DATA_DIR}`）。守卫按**形态**断言"校验先于破坏"，不逐脚本追条款（禁规则增生）。
- **[守卫依赖可识别的调用名]** → 断言基于 `am_dl` / `bl_cache_has` / `bl_satisfied` / `mt_stop_*` 等原语名；重构这些调用点需同步守卫。
- **[验收 ①② 的机器干扰]** → 二者都需在 `101` 上跑 `provision`，而 `provision` 会重置集群（既有行为，属另一主题）。验收基线以**监控三件套状态**为准（与本次主题同域），不以集群对象为准。

## Migration Plan

1. **准备段**：`prepare-runtime` / `prepare-k8s` / `prepare-helm` / `prepare-buildkit` / `prepare-monitor` 的 `am_dl` 失败改为 `die`（保留"已缓存 / 已具备"豁免分支）。
2. **判据**：`prepare-monitor` 的 `node_exporter` / `prometheus` 补 `bl_satisfied`。
3. **配置段**：`configure-monitor` 把稳定性判据提到 `[1/9]` 之前，按 D3 三态分支（清理只在"缓存就绪"时执行）。
4. **标准与守卫**：`references/machine-standards.md` §4.8 + `SKILL.md` 义务/脚本表；新增 `tests/prepare-configure-contract.test.sh`（含负向）。
5. **副本与回归**：`and update --yes` + `diff -rq`（IDENTICAL）+ 全量 `bash -n` + 全量 `tests/`。
6. **`101` 验收**：① 受控故障注入（令制品不可得）→ 断言准备段 FAIL 即停、其后的 configure 未执行、机器状态与运行前一致；② 制品可得时跑通 → 监控三件套 `active`。
7. **回滚**：`git revert`（无状态迁移；机器侧影响为"更早停下"，可重跑收敛）。

**最后更新**：2026-10-17 ｜ **版本**：1.0
