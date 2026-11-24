# Tasks

> 前置：`add-workitem-roadmap-model` 已在本树落地（册注册表 + `retype` 事件 + 甄别清单）。
> 判据指针：`../skills/and-workitem-register/references/ledger-standards.md`；本 change `design.md` D1-D5。

## 1. T 册注册（design D1）

- [x] 1.1 在 `LEDGER_SPECS` 增 T 条目（`EVENT_ID_RE` 增 `T-\d{2,}`、`TASK_OPEN_KEYS` = 设计 D1 六列、T 状态闭集、`LEDGER_FILES["T"] = dev-notes/tasks.md`），`render_ledger` / `replay_ledger` 支持 T；验证：`ledger.py render --root .` 生成 `dev-notes/tasks.md`，`git diff dev-notes/issues.md dev-notes/backlog.md dev-notes/milestones.md` 为空
- [x] 1.2 `dispatch-plan` 的册集合排除 T，`query --ledger` 闭集扩到 T 但 `stats` 对 T 只报开放数（不参与在途 / 批次链）；验证：`ledger.py dispatch-plan` 输出候选不含任何 `T-*`（`grep` 断言），`ledger.py stats --root .` 含 T 计数键

## 2. T 册守卫（design D3 / D4）

- [x] 2.1 新增 `skills/_shared/tests/check_task_ledger.py`：断言开放表 6 列 / 状态闭集 / 无评分列 / 「关联」跨册引用可解析（允许 `待登记:`）/ 索引段 5 列 / `已转` 依据非空；验证：正例 rc=0，坏样例（多评分列、关联悬空、`已转` 空依据）逐例 rc=1
- [x] 2.2 新增单测 `test_check_task_ledger.py` 覆盖 2.1 每条断言正反例；验证：`python -m pytest skills/_shared/tests/test_check_task_ledger.py -q` 全绿
- [x] 2.3 `precommit` 扩为四 checker；验证：`ledger.py precommit --root .` 输出 `ok: true`

## 3. T 候选重定（design D5）

- [x] 3.1 读 `add-workitem-roadmap-model` 甄别清单的 T 候选与「存疑待裁」行，产出逐条重定决议（重定 / 留册 + 一句依据）；验证：决议行数 = 清单 T 候选数，「存疑待裁」行均有处置结论
- [x] 3.2 把 T 重定登记为 **master 侧交接待办**（执行口径 = 逐条 `append` `retype`、`to_ledger=T`、填「关联」列、验收命令）——判据 `AGENTS-docs.md` §1.8 单写者，本树不执行 `append`；验证：迭代 `README.md` 交接待办段含 3 条 T 编号（D-34 / D-35 / D-36）与验收命令

## 4. 规范与文档同步

- [x] 4.1 `norms/AGENTS-docs.md` §1.8 白名单三处 → 四处并补 T 册指针；`norms/agents-defaults.yaml` `layout.dev_notes` 增 `tasks.md`；验证：`check_norms.py .` rc=0
- [x] 4.2 `docs/reference/objects.md` §2 / §6 补 T（状态链与「不参与定级派发」边界）；验证：该文件 T 段与 `backlog.md` 分界句互指，无重复定义
- [x] 4.3 `ledger-standards.md` 补 T 册语义（判据三条 + 不参与定级派发）；`skills/and-workitem-{register,grade,close,dispatch}/SKILL.md` 册闭集补 T，且在 `and-workitem-grade` 明示 T 不适用；验证：`check_skill_contracts.py .` rc=0

## 5. 集成验证

- [x] 5.1 全量回归：`python -m pytest skills/_shared/tests -q` 全绿；`precommit` ok=true；`ledger.py dispatch-plan --ledger dev-notes/{issues,backlog,milestones,tasks}.md` 候选中 T 命中 0

## Workflow follow-up

- master 侧执行：按迭代 README 交接待办逐条 append retype（T-34 / T-35 / T-36），执行后 ledger.py query --ledger T 行数 = 3、check_task_ledger.py rc=0。

- 准出：`/and-feature-qualify` 收口本迭代；归档时按承接反查关闭 T 册对应行。
