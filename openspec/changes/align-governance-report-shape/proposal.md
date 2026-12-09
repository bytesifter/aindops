# Proposal

## Why

`skills/_shared/templates/governance-report.md`（正文骨架）经最近 5 轮演进（`F-95` / `D-19` / `F-138` / `F-70` / `F-151`）长到 14 个 H2 + 8 个 H3，而 `skills/_shared/templates/reports/governance.md`（schema 声明）停在 2026-11-13：`python skills/_shared/tests/check_report_schema.py --type governance` 稳定报 11 条（7 节缺失 + 1 顺序 + 3 表列名不符），模板模式恒红。根因是**同一份报告结构有两个权威**：schema 声明人读长尾节，骨架每轮自行增节，schema 永远追不上。次生问题：骨架没有 `## 结果` 节，而 `report-contract.md` §五 要求 `overview-then-result` 报告的「结果节非空是完成前置」。

## What Changes

- **裁决权威归属**：以**现行骨架**为权威（它是 AI 实际填写、`aind-feature-discard` 实际消费的载体），schema 重写为**交接契约**：
  - `sections（必填）`收敛为 6 节：要点 / 总览 / 候选对象（未合并）/ 派生残留（无主）/ 已合并载体残留（无主）/ 结果；
  - 其余长尾节（残区 / 目标机分支残留 / 已归档会话 / 幽灵会话 / 目标机游离工作树 / stash 残留 / 生命周期对象清单 / 体积预算 / 动作结果）转 `sections（可选）`，骨架可自演进、schema 不再追；
  - `tables` 三张交接表列名逐字对齐骨架（候选表含会话对象，故不设「尖端 SHA」列）。
- **补 `## 结果` 节**（骨架，放在「动作结果（证据）」之后、「填写规则」之前），满足 `report-contract.md` §五 的完成前置；版本记录追加一行。
- **校验口径**：模板模式只校活跃骨架；`--report` 只对活跃面新报告使用，冻结报告不回改。

## Capabilities

### New Capabilities

- 无。本仓 `openspec/` 不设 specs（根 `AGENTS.md` §六.9），`.openspec.yaml` 已声明 `skip_specs: true`。

### Modified Capabilities

- 无。

## Impact

- `skills/_shared/templates/reports/governance.md`（schema 重写，版本 2.0 → 2.1）
- `skills/_shared/templates/governance-report.md`（补 `## 结果` + 版本记录）
- `skills/_shared/tests/test_governance_report_template.py`（断言随结构更新）
- 消费面 `aind-env-tidy` / `aind-feature-discard` 的读取口径不变（仍读三张交接表与稳定节）
- 非目标：`dev-notes/governance/` 混放 integration 报告的类型与落点问题另立

## 触碰路径

```
skills/_shared/templates/reports/governance.md
skills/_shared/templates/governance-report.md
skills/_shared/tests/test_governance_report_template.py
skills/_shared/tests/test_report_contract.py
skills/aind-env-tidy/references/governance-standards.md
```
