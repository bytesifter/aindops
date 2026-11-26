# Tasks

## 1. 校验器断言

- [x] 1.1 `skills/_shared/tests/check_report_schema.py` 增「必填节非空」断言：必填节不得只含 HTML 注释 / 模板占位符 / 纯结构键；表格数据行算内容。验收：新增单测 `test_check_report_schema.py` 6 例全绿（空结果节红 / 仅注释空 / 仅占位空 / 表格数据行算内容 / 实义绿 / 仅子标题空）。
- [x] 1.2 占位判据复用 `skills/_shared/dev_notes_layout.py` 的 `is_placeholder_line`（不复制判定逻辑）。验收：单测 `test_placeholder_only_is_empty` 覆盖 `<...>` 占位形态。
- [x] 1.3 断言只作用于必填节；可选节与表格列名检查（`require_all`，仅模板模式）维持原状。验收：真实准出报告 `dev-notes/feature/2026.11.24-workitem-object-model/test-reports/qualify-report.md` 跑 `--type qualify --report` 仍 rc=0（无误伤）。

## 2. 契约落盘

- [x] 2.1 `norms/core/report-contract.md` §五 增收尾前置：结果节写完后 [必须] 跑 `check_report_schema.py --type <governance|discard> --report <本报告>`，非零即停并补写。验收：`check_norms.py` 0 error；`check_core_snapshot.py` OK（快照已重生成）。
- [x] 2.2 契约只写判据 + 命令，不复述 schema 结构（结构仍在 `templates/reports/*.md`）。验收：该条无节名清单复述。

## 3. 调用点

- [x] 3.1 `norms/flow/governance-standards.md` §八 增调用点（`--type governance --report <本报告>` + `./norms/core/report-contract.md` §五 指针）。验收：grep 命中，`check_norms.py` 0 error。
- [x] 3.2 `norms/flow/discard-standards.md` §二 增同一调用点（`--type <governance|discard>`）。验收：grep 命中，`check_norms.py` 0 error。

## 4. 验收

- [x] 4.1 历史缺陷件：`dev-notes/governance/20261116-214000/report.md` 的 `<!--RESULTS-->` 仍在（`:244`）——该报告是**旧格式废弃报告**，按 `--type discard` 跑为红（缺必填小节），缺陷可指认；新格式空结果节的断言另用合成样例验证：`删除结果` 节只含 `<!--RESULTS-->` → 红且 finding 恰为「必填小节为空：删除结果」。
- [x] 4.2 正例：合成治理报告（8 节全非空）跑 `--type governance --report` rc=0；合成废弃报告（`删除结果` 有实义行时）同形通过。验收：两条 rc=0（实测已过）。
- [x] 4.3 模板骨架模式（无 `--report`）仍为既有 red（11 条 schema↔模板表头漂移，pre-existing）——本 change 不修该漂移，已在 `exclude-deploy-baseline-from-residue` 的 follow-up 记待登记。

## Workflow follow-up

- 本迭代准出报告产出后，对真实报告跑一次 `--type qualify --report`（已在 1.3 用上一迭代真实报告预演，rc=0）。
- 待登记：治理 / 废弃 schema 的 `tables` 段与正文模板表头漂移（模板模式恒红），需单独立项修 schema 或改守卫口径。
