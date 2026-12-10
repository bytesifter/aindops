# Tasks

## 1. 报告体例检查器按类型分派（F-204）

- [x] 1.1 编写测试：构造 integration 报告文本（9 必填节 + 档位行、无步骤表 / 无证据行），断言 `check_report_body(..., "integration")` findings 为空
- [x] 1.2 实现：`check_report_body` 增 `report_type` 入参，步骤表断言由 `schema["required"]` 是否声明「验证闭环步骤」驱动，要点证据行断言仅对 `qualify` 生效
- [x] 1.3 编写测试：qualify 既有正负样例保持（步骤表行数 / 结局 / CRITICAL 数 / 证据语法仍红 / 绿分明），并断言非 qualify 类型不因缺步骤表判红
- [x] 1.4 实现：`main()` 调用 `check_report_body` 时传入 `type_name`

## 2. 生命周期冻结实例历史动作名（F-191）

- [x] 2.1 编写测试：`state=reclaimed` + `last_action=recycle` 的行通过（别名归一）
- [x] 2.2 编写测试：非终态（如 `state=active`）+ `recycle` 仍判红；未在别名表的未知动作仍判红
- [x] 2.3 实现：`check_lifecycle_object_list.py` 增 `ACTION_ALIASES` 与 `FROZEN_STATES`，仅在终态行按别名归一
- [x] 2.4 实现：`norms/core/lifecycle-object-contract.md` §4.3 补注「冻结实例历史动作名按别名解析」，并运行 `sync_core_snapshot.py` / `local_copy_sync.py` 再生快照与镜像

## 3. 回归与收口前置

- [x] 3.1 跑 `pytest skills/_shared/tests/test_check_report_schema.py skills/_shared/tests/test_check_lifecycle_object_list.py`，全绿
- [x] 3.2 手工回归：`check_report_schema.py --type integration --report dev-notes/governance/20261210-094842/report.md` rc=0；`check_lifecycle_object_list.py .` rc=0
- [x] 3.3 文档影响分析：本 change 只改 `skills/_shared/` 下的检查器、测试与随包契约，`docs/` 无对应文档，记「无文档改动」豁免
