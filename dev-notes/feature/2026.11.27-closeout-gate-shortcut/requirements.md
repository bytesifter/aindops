# 迭代需求：closeout-gate-shortcut

- 分支：feature/closeout-gate-shortcut
- 批次：2026.11.27

## 需求清单

- R-1 非程序面改动（docs / articles / dev-notes / openspec 等）不再驱动目标机供给与 `check` / `build` / `up`，也不再跑三层测试；结论记 `not_applicable` 而非 `skipped(waived)`。
- R-2 「程序面路径集」成为唯一权威声明（`norms/agents-defaults.yaml` 的 `gate.paths`），取代引擎内硬编码白名单；未登记路径一律视为程序面。
- R-3 admit 单分支轮在「master 相对分支尖端 diff 全落非被测面 且 两侧指纹相等」时记 `covered-by-qualify`，不再重跑 T2。
- R-4 准入侧对**未变更**的三件套不再全量复判：qualiy 留痕三文件内容指纹，admit 对拍相等即记 `inherited`。
- R-5 收口入口在推进前判定对象资格，三结局 `eligible` / `evidence-refresh` / `no-closeout-object` 各有可留痕的处置。
- R-6 台账写产物（`dev-notes/issues.md` / `backlog.md` / `milestones.md`）[禁止] 经 feature 分支承载；出现即判冲突并阻断合并。
- R-7 未跟踪散落件（§5.2）在提交前与收口时被判定并列出，判据复用既有 `check_stray_files.py`，检测面不删除任何件。

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | P1 | 每轮非程序迭代多跑一次 101 链；返工成本高于实现成本（D-16 = 57 分） |
| R-2 | P1 | R-1 / R-3 的共同前提；三处口径并存的根因（D-16 收敛项） |
| R-3 | P1 | 单分支轮每轮多付约 39 分钟无信息量 T2（D-17 = 57 分） |
| R-4 | P2 | 每轮 admit 多一次全量 AI 复判，不阻断但重复（D-18 = 45 分） |
| R-5 | P1 | 空载体 / 仅证据增量被推进完整闭环，制造无意义往返（F-132 = 55 分） |
| R-6 | P1 | 台账单写者口径与收口链冲突，直接制造台账文件合并冲突（F-132 子项） |
| R-7 | P1 | 多余内容可静默入库 master，下游已有 tracked 实证（F-171 = 63 分） |

## 判据摘要

- R-1：`judge()` 的 `program_surface.state == non_program` 时，报告落 `not_applicable` 且不产生 101 链证据；`ambiguous` / `undetermined` 照旧全跑。
- R-2：改 `gate.paths` 的 `program` / `non_program` 后判定随之变化；两集合交集非空即 `undetermined`；引擎内无第二份前缀清单（`PURE_DOC_WHITELIST` 零命中）。
- R-3：`t2_short_circuit.state == covered-by-qualify` 当且仅当 合并对象数 = 1 ∧ diff ⊆ 非被测面 ∧ `branch_fp == master_fp`；任一不成立为 `none`。
- R-4：`triad_fingerprint.state == inherited` 当且仅当三文件 sha256 全等；任一文件改动或删除 → `fresh` / `missing`。
- R-5：空载体（无提交 / 无未提交 / 远端无该分支）→ `no-closeout-object`；仅证据面 diff → `evidence-refresh`；远端探测不可得 → `eligible`（fail-closed）。
- R-6：feature 分支改动含三个台账文件任一 → `eligibility.ledger_conflict` 非空且 `judge().reasons` 含「master 侧独立提交」。
- R-7：`check_stray_files.py` 对未跟踪且不在 `temp/`、`.dsh/`、`.agents/`、`.opencode/`、`openspec/changes/` 的件返回路径清单；`judge()` 输出 `stray_files.state == violation` 并记 `notes`。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无 | 否 | 无 |
