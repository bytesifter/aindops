# 单元层测试报告 —— fix-qualify-completeness-gate-determinacy

> 对象：`skills/_shared/worktree_branch_changes.py`（识别口径扩围 + 三态 `verdict`）与 `skills/_shared/worktree_merge_check.py`（`completeness_verdict`）。
> 编排机：Windows；Python 3.12.10 / pytest 9.1.1；日期：2026-10-17。

## 用例与结果

| 项 | 方法 | 用例数 | 通过 | 失败 |
|----|------|-------|------|------|
| 识别口径 | `tests/test_worktree_branch_changes.py`（游离态 + 未跟踪命中、`archive/` 排除、无 `.openspec.yaml` 不命中、基线干净 change 不计入、diff 三点解析、三来源合并） | 12 | 12 | 0 |
| 完整性三态 | `tests/test_worktree_merge_check.py`（空集 → undecidable、`total 0` → undecidable、incomplete、complete；`task_completeness` / `judge` 报数形状向后兼容） | 15 | 15 | 0 |
| 目录关联回归锁 | `tests/test_worktree_inventory.py`（inventory 口径未受影响） | 4 | 4 | 0 |
| 契约 | `openspec validate fix-qualify-completeness-gate-determinacy` | 1 | 1 | 0 |

**合计：用例 32，通过 32，失败：0。**

## 全量套件

`python -m pytest skills/_shared/tests` → **57 用例，通过 56，失败 1**。

失败项 `test_check_norms.py::test_norms_consistency`（规范体系一致性收口闸门，28 处 `norms/AGENTS-*.md` + 根 `AGENTS.md` 元数据不合规）为**既有失败，非本次改动引入**：本 change 未触碰 `norms/**` 与根 `AGENTS.md`；该状态与 master `ca18e43 "temp"` 削减 `AGENTS.md` 一致。

## 覆盖率

- 识别三来源（命名匹配 / diff 派生 / 工作树未提交-未跟踪）的合并与去重；
- 三态各态正例：`complete` / `incomplete` / `undecidable`（空集、`total 0`、openspec 未见 change）；
- 边界：`archive/` 排除、缺 `.openspec.yaml` 不命中、基线带来的干净 change **不计入**（防「恒判未完成」）；
- 报数契约：`task_completeness` 与 `judge` 输出形状不变（既有精确相等断言无回归）。

## §二 门禁留痕

| 门禁 | 判定 | 依据 |
|------|------|------|
| 入口门禁 | 放行 | `_shared/worktree_ops_gate.py --dir <worktree>` → `allowed: true`（游离态、非 master） |
| 完整性前置门禁 | 放行（`complete`） | 本 worktree 携带 `fix-qualify-completeness-gate-determinacy`，`13/13` 完成 → `--completeness-only` → `verdict: complete` |

> 留痕说明：本 skill 由 **`.opencode/skills/`（部署副本）** 加载；该副本与源 `skills/` 存在**既有漂移**，其 resolver 仍返回空集（旧口径）。本判定以**源**（`skills/`）为准；副本同步归 `and update` / `and-readiness`，不在本 change 范围。

## 关键风险

1. **[中] 部署副本未同步**：`.opencode/skills/**` 与 `skills/` 既有漂移（31 文件 / +2910 行），本次未同步（属 `and update` 动作）；同步前运行时加载的仍是旧口径。
2. **[低] G3 计划扫描为全仓**：`worktree_merge_check.plan_text_of` 递归读取 `dev-notes/test-plans/**`（**不含 feature 过滤**），故二层「不适用」的判定依赖报告按 §七 记「不适用（已声明 skip）」，而不可落入 `NOT_EXECUTED_MARKERS`（会被 G3 读作「承诺未兑现」）。解析为朴素子串匹配——报告正文**提及**该标记词亦会误触发。此为既有设计异味（跨 feature 串味 + 子串误判），不在本 change 范围。
3. **[低] 归档期语义**：`undecidable` 归宿为「交人判」（apply 未完成=停 / archive 阶段=放行），人的判断不可由脚本代替。

**最后更新**：2026-10-17 ｜ **版本**：1.0
