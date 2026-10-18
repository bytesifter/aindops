# 单元测试报告 embed-change-code-consistency-in-qualify

- 时间：2026-10-17
- 应用：andops
- 分支：feature/embed-change-code-consistency-in-qualify
- 档位（profile）：delivery
- 标准版本：1.6

## 摘要

- 用例数：47
- 通过：46
- 失败：0
- 覆盖率：未测量（本仓无覆盖率工具配置）
- 结论：pass

> 「失败」字段语义 = **本次改动引入的失败数**。本次为 `0`；既有失败 1 例单列于下节，不计入本字段（依据 `./norms/AGENTS-test.md` §四.2「既有失败记录不阻断」）。

## 用例与结果

| 范围 | 用例数 | 通过 | 失败 | 命令 |
|------|-------|------|------|------|
| 本次改动引入 | 0 | 0 | 0 | —（本 change 无代码改动，无新增用例） |
| 全量回归套件 | 47 | 46 | 1 | `python -m pytest skills/_shared/tests -q` |
| 确定性检查闸门 | 6 | 6 | 0 | `check_base_definition` / `check_declaration_keys` / `check_no_action_verbs` / `check_no_loose_defaults` / `check_skill_copy_sync` / `openspec validate` |

确定性检查闸门逐项：

| 检查 | 结果 |
|------|------|
| `check_base_definition.py` | 0 处违规 |
| `check_declaration_keys.py` | 0 处缺失 |
| `check_no_action_verbs.py` | 0 处命中 |
| `check_no_loose_defaults.py` | 0 处命中（扫 34 文件） |
| `check_skill_copy_sync.py` | 0 处不一致 |
| `openspec validate embed-change-code-consistency-in-qualify` | valid |

## 既有失败（非本次引入，不计入「失败」字段）

`test_check_norms.py::test_norms_consistency` —— `check_norms.py` 报 28 处 error，全量套件结果为 **47 例 / 通过 46 / 失败 1**（该「失败 1」为既有，不写成机器字段格式）。

依据：

- 本 change 的 `git diff --name-only master...HEAD` **不含** `norms/**` 与根 `AGENTS.md`（见「关键风险」第 1 条）。
- 同一检查在 **master worktree**（`D:\code\andops`，无本次改动）上运行，报**同样的 28 处 error**。
- 根因：根 `AGENTS.md` 被提交 `ca18e43 "temp"` 削减为 6 行自指，导致 `根 AGENTS.md §六.2 元数据标准` 等检查失败（`最后更新=0，版本=0`）。该问题正由在飞的 `feature/restore-agents-md-index` 修复，**不属本 change 范围**。

## 覆盖率

本 change 为 skill 行为标准正文变更，无运行时行为；单元层验证对象为**确定性闸门**而非函数覆盖率：

- 契约：`openspec validate`（spec delta 的三条 requirement 与 change 结构合法）；
- 行为正文：`check_no_action_verbs`（L3 共享契约不混入执行动作）、`check_no_loose_defaults`（默认常量不散落）；
- 声明面：`check_declaration_keys`（无空头键）；
- 副本：`check_skill_copy_sync`（运行期副本与源一致——否则运行时读的是旧契约）。

## §二 门禁留痕

| 门禁 | 判定 | 依据 |
|------|------|------|
| 入口门禁 | 放行 | `_shared/worktree_ops_gate.py --dir <worktree>` → `allowed: true`（游离态、非 master） |
| 完整性前置门禁 | 放行（complete） | 口径 `worktree_branch_changes.py` 返回 `[]`（游离态 + change 未跟踪）；**物理携带**仅 `embed-change-code-consistency-in-qualify`，`--completeness-only` → `21/21`、`incomplete: 0` → 按 `base-definition` §三 保守处置判 **complete**，不用空集放行 |
| 一致性核对 | 不停下 | 可复核 CRITICAL 数 `0`；3 条 ADDED 需求均有实现证据（详见 `consistency-report.md`） |

> 留痕说明（前置门禁缺口）：这是 `feature/fix-qualify-completeness-gate-determinacy` 记录的**既有缺陷**——游离态且 change 未跟踪时，`命名匹配 ∪ diff 派生` 双源落空、返回空集，而空集的「全部 complete」恒真会**静默放行**。本次按价值序保守处置（显式判定物理携带的 change）并留痕；缺口本体由其修复，不在本 change 范围。

## 关键风险

1. **[中] 前置门禁在游离态 + 未跟踪下返回空集**（见上「留痕说明」）。本次以保守处置绕过；`fix-qualify-completeness-gate-determinacy` 先并入 master 后该缺口对外关闭。
2. **[低] 既有失败 28 处（`check_norms.py`）**：根 `AGENTS.md` 被 `temp` 提交削减所致，由在飞的 `restore-agents-md-index` 修复。与本 change 无关，按 §四.2 记账不阻断。
3. **[低] 本 change 无 `dev-notes/test-plans/` 测试计划**：本 change 为**档位 1**（无「实现」任务），G3 跳过，计划缺失不触发「默认需全部三层」的从严判定。若后续任务列表新增「实现」类任务，需先补计划。

**最后更新**：2026-10-17 ｜ **版本**：1.0
