# Tasks

## 1. 判据与模板落盘

- [x] 1.1 在 `norms/flow/governance-standards.md`「审计（只读）」条增一句：`is_master=true` 的执行入口对象**不参与任何候选小节**（不成行，而非「保留并标注」）。验收：`Select-String -Path norms/flow/governance-standards.md -Pattern 'is_master'` 命中该句，且 `python skills/_shared/tests/check_norms.py .` 为 0 error。
- [x] 1.2 在 `skills/_shared/templates/governance-report.md` 残区表（`## 已合并载体残留（无主）` 等处）加一行脚注：「执行入口（部署基准 `master`）不在本表；其处置固定为 `keep`」。验收：`Select-String -Path skills/_shared/templates/governance-report.md -Pattern '部署基准'` 命中；`check_report_schema.py --type governance` 为**既有 red**（11 条 schema↔模板表头漂移，pre-existing，已记待登记），本任务验收为「findings 数与 master 基线相同（11）」——不新增 findings。
- [x] 1.3 在 `norms/flow/discard-standards.md` 的候选来源段补一句导航注记（纯指针、不复述判据）：取候选前若见 `master` 行应视为报告缺陷。验收：`Select-String -Path norms/flow/discard-standards.md -Pattern '执行入口不得出现在候选面'` 命中，且该段只引 `./norms/flow/governance-standards.md`、无判据正文复述。

## 2. 静态验收

- [x] 2.1 以 `dev-notes/governance/20261118-093255/report.md` 作反例：确认其中含 `/root/.andops/worktrees/andops/master`（`report.md:62`，历史缺陷可指认）；再对模板骨架断言残区表脚注存在（`:70`）。验收：两条 grep 结果与描述一致。

## Workflow follow-up

- 下一轮 `and-env-tidy`（master 侧）实跑后，对其报告做 `Select-String -Pattern 'worktrees/andops/master'` 零命中；命中则记缺陷回流本 change。该复核依赖另一 skill 的实跑，不进本迭代的准出门禁。
- 待登记（master 侧 register）：`skills/_shared/templates/reports/governance.md` 的 `tables` 段与 `skills/_shared/templates/governance-report.md` 实际表头漂移（11 条 findings），使 `check_report_schema.py --type governance` 模板模式恒红——需单独立项修 schema 或改守卫口径。
