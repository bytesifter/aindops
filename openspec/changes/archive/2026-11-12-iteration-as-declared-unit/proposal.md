# Proposal：iteration-as-declared-unit

## Why

当前准出/准入门禁把"迭代身份"挂在一套五环推断链上：`分支名 → feat_dir → 迭代目录 → 页脚分支全 ref → change 基数`。这条链把**规划产物**当成**工作**：一条分支只要出现 `openspec/changes/<c>/` 目录就被判为"携带该 change"，基数 > 1 即 fail-closed（`2026-11-09-enforce-branch-change-binding` 的决策 A）。于是"先登记下一条 change、尚未开工"也会被拦；而真正要保的东西——**迭代内容完整度**与**change 完整度**（需求→设计→测试→代码的四关系）——反而被一个与质量无关的基数判据盖住。

本 change 把身份换到**声明**上：迭代由 `dev-notes/feature/<iter>/README.md` 页脚声明（批次 + change 清单），worktree / 分支降为执行场地，与迭代、与 change 均无绑定。门禁改为**双向核对**：分支携带的 change 集合 ↔ 迭代清单声明，逐 change 与逐迭代判完整度。

## What Changes

- **迭代身份改为声明制（A1）**：页脚 `**批次**：YYYY.MM.DD` + `**change 清单**：a, b, c`；`**分支**：<全 ref>` 删除（不再有分支反查）。
- **门禁算法替换**：由"五环推断 + 基数 fail-closed"改为
  1) `diff(master...branch) ∪ 工作树改动` 得路径集；
  2) `touched_iterations` = `dev-notes/feature/<iter>/` 命中；
  3) `carried_changes` = `openspec/changes/<c>/` 命中；
  4) 双向核对：`carried ⊆ 某迭代清单`（否则「孤儿 change」）、`清单 ⊆ carried`（否则「声明了没做」）；
  5) 逐 change 判 tasks 完成度，逐迭代判三件套齐备。
- **删除四处机制**：分支前缀推断 change、change 基数 fail-closed、分支名→迭代目录反查、页脚分支全 ref 必填。
- **新增三档位**：`delivery`（全量、缺项阻断）· `smoke`（证据强度放宽）· **`removal`**（受控废弃场景换判据：只保移除清单完整、可还原、无未跟踪、显式授权；显式豁免四关系与层证据）。
- **兼容存量**：旧迭代 README 的 `**分支**` 行读入但不校验；未声明 change 清单的旧迭代按"清单 = 其目录内既有变更"降级推断，并在报告记「清单缺失（旧格式）」。
- 本仓仍 `skip_specs: true`（`openspec/` 不设 specs，行为归 `skills/` 随包标准）。
- 无 **BREAKING**：入口、命令、产物路径不变；仅判定语义与页脚 schema 变化。

## Capabilities

> 本仓 `openspec/` 不设 specs（根 `AGENTS.md` §六.9），本 change 于 `.openspec.yaml` 声明 `skip_specs: true`。

## Impact

| 面 | 触点 | 量 |
|---|---|---|
| 引擎 | `skills/_shared/worktree_merge_check.py`（删 `branch_binding`、`resolve_iteration` 改按路径发现 + 清单、`docs_triad` 按迭代判、新增双向核对与档位输入）· `worktree_branch_changes.py`（`collect()` 输出 carried 与来源，去基数语义） | 2 文件 ~200 行 |
| 规范 | `norms/AGENTS-docs.md` §1.8（页脚 schema 与迭代身份锚）· `norms/AGENTS-openspec.md` §六（幂等键重写：解绑、双向核对、档位） | 2 文件 |
| 技能标准 | `and-feature-qualify/references/verify-standards.md`（档位语义与检查顺序）· `and-feature-admit/references/integration-standards.md`（准入侧消费同一判定）· `and-feature-discard/references/discard-standards.md`（`removal` 档判据） | 3 文件 |
| 测试 | `test_worktree_branch_changes.py`（删基数例、加 carried 例）· `test_worktree_merge_check.py`（删违规两例、加孤儿/声明未做/removal 三组）· `test_worktree_db_plane.py`（如受影响） | 2–3 文件 |
| 存量 | `dev-notes/feature/*/README.md` 页脚：仅新增 change 清单（不回改历史迭代，兼容读取） | 0 强制 |

**风险**：取消基数后，一条分支可一次交付多个 change，合并回滚粒度变大；由"双向核对 + 逐 change 完成度"保证每个被交付的 change 都被声明且完整，但不提供"一次只合一个"的强约束——这是本 change 有意的取舍。
