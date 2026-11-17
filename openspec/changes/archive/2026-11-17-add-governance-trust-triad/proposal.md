# Proposal

## Why

迭代 `2026.11.16-governance-trust` 已承载两条 change 并完成 apply（`fix-governance-dataplane-failopen` 12/12、`close-target-worktree-reclaim` 11/11），但迭代目录里只有 `README.md`：`requirements.md` / `design.md` / `test-plan.md` 三件全缺。按 `../_shared/references/closeout-orchestration.md` §一，三件套齐备是 qualify / admit 的前置门禁（`docs_triad` 机械判定，fail-closed），缺件即阻断；不补则本轮准出无法启动。

这不是手滑：`institute-iteration-doc-triad` 早已记录「规范声明了产出，流程没有任何环节负责产出」，台账里 D-01（需求生产者）/ D-02（方案生产者）正是这一缺口的登记。本迭代的复现证明缺口仍在。本 change 把「这一次补齐」登记为一次**迭代脚手架**动作（先例：`add-requirement-harvest-iteration` / `add-skill-classification-iteration` 也是以 change 承载迭代文档创建），使三件套的产出有 change 载体与可复核记录，而不是散落在会话里。

## What Changes

- 新建 `dev-notes/feature/2026.11.16-governance-trust/requirements.md`：`R-1..R-10`——R-1..R-5 = 数据面可信（解析统一 / 会话归属 / 三态输出 / 拒判矩阵 / 单一原因码），R-6 = 报告与契约口径同步，R-7..R-9 = 回收判据与交接（判据① 例外 / 乙档可还原前置 / admit `blocked-human`），R-10 = 通道分流演练判据；每条给可验收判据，优先级沿用台账分带（5 条 P0 / 5 条 P1）。
- 新建 `dev-notes/feature/2026.11.16-governance-trust/design.md`：背景与约束、决策摘要（引擎 D1-D5 + 标准 D1-D4）、关键取舍（默认拒判可能让治理轮「不动」/ 乙档收紧让存量更慢 / 本迭代不执行真实删除）、下游承接项（无 BREAKING）。
- 新建 `dev-notes/feature/2026.11.16-governance-trust/test-plan.md`：覆盖取舍；`test-stances` 三层表态 = `unit needed` / `systest not_needed` / `e2e not_needed`（各带非空理由，指向「零工作负载 + 未触及入口动词」）；通过标准写**入口口径**（`test --layer unit` + pytest 全绿 + 七守卫 rc=0 + 盘点 `data_plane` 全 `ok` + 目标机只读复核），并给 R 映射。
- 迭代 `README.md` 的 `**change 清单**` 补本 change 名（保持「声明 ↔ 携带集」双向一致）。
- **延伸想法（不在本 change 范围）**：三件套自动起草（qualify 前置在缺件时由能力按 change 工件派生草案 + 人工确认分层表态）。本 change 只在 design 记录裁决选项与风险，实际登记交 master 侧 `and-workitem-ledger`（D 候选，与 D-01 / D-02 同源）。
- 无 **BREAKING**：纯文档与声明更新，不改代码 / 规范 / skill / 引擎。

## Capabilities

不适用：本仓 `openspec/` 不设 specs（根 `AGENTS.md` §六.9，能力行为归 `skills/` 随包文件），本 change 于 `.openspec.yaml` 声明 `skip_specs: true`。

### New Capabilities

（不适用，同上。）

### Modified Capabilities

（不适用，同上。）

## Impact

| 面 | 触点 |
|---|---|
| 迭代文档 | `dev-notes/feature/2026.11.16-governance-trust/` 新增三件套（`requirements.md` / `design.md` / `test-plan.md`） |
| 迭代声明 | `dev-notes/feature/2026.11.16-governance-trust/README.md` 的 `**change 清单**` 补 `add-governance-trust-triad` |
| 门禁 | `docs_triad`（三件套齐备与互引）从 missing 到 ok；`iteration_binding`（声明 ↔ 携带集）保持一致 |
| 台账承接 | 延伸想法交 master 侧登记 D 候选（本 change 不写台账） |
| 明确不做 | 不改代码 / 规范 / skill / 引擎；不实现自动起草能力；不执行测试取证（归 qualify 轮） |
