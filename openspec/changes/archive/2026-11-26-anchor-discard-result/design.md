# Design

## Context

- `norms/core/report-contract.md` 定义报告类型、envelope、生命周期；`governance` 类为 `overview-then-result`（总览先落、结果后补），「缺任一必填字段 → validator 报错，报告不得入库」。
- `skills/_shared/tests/check_report_schema.py` 已能对某一实际报告做结构校验（`--type <t> --report <md>`：必填节存在且有序）。
- 2026-11-16 214000 报告结果节停在 `<!--RESULTS-->`；无任何调用点跑过 validator。

## Goals / Non-Goals

**Goals:**

- 「结果节回写」从约定变成**可机械判定的前置**：空节 → 校验失败 → 报告不得视为完成。
- 调用点写在 skill 标准里，不需要每个执行者自己想起来。

**Non-Goals:**

- 不改报告节结构与列语义（schema 的 `sections` 不动）。
- 不评报告内容质量（只用「非注释、非占位」判空）。
- 不回改历史报告。

## Decisions

### D1 判断空节的工作交给既有 validator

`check_report_schema.py` 已是结构校验的唯一入口；新增独立脚本会造成两套报告校验。扩展它是唯一合理的落点：只在「必填节非空」上加一条断言，复用 `dev_notes_layout.py` 的占位检测口径（HTML 注释、模板占位符、只有结构键）判「空」。

### D2 调用点在 flow 标准，不在入口

入口（`deploy/deploy.sh`）不产出治理 / 废弃报告；报告由 `and-env-tidy` / `and-feature-discard` 写。因此调用点写在 `norms/flow/governance-standards.md` 与 `norms/flow/discard-standards.md` 的收尾条里（命令 + 指针），结构仍归 `skills/_shared/templates/reports/*.md` 与 `report-contract.md`。

### D3 历史报告冻结

214000 的结果节不回填；只在台账 / 收口报告留「历史缺陷」指针。回填会篡改历史证据，且与「报告是当时事实」的语义冲突。

## Risks / Trade-offs

- [Risk] 「非空」断言误伤合法报告（例如结果节只有一张表格）→ Mitigation：判定为「存在至少一行非注释、非占位、非纯结构键的内容」；表格数据行算内容。
- [Risk] 报告写到一半被校验打断 → Mitigation：校验放在收尾（结果节写完之后），不是写完总览就跑。
- [Trade-off] 校验器有了内容级断言，职责略扩；换来的是一次调用即可阻断「动作做完了记录空着」。
