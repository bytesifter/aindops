# Proposal

## Why

迭代三件套（`requirements.md` / `design.md` / `test-plan.md`）在门禁上是 fail-closed 的，但在流程上**没有生产者**（F-77）：`docs_triad` 缺失时只给「补课落点 = 文件路径」，不指谁产出、怎么产出；准出第 5 门（`verify-standards.md` §三）说「按 reasons 的补课路径补齐后重跑」，实际每次靠手写补齐——F-77 的实证是两条 change 全部 apply 完成后三件仍全缺（迭代目录只有 `README.md`），只能临时开一条 change 补写。

生产者能力其实已经存在：`and-iteration-draft`（2026-11-19 交付，只读起草三件套草案 + 冲突报告）。缺的是**接线**——准出链里没有任何环节调用它，门禁 reason 也不指向它。

## What Changes

- **门禁 reason 增补课方式**：`worktree_merge_check.py` 的 `docs_triad` 在任一子项非 `ok` / `exempt` 时，`reasons` 追加一条固定指引——「起草：`/and-iteration-draft`（输入 change 工件 + 本轮 diff）→ 人确认分层表态 → 重跑门禁；手写仅在无 change / 无法派生时经人判」。
- **准出标准增义务**：`verify-standards.md` §三 第 5 门补一句——三件套缺 [必须] 先 `and-iteration-draft` 起草（草案不覆盖既有文件），人确认分层表态后重跑；[禁止] 以手写补齐当默认路径。
- **回归**：缺件用例断言 `reasons` 含 `and-iteration-draft`；三件齐备用例不多出该条（避免把「已齐备」也提示成缺）。
- 不选「门禁自动起草」：引擎只判不产，草案必须人确认；自动起草只会把人工点前移，且会让门禁写产出物、违反「判定器与 HEAD 一致」的自校验前提。

## Capabilities

### New Capabilities

（无——本项目不设 specs，见根 `AGENTS.md` §六.9；`.openspec.yaml` 声明 `skip_specs: true`）

### Modified Capabilities

（无）

## Impact

- `skills/_shared/worktree_merge_check.py`（`docs_triad` reasons 增固定指引）
- `skills/and-feature-qualify/references/verify-standards.md`（§三 第 5 门义务行）
- `skills/_shared/tests/test_worktree_merge_check.py`（缺件 / 齐备两态断言）
- 台账承接：F-77

## 上游引用

- 三件套齐备与对齐判据：`norms/core/AGENTS-docs.md` §1.8
- 门禁编排事实：`skills/_shared/references/closeout-orchestration.md` §一.3
- 生产者能力：`skills/and-iteration-draft/SKILL.md` 与 `references/draft-standards.md`
- 台账承接：F-77（原证据列的 D-01 / D-02 / D-13 已由 `add-iteration-draft` 交付，缺口收窄为「准出侧无调用义务」）
