# 迭代：skill-evidence-engine

## 迭代目标

把 2026-11-22 批次的 12 条台账项收口为**一个可合并分支**：门禁指纹口径、收口证据链、台账写链三组结构性修复，加上副本可见性与幽灵 change 剔除。

**分支**：feature/skill-evidence-engine
**批次**：2026.11.22
**内容面**：code
**change 清单**：`make-fingerprint-scheme-comparable`、`closeout-evidence-chain`、`ledger-write-chain`、`make-copy-sync-visible`、`fix-completeness-named-phantom`

## 范围说明

- 本迭代改的是**收口链自身的工具面**（门禁判定器、证据契约、台账写入口、副本同步、携带集派生），不是业务功能。
- 五个 change 共享同一条分支；迭代身份由本文件页脚声明承载（分支名 ≠ 任何单个 change 名）。
- `fix-completeness-named-phantom`（F-78）在台账内为「待修且无承接」，属规划先行项，承接面偏差在收口报告中记因。

## 实施顺序（已执行）

1. `make-fingerprint-scheme-comparable` → 20/20
2. `closeout-evidence-chain` → 17/17
3. `ledger-write-chain` → 15/15
4. `make-copy-sync-visible` → 7/7
5. `fix-completeness-named-phantom` → 8/8
