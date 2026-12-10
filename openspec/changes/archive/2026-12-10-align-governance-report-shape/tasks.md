# Tasks

## 1. 骨架补 `## 结果` 节

- [x] 1.1 在 `skills/_shared/templates/governance-report.md` 的「动作结果（证据）」之后、「填写规则」之前插入 `## 结果` 节（结论 / 处置计数 / 遗留项）。验证：`grep -n "## 结果"` 命中一次且位于 `## 动作结果` 与 `## 填写规则` 之间
- [x] 1.2 在「版本记录」追加一行（2026-12-09，本 change 名）。验证：`grep -n "align-governance-report-shape"` 命中

## 2. schema 重写为交接契约

- [x] 2.1 重写 `skills/_shared/templates/reports/governance.md`：`sections（必填）` = 要点 / 总览 / 候选对象（未合并）/ 派生残留（无主）/ 已合并载体残留（无主）/ 结果（按骨架顺序）；新增 `sections（可选）` 列 9 个长尾节；`tables` 三张表列名逐字对齐骨架。验证：`python skills/_shared/tests/check_report_schema.py --type governance` `rc=0`
- [x] 2.2 schema 版本 2.0 → 2.1、最后更新 2026-12-09；`path` / `lifecycle` / `enums` 保持并核对与 `report-contract.md` §五 一致。验证：页脚两行格式合规（`**最后更新**` / `**版本**`）

## 3. 测试与消费面

- [x] 3.1 更新 `test_governance_report_template.py`：增「`## 结果` 存在且位置在动作结果与填写规则之间」断言。验证：`python -m pytest skills/_shared/tests/test_governance_report_template.py -q` 全绿
- [x] 3.2 补 `--report` 模式用例：临时报告含 6 必填节 → `rc=0`；删「结果」→ `rc=1`。验证：新增用例全绿（不写仓内历史报告）
- [x] 3.3 核对 `aind-env-tidy/references/governance-standards.md` 若列举节序，与新 6 节口径一致。验证：grep 该文件「结果」与「总览」表述无冲突（人工复核 + grep）

## 4. 收尾

- [x] 4.1 schema ↔ 模板双面回归。验证：`check_report_schema.py --type governance` `rc=0`；`--all` 的 `test` 类型存量漂移不属本 change 对象（记「存量红」不修）
- [x] 4.2 change 校验。验证：`openspec validate "align-governance-report-shape" --type change` `rc=0`

## Workflow follow-up

- 准出与准入按项目流程执行；本 change 不改报告渲染器，无需制品预热。
- 归档前确认 `aind-feature-discard` 仍能按三张交接表读取（读取口径未变）。
