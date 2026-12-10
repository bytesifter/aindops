# Proposal

## Why

本轮三条缺陷同源：**收口报告是人写散文，校验器只查节结构，结论字段与数字都不可机械复核**。

- **F-45**：`2026.11.13-closeout-chain-gaps` 的 `test-plan.md` 在同一文件内自相矛盾——`:14-16` 表态段写 systest `needed`，`:25` 散文表却写「否」、覆盖列「—」。读者按散文表会误判 systest 豁免。
- **F-06**：全仓没有真实报告的体例校验器。既有偏差报告 `2026.11.10-add-dsh-target/test-reports/qualify-report.md` 缺 `档位（profile）` 行、出现两个 `## 5.`、步骤 4 未记「可复核 CRITICAL 数」也未引用 `consistency-report.md`，而 `check_report_schema.py --report` 只判「必填节存在且有序」。
- **F-166**：`2026.11.26-align-norm-four-layers` 的准出报告把计数写反——报告称 `unit/andops 29 pass`、`systest/andops 723 pass`，证据面真值相反（`evidence/unit/andops/summary.json` `counts.cases=723`、`evidence/systest/andops/summary.json` `counts.cases=29`），迭代 `lifecycle.json` 证据行同源同错，下游按报告取数即得错值。

三条都在报告「体例 + 数字」这一个面上，都要改同一份校验器与同一份模板，故合并为一个 change。

## What Changes

- **F-45 口径修正**：`dev-notes/feature/2026.11.13-closeout-chain-gaps/test-plan.md` 散文表按表态段对齐（systest 改「是」、理由对齐表态段、覆盖列补 R 标识），文内追加一行更正注记。判据：同一文件内表态段与散文表无双语义。该迭代已归档，属「内部自相矛盾」类笔误——按 2026-12-09 人裁就地修（区别于「计划与实际偏离」类，后者只追加注记、不改正文）。
- **F-06 体例断言**：`skills/_shared/tests/check_report_schema.py` 的 `--report` 模式增真实报告断言——
  - 头部 `档位（profile）` 行存在且取值 ∈ {`delivery`, `smoke`}；
  - 必填节标题唯一（重复节标题判红）；
  - 步骤表 11 行齐、结局 ∈ {`执行`, `不适用`, `阻塞`}；
  - 步骤 4 行含「可复核 CRITICAL 数：<数字>」；
  - 步骤 4 结为「执行」时同目录 `consistency-report.md` 必须存在。
- **F-166 计数对拍（形态 C）**：`skills/_shared/templates/qualify-report.md` 把「要点」的证据行固定为机器可解析写法（`<layer>/<unit> <n> pass` / `e2e <n> case pass` / `checks/<name> rc=0` / `<layer> exempt`）；`check_report_schema.py` 解析该固定模式，并在传入 `--evidence-root` 时与 `latest/<layer>/<unit>/summary.json`、`latest/checks/<name>.json` 逐项对拍。不传参时只校验格式——存量报告不回改、不误伤。
- **命令口径修正（附带）**：`skills/aind-feature-qualify/references/verify-standards.md` 步骤 10 记 `--type qualify <路径>`，脚本实际只认 `--report <路径>`（无位置参数）；改为 `--report <路径> --evidence-root <latest>`，并消解 2026.11.27 报告里未登记的待登记-5。
- **非目标**：不改模板节结构、不开新节；不追溯存量报告；不动 `governance` / `discard` 类型的既有红（F-177 另批）。

## Capabilities

本项目不设 specs（根 `AGENTS.md` §六.9；`.openspec.yaml` 声明 `skip_specs: true`）。本次改的是报告校验器与报告模板，不新增能力行为规格。

### New Capabilities

（无）

### Modified Capabilities

（无）

## Impact

- 校验器：`skills/_shared/tests/check_report_schema.py`（新增真实报告断言与计数对拍）+ 其单测
- 模板：`skills/_shared/templates/qualify-report.md`（要点证据行固定写法、填写规则）
- 门禁调用点：`skills/aind-feature-qualify/references/verify-standards.md` 步骤 10（命令与参数口径）
- 冻结文档：`dev-notes/feature/2026.11.13-closeout-chain-gaps/test-plan.md`（一处口径 + 一行更正注记）
- 副本：`.dsh/skills/` 镜像同步（`check_skill_copy_sync` 判 0 不一致）
- 台账承接：F-45 / F-06 / F-166（`dev-notes/issues.md`）

## 上游引用

- 报告契约（envelope / 生命周期 / 冻结口径）：`norms/core/report-contract.md` §四 / §五 / §七
- 报告体例唯一权威：`skills/_shared/templates/qualify-report.md`
- 报告 schema：`skills/_shared/templates/reports/qualify.md`
- 准出门禁第 10 门：`skills/aind-feature-qualify/references/verify-standards.md` §三
- 三件套与表态段：`norms/core/AGENTS-docs.md` §1.8；`skills/_shared/templates/dev-notes/test-plan.md`
- 台账来源：`dev-notes/issues.md` 的 F-45 / F-06 / F-166

## 触碰路径

```text
dev-notes/feature/2026.11.13-closeout-chain-gaps/test-plan.md
skills/_shared/tests/check_report_schema.py
skills/_shared/tests/test_check_report_schema.py
skills/_shared/templates/qualify-report.md
skills/aind-feature-qualify/references/verify-standards.md
.dsh/skills/_shared/tests/check_report_schema.py
.dsh/skills/_shared/tests/test_check_report_schema.py
.dsh/skills/_shared/templates/qualify-report.md
.dsh/skills/aind-feature-qualify/references/verify-standards.md
```
