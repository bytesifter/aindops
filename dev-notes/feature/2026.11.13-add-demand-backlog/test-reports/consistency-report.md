# change↔代码一致性核对报告：add-demand-backlog

- 核对对象：`openspec/changes/add-demand-backlog/` 工件声明 ↔ 实现侧（本 worktree 全部改动，均由本轮会话执行）
- 档位（profile）：`delivery`
- 判定口径：`and-feature-qualify` verify-standards §三——仅**带 `<file>:<lines>` 证据的 CRITICAL** 停下，其余记账继续
- **可复核 CRITICAL 数：0**

## 一、任务完成度

`worktree_branch_changes.py`（重取）→ 携带集 {add-demand-backlog}；`worktree_merge_check.py --completeness-only` → total 10 / done 10 / incomplete 0 / **complete**。

## 二、Spec 依赖核对

`skip_specs: true`（本仓 openspec 不设 specs，AGENTS.md §六.9）→ Spec Coverage / Requirement Implementation Mapping / Scenario Coverage **不适用**；正确性核对以三件套判据与守卫套件替代（见 §三）。

## 三、需求判据 ↔ 实现核对（迭代 requirements R-1..R-5）

| R | 判据 | 实现证据 | 判定 |
|---|------|----------|------|
| R-1 | checker 退出 0；pytest 全绿；D-01..D-05 齐 | `check_demand_backlog.py` 实测 OK（rc=0）；pytest 12 passed；`dev-notes/backlog.md` 五行齐、打分记法 `55 [3,4,1,3,2]` 型 | 通过 |
| R-2 | roadmap 不存在、charter 存在、保历史、§七 指针 | `Test-Path` 已验证；提交 716e1d25 rename 相似度 83%；charter §七为指针 + 双指针 | 通过 |
| R-3 | 活跃面 roadmap 零残留 | `git grep`（排除白名单）零命中；`issues.md:16`（F-27 当时事实）为已注记白名单 | 通过 |
| R-4 | check_norms 退出 0；适用对象含 D-xx；无任务越界 | check_norms rc=0；grep 任务越界零命中 | 通过 |
| R-5 | check_skill_contracts 退出 0 | 守卫套件实测 rc=0（含 roadmap 旧名扫描） | 通过 |

## 四、Design 决策遵循核对（design.md D1-D8）

| D | 决策 | 实现一致性 |
|---|------|-----------|
| D1 | 落点 `dev-notes/backlog.md` 两段式 | 一致（checker 节标题校验锚定） |
| D2 | `D-xx` 编号分域 | 一致（`ID_RE = ^D-\d{2,}$`，与 R-x / F-xx 无重叠） |
| D3 | 单写者位置约束 | 一致（backlog.md 头部立法；与 issues.md 同为文本约束，机械面无强制——先例同构，非偏差） |
| D4 | 改名与改指同提交 | 一致（716e1d25 单提交含 rename + 全部活跃引用） |
| D5 | checker 独立脚本 + TDD 先红后绿 | 一致（11 failed 红实测在案 → 12 passed 绿） |
| D6 | priority 扩展不动五维数值 | 一致（agents-defaults.yaml priority 段本轮零改动） |
| D7 | 引用面清单 | 实现超出清单：补改 `docs/architecture/application.md:32`（清单漏项）与 `.dsh/` 副本同步——同一意图的超集完成，非偏差 |
| D8 | retired-names 登记 | 一致（文件名级条目 + 注记，先例格式） |

## 五、Finding 分组

**CRITICAL**：无。

**WARNING**：无。

**SUGGESTION**：
1. 设计清单漏列 `docs/architecture/application.md`（发现于 grep 校验）——建议后续清单型任务的「验证」列统一用全仓 grep 而非记忆清单。无位置证据缺失（本条自带位置），记账不阻断。

## 六、过程注记

- 迭代页脚 `**分支**` 兼容注记缺失曾致引擎 `plan_source=null`（表态段未读、视同全层 needed）；已按 2026.11.12 先例补「兼容注记」行（提交 1dae8eaf），重跑判定 `plan_source` 命中、systest/e2e 按表态 skipped。engine `resolve_iteration` 旧路径与 AGENTS-docs §1.8 声明制的偏差为既有债（F-31 同族），不在本 change 范围，记入验证报告实施发现。

## 七、D9 融合增量核对（2026-11-13，merge master 后）

| 核对项 | 证据 | 判定 |
|--------|------|------|
| design D9 融合决策落地 | `bf06dbf9`（merge 融合）+ `1295be1f`（适配实现）：AGENTS-priority v0.3 三处融合、backlog 8 列、checker 8 列 + SCORE_RE、D 行评分迁移 | 一致 |
| 三件套判据同步 | 迭代 requirements R-1/R-4 判据句、test-plan 通过标准句已更新（`docs_triad` 全 ok） | 一致 |
| 守卫延续 | pytest 13 passed / check_norms 0 / check_skill_contracts 0 / check_issue_ledger 0（wire 侧断言不回退） | 通过 |

**最终评估（更新）**：可复核 CRITICAL 数 **0**，无 WARNING；1 条 SUGGESTION 记账（§五）+ D9 增量核对通过。核对通过，不阻断闭环。
