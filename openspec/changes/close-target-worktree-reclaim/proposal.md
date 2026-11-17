# Proposal

## Why

目标机 20 棵已合并分支工作树回收不动，卡在两条互锁的判据上；今天两轮治理已把代价量化：

- **F-64（P0 · 69）判据①缺「工具生成忽略物」例外**：`safety-redlines.md` §三 判据① 要求现场每件未跟踪 / 忽略 / 已修改件都带 `blob-reachable` / `same-path-equal` 证据；实测（`machines/active` 指向的测试机）一棵工作树含缓存件：`node_modules` 248、`__pycache__` 72、`.pytest_cache` 4，这些件不在 git、逐件取证不可能满足 → **真实树永不满足可删条件**。而判据② 已有「工具拥有且不承载人工改动的生成物」例外，① 无同款——不对称是缺陷，不是立场。
- **F-38（P0 · 72）未跟踪证据致 `git worktree remove` 拒删，且乙档前提不成立**：已合并载体残留逐棵 3–32 件未跟踪，抽样 `feature/add-capability-unit-selection` 13/13 `ABSENT`、`feature/fix-integration-evidence-integrity` 19 `SAME` / 4 `DIFF` / 6 `ABSENT`（`dev-notes/governance/20261116-211500/report.md:69-92`）。乙档定义为「已合并载体（无损）」走**批量授权**，但这些对象并非无损——授权形态掩盖了丢失清单。
- **F-65（P1 · 62）承接欠账**：`closeout-reclaim-channel` 的 9.2 活锁断开演练未执行、9.4 台账关闭因此不成立（`openspec/changes/archive/2026-11-16-closeout-reclaim-channel/tasks.md:53-55`）；不承接即永久欠账，而 F-38 的关闭依据正是这条演练。

结论：判据要承认「工具生成物」与「人工内容」的差别；授权形态要跟着**可还原性**走，而不是跟着**是否已合并**走；并用一次真实分流演练证明通道可执行。

## What Changes

- **判据①补例外**（F-64）：`safety-redlines.md` §三 判据① 增「工具生成且不承载人工改动的忽略物」例外——以**目录形态白名单**为前提（`node_modules/`、`__pycache__/`、`.pytest_cache/`、`.ruff_cache/`、`.mypy_cache/`；[禁止] 收 `temp/` 这类人工产物目录），[必须] 同时满足：该目录被 `.gitignore` 覆盖、目录内[禁止]含受跟踪文件、报告逐目录列文件数与判定依据；`[禁止] git clean -x` 与手写通配的禁令不变。
- **授权形态按可还原性升档**（F-38）：`reclaim-contract.md` 与 `discard-standards.md` 明确「乙档 = 已合并 **且全部内容可还原**」；含不可还原未跟踪 / 忽略件者 [必须] 降为**逐对象授权**（授权形态同甲档），执行仍走通道 3，丢失清单逐条入报告。
- **准入侧交接**（F-38）：`and-feature-admit` 的回收义务补判据——已合并载体带不可还原件时记 `blocked-human`，以稳定小节交 `and-feature-discard` 逐对象；[禁止] 以「已合并」假定无损。
- **通道分流演练判据**（F-65 / 9.2）：交付演练的对象选择规则（通道 1 / 2 / 3 各 ≥1）、四态 + `path`（`clean` / `whitelist` / `authorized`）+ `proof` 记法、失败纪律与证据落点；**真实删除执行**归准入后的 `and-feature-discard`（对象逐条授权、不可逆），本 change 只固定判据与证据字段（理由见 design §D4：废弃入口归 master 侧，feature 侧不持删除权）。
- **台账承接**（F-65 / 9.4）：本 change 合并后由准入轮关闭 F-65、更新 F-38 / F-64 的实际状态，并登记 F-65 的 9.2 执行触发点（见 design 下游承接；不进 tasks）。
- 无 **BREAKING**：门槛不降、判据只承认原本就该承认的生成物；乙档适用范围收窄属行为收紧。

## Capabilities

不适用：本仓 `openspec/` 不设 specs（根 `AGENTS.md` §六.9，能力行为归 `skills/` 随包文件），本 change 于 `.openspec.yaml` 声明 `skip_specs: true`。

### New Capabilities

（不适用，同上。）

### Modified Capabilities

（不适用，同上。）

## Impact

| 面 | 触点 |
|---|---|
| 安全地板 | `skills/_shared/references/safety-redlines.md` §三（判据①、通道 2 / 3） |
| 回收契约 | `skills/_shared/references/reclaim-contract.md`（乙档定义、判据树、四态账 `path` 口径） |
| 废弃标准 | `skills/and-feature-discard/references/discard-standards.md` §三 / §五 |
| 准入标准 | `skills/and-feature-admit/references/integration-standards.md`（回收交接 / 未收敛项） |
| 看管标准 + 模板 | `skills/and-env-tidy/references/governance-standards.md`、`skills/_shared/templates/governance-report.md`（该小节列语义补「可还原性」） |
| 测试 | `skills/_shared/tests/test_closeout_standards.py`（标准文本断言）、`test_governance_report_template.py` |
| 台账承接 | F-65 关闭 / F-38 / F-64 状态更新（准入轮完成） |
| 明确不做 | 本地 W1 / W2 工作树清理（F-38 已单列本地面）、应用制品 `prune` 余项（F-53）、104 条已合并孤儿分支 ref 的乙档批量（无内容风险、形态不变） |
