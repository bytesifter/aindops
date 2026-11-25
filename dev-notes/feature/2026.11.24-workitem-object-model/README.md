# 迭代：workitem-object-model（2026.11.24）

工作项对象模型批：治理对象从 F / D 两册扩为 M / D / F / T 四册，并把批次派发的并行判据与 openspec 建树口径一并收口。

- 批次派发：`and-workitem-dispatch` 于 2026-11-24 锁定 D-29 / D-32 / F-115 / D-37（台账提交 `c5ff875b..8bba241c`，已推送 `origin/master`）。
- 本迭代树承载四条 change；执行顺序 = `add-workitem-roadmap-model`（册注册表 + M 册 + `retype`）→ `add-task-workitem-type`（T 册，依赖前者）→ `add-dispatch-parallel-criteria` → `sync-batch-dispatch-with-openspec-branch-rule`。
- 证据寻址默认落本目录 `test-reports/`；三件套在准出阶段按 `and-iteration-draft` 起草。

## 交接待办：M 级重定（master 侧单写者）

- **判据**：台账写动作只在 master worktree 执行（`norms/AGENTS-docs.md` §1.8 常驻台账页条）；本 feature worktree 不得 `append`。
- **清单来源**：`openspec/changes/add-workitem-roadmap-model/design.md` 附节「表 A：M 候选」——D-03 / D-04 / D-05 / D-23 / D-30 / D-33 共 6 条。
- **执行口径**：master 侧逐条 `ledger.py append`（`type=retype`、`stage=pre-dispatch`、`to_ledger=M`、`to_id=M-<n>`、`row` 为目标册十列内容、`理由` 引 design 附节依据），每条事件即提交。
- **验收**：`ledger.py query --ledger M` 行数 = 6；`precommit` 三册全绿；`check_milestone_ledger.py` rc=0；重定后回填 M 行「阶段」「子项」。
- **触发点**：本条 change 准出前，由 master 侧会话执行；若届时未执行，`add-task-workitem-type` 的 T 候选重定同批交接（见该 change tasks）。

## 待交接：T 候选重定

- **对象**：D-34 / D-35 / D-36（清单依据见 `add-workitem-roadmap-model` design 附节表 B）。
- **前置**：`add-task-workitem-type` 的 T 册落地（本迭代第二条 change）。
- **执行口径**：master 侧逐条 `ledger.py append`（`type=retype`、`to_ledger=T`、`to_id=T-34/T-35/T-36`、`row` 为 T 册六列内容且「关联」列填原编号、`理由` 引 design 表 B 一句依据）。
- **验收**：`ledger.py query --ledger T` 行数 = 3；`check_task_ledger.py` rc=0；`precommit` 四册全绿。

**批次**：2026.11.24
**change 清单**：add-workitem-roadmap-model, add-task-workitem-type, add-dispatch-parallel-criteria, sync-batch-dispatch-with-openspec-branch-rule
**内容面**：code

**最后更新**：2026-11-24
**版本**：0.2
