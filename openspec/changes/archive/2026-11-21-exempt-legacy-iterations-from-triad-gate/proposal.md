# Proposal

## Why

门禁引擎的 `docs_triad_multi` 按 diff 触及的 `dev-notes/feature/<目录>` 分组判定三件套，**没有历史层过滤**——考古还原目录（`YYYY-MM-DD-<feat_dir>` merge 日期格式，由 `converge-dev-notes-strata` 按 master 第一父链还原生成）与已合并活跃迭代在任意后续分支触碰其文件时，都会被当作活跃迭代判三件套。其后果已在两轮实证：

- `ledger-systemization` 批准出与准入各阻断一次（44 件 raw 外置正当触碰三个考古目录 → 9 条 reasons 中 8 条为考古层三件套缺件），qualify 侧人判放行一次、admit 侧再次阻断——**口头裁决不改引擎判定**。
- `reclaim-and-fingerprint-scope` 分支准入同样被阻断（外部盘点报告），两分支共享同一堵墙。

而规范判据**早已判对**：`AGENTS-docs.md` §1.8 明文「历史迭代目录（考古还原产物）……**不进门禁解析**」「与活迭代同构但三件套不造」。考古目录的 README 自身契约亦明文「[禁止] 按当前布局解读或回改。无当期三件套（历史迭代不回填）」——**引擎违反既有判据**，且任何「补薄三件套」的兜底都会违反考古层自身契约（为过门禁回改明文禁止回改的历史文档）。

关联在册行：F-108（规范面一次性迁移记录 vs 常驻规则清点，拟立）、F-132（收口链缺「对象资格 / 增量实质」入口判据——本 change 是「增量实质」正面案例）。本 change 只做**引擎对齐既有判据**这一个过滤点，F-108 的 norms 全文清点另行不变。

## What Changes

1. **引擎历史层过滤**：`worktree_branch_changes.py` 的 diff 分组（或 `worktree_merge_check.py` 的 `docs_triad_multi` 判定入口）跳过**历史迭代目录**——判定形态：目录名为 merge 日期格式 `YYYY-MM-DD-*`（活跃格式为 `YYYY.MM.DD-*`），且该目录 README 无活跃页脚声明（`**批次**` 为「还原投影」或缺活跃 `**change 清单**`）。命中即不产出该迭代的任何门禁判定项（三件套 / 绑定 / 计划表态），并在判定输出记 `excluded: legacy-archaeology` 留痕。
2. **判定口径单一权威**：过滤判据锚 `AGENTS-docs.md` §1.8 既有条款（「不进门禁解析」），规范面零改动；引擎 docstring 补判据指针。
3. **回归用例**：以本仓现场为 fixture——`2026-10-24-upgrade-buildkit-and-realign-gc-policy` / `2026-11-07-recast-worktree-audit-report-for-human-reading`（考古层，应被排除）vs `2026.11.20-ledger-systemization`（活跃层，应保留判定）。
4. **两分支解锁**：`ledger-systemization` / `reclaim-and-fingerprint-scope` 合入本 change 后 docs_triad reasons 归零（考古层项消失）。

## Capabilities

### New Capabilities

（无——本仓不设 specs（`AGENTS.md` §六.9），`skip_specs: true` 已声明。）

### Modified Capabilities

（无——无 spec 级行为变化；本 change 是引擎对齐既有规范判据。）

## Impact

- **代码**：`skills/_shared/worktree_branch_changes.py` 或 `worktree_merge_check.py`（过滤点一处 + 判定输出字段）+ 单测。
- **规范**：零改动（判据 §1.8 既有；引擎 docstring 指针补注）。
- **消费方**：`and-feature-qualify` / `and-feature-admit` 的门禁（考古层项消失）；台账 / 报告无影响。
- **风险**：活跃迭代目录误判为历史层（目录名格式为硬锚 + README 页脚复核双条件，误判面极小；单测覆盖双形态）；F-108 全文清点的其余项不受影响。
