# Tasks

> 判据指针：`../skills/and-workitem-register/references/ledger-standards.md`（册语义 / 重定 / 落库）；`../../openspec/changes/add-workitem-roadmap-model/design.md` D1-D6（本 change 的设计裁决）。
> 测试入口：`python -m pytest skills/_shared/tests -q`；规范检查：`python skills/_shared/tests/check_norms.py .`。

## 1. 引擎册注册表（design D1 / D2）

- [x] 1.1 在 `skills/_shared/scripts/ledger/ledger.py` 引入 `LEDGER_SPECS` 注册表，由它派生 `EVENT_LEDGERS` / `LEDGER_FILES` / `EVENT_ID_RE`，并把 :112 / :150 / :168 / :225 / :730 / :924 / :934 的 `("F", "D")` 元组改为遍历注册表；验证：`python -m pytest skills/_shared/tests/test_workitem_ledger.py -q` 全绿，且 `git grep -n '"F", "D"' skills/_shared/scripts/ledger/ledger.py` 0 命中
- [x] 1.2 注册 M 册常量（`EVENT_ID_RE` 增 `M-\d{2,}`、`MILESTONE_OPEN_KEYS` = 设计 D5 十列、M 状态闭集、`LEDGER_FILES["M"] = dev-notes/milestones.md`），并让 `render_ledger` / `replay_ledger` 支持 M 册；验证：`python skills/_shared/scripts/ledger/ledger.py render --root .` 生成 `dev-notes/milestones.md`，且 `git diff dev-notes/issues.md dev-notes/backlog.md` 为空
- [x] 1.3 `query` / `stats` / `dispatch-plan` 遍历册集合（`--ledger` 取值闭集扩到 M）；验证：`ledger.py query --ledger M` rc=0 返回空集、`ledger.py stats --root .` 输出含 M 册计数键

## 2. M 册守卫（design D5）

- [x] 2.1 新增 `skills/_shared/tests/check_milestone_ledger.py`：断言开放表 10 列 / 状态闭集 / 评分原子记法 / `已立项` 行含三段承接 / 「子项」引用可解析（允许 `待登记:` 前缀）/ 索引段 5 列；验证：正常表 rc=0，造坏样例（缺列、评分非法、子项悬空）逐例 rc=1
- [x] 2.2 新增单测 `test_check_milestone_ledger.py` 覆盖 2.1 每条断言的正反例；验证：`python -m pytest skills/_shared/tests/test_check_milestone_ledger.py -q` 全绿
- [x] 2.3 `precommit` 由两 checker 扩为三 checker（错误输出带册名前缀）；验证：`python skills/_shared/scripts/ledger/ledger.py precommit --root .` 输出 `ok: true`

## 3. `retype` 事件（design D4）

- [x] 3.1 `EVENT_TYPES` 增 `retype`，`validate_event` 增分支（payload 必含 `编号` / `to` / `理由`，`stage` 限 `pre-dispatch`）；验证：单测覆盖缺键拒绝与非法 stage 拒绝
- [x] 3.2 `replay` / `render` 应用 `retype`：源册投影移除该行、目标册按原评分与状态落行；验证：单测构造「D 行 → M 行」往返，两册投影与期望文本相等
- [x] 3.3 `append` 在 `retype` 时断言目标册无同编号（有则拒并提示改用 `update`）；验证：构造目标册同号用例 rc=1 且事件未落盘

## 4. 存量全量甄别重定（design D6）

- [x] 4.1 产出甄别清单：`issues.md` + `backlog.md` 全部开放行逐行判 F / D / M 并写一句依据，另标出 T 候选（不重定，交 `add-task-workitem-type` 落地后执行），落本 change `design.md` 附节「甄别清单」；验证：清单行数 = `ledger.py stats --root .` 开放行总数（F + D），逐行编号无遗漏重复
- [x] 4.2 人复核清单（存疑行标「待裁」不重定）后，把 M 级重定清单登记为 **master 侧交接待办**（执行口径 = 逐条 `append` `retype`、目标行内容、验收命令），触发点写入迭代 `README.md`；验证：迭代 README 含交接待办段与触发点，清单 6 条编号齐备
- [x] 4.3 交接待办复核：`git grep` 确认本条 change 与迭代 README 的重定清单一致（6 条编号 + 目标册），且 tasks 已声明「retype 不在本树执行」的判据指针（`AGENTS-docs.md` §1.8）；验证：两处清单编号集合相等

## 5. 规范与文档同步

- [x] 5.1 `norms/AGENTS-docs.md` §1.8「常驻台账页」条：白名单两处 → 三处，补 M 册语义指针（只给位置与类型规则，不复述 schema）；同步 `norms/agents-defaults.yaml` `layout.dev_notes` 增 `milestones.md`；验证：`python skills/_shared/tests/check_norms.py .` rc=0 且 `check_skill_contracts.py` rc=0
- [x] 5.2 `docs/reference/objects.md` §2 治理对象行与 §6 补 M（状态链 / owner / 证据指针）；验证：该文件内 `M` 与 `backlog.md` 同节出现，`docs/README.md` 无新增类型
- [x] 5.3 `skills/and-workitem-register/references/ledger-standards.md` 补「册语义与 `retype` 判据」，`skills/and-workitem-{register,grade,close,dispatch}/SKILL.md` 的 `--ledger` 取值闭集补 M；验证：`python skills/_shared/tests/check_skill_contracts.py .` rc=0

## 6. 集成验证

- [x] 6.1 全量回归：`python -m pytest skills/_shared/tests -q` 全绿；`python skills/_shared/scripts/ledger/ledger.py precommit --root .` ok=true；`git grep -n 'EVENT_LEDGERS' skills/_shared/scripts/ledger/ledger.py` 只剩注册表定义一处

## Workflow follow-up

- 准出：`/and-feature-qualify` 按 iterate 收口（本迭代 `dev-notes/feature/2026.11.24-workitem-object-model/`，三件套与证据落该目录）。
- 归档：change 归档时按承接反查关闭 M 册对应行。
