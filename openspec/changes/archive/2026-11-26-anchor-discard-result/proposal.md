# Proposal

## Why

治理 / 废弃报告要求「总览节动手前先落盘、结果节动手后补落」（`norms/core/report-contract.md` 的 `overview-then-result` 生命周期），但 2026-11-16 214000 那份报告结果节停在 `<!--RESULTS-->`（`dev-notes/governance/20261116-214000/report.md:240-244`），动作已做而记录为空。校验器 `skills/_shared/tests/check_report_schema.py --type governance --report <md>` **本来就存在**，只是没有任何调用点——于是「结果节必须回写」一直是没人执行的约定。

影响：执行后记录不可复核；下一轮 `and-feature-discard` 授权以过时清单为基线；「丢失清单」与实际删除对不上。

## What Changes

- `norms/core/report-contract.md` 增收尾前置：治理 / 废弃报告在写结果节之后、报告视为完成之前，[必须] 跑 `check_report_schema.py --type <governance|discard> --report <本报告>`，非零即停并补写。
- `skills/_shared/tests/check_report_schema.py` 增「必填节非空」断言：`结果` 节（以及 `要点` / `总览`）不得只含 HTML 注释或占位；空节判红（与 `dev_notes_layout.py` 的占位检测同口径，只做存在性与非占位，不判内容质量）。
- `norms/flow/governance-standards.md` 与 `norms/flow/discard-standards.md` 各增一个**调用点**（指针 + 命令），[禁止] 复述节结构（结构权威仍在模板 / schema）。
- 历史那份 214000 报告按冻结件不回改，只在台账 / 收口报告留「历史缺陷」指针。

## Capabilities

本仓 `openspec/` 不设 specs（见 `AGENTS.md` §六.9）；本 change 改报告完成口径与校验器断言并加调用点，无 spec 级行为声明。`.openspec.yaml` 置 `skip_specs: true`。

### New Capabilities

无（同上）。

### Modified Capabilities

无（同上）。

## Impact

- 契约：`norms/core/report-contract.md`（完成口径）。
- 工具：`skills/_shared/tests/check_report_schema.py`（非空断言）。
- 流程：`norms/flow/governance-standards.md`、`norms/flow/discard-standards.md`（调用点）。
- 不影响历史报告文件；不影响报告结构（节名 / 列语义不变）。

## 触碰路径

```text
norms/core/report-contract.md
skills/_shared/tests/check_report_schema.py
norms/flow/governance-standards.md
norms/flow/discard-standards.md
```
