# Proposal: adjust-iteration-batch-granularity（迭代批次粒度细化到日）

## Why

- **月内多迭代时序不可读**：本仓运营节拍为日级——2026-11-08 单日准入 2 个 change、在途 6 个分支；月批次下同月迭代按 `feat_dir` 字母序排列，目录扫描看不到时间线。
- **展示消歧缺失**：同月同名 `feat_dir`（同名分支重做 / 回滚重做）的目录名无法区分（身份正确性由页脚兜底，但展示面混淆）。
- **与既有运营口径错位**：收口报告编号（`T2 20261108-0`）、各工件「最后更新」均为日粒度；批次月粒度是体系里唯一粗于日的时序标记。
- **改动窗口唯一**：新布局采纳数为 0——布局提交（`2d6125a`）当日落地，唯一将采纳新布局的 `add-async-test-verbs` 三件套尚未创建目录。此刻改零存量搬运；此后每个按月落地迭代都在积累重定位成本。

## What Changes

- **批次概念**：受理月批次 → 受理日批次（`YYYY.MM` → `YYYY.MM.DD`）。受理日 = 迭代受理时刻快照，不随迭代时长漂移；仍由人建目录时写入，入口与门禁照旧 [禁止] 自行发明批次。
- **引擎正则**（2 处）：`skills/_shared/dev_notes_layout.py` `_ITER_RE`（目录名快路径）与 `skills/_shared/worktree_merge_check.py` `RE_FOOTER_BATCH`（页脚批次锚）改为精确 `\d{4}\.\d{2}\.\d{2}`。
- **入口解析**：`deploy/deploy.sh` `iter_dir()` 快路径同步识别日粒度前缀。
- **规范措辞**：`norms/AGENTS-docs.md` §1.8（布局与身份权威描述）、`norms/AGENTS-test.md`、`norms/AGENTS-glossary.md`（迭代术语）、`norms/agents-defaults.yaml`（layout.dev_notes）——「受理月批次」改「受理日批次」；存量边界条款补一句「新布局月粒度目录零采纳，无迁移规则」。
- **模板与声明面**：三份模板（`skills/_shared/templates/dev-notes/{requirements,design,test-plan}.md`）骨架 `- 批次：<YYYY.MM.DD>`；`skills/_shared/templates/qualify-report.md`、`dev-notes/README.md`、`openspec/config.yaml` 同步。
- **测试**：pytest 断言同步（`test_dev_notes_templates.py` / `test_worktree_merge_check.py`）；契约套件 `deploy/tests/entry-contract.test.sh` 补 `iter_dir` 最小场景组（日格式命中 / 页脚确认 / 页脚不符 fail-closed）——补布局提交遗留的零覆盖。

## Capabilities

（本 change 为纯规范措辞 + 工具正则调整，无 spec 级行为变化；`.openspec.yaml` 已置 `skip_specs: true`，依据 §六.9 本仓不设 specs。）

## Impact

- **无 BREAKING**：迭代身份权威 = 迭代 `README.md` 页脚 `**分支**` 全 ref（fail-closed 判定不变），批次格式变化不影响机器判定；目录名本就只是组织标签。
- **存量零迁移**：旧布局树（`dev-notes/requirements|proposals|test-plans/<change>/`）不在范围（既有存量边界条款维持）；新布局月粒度目录采纳数为 0，无需迁移规则，条款补声明即可。
- **同分支双 change 承载**（用户裁定）：本 change 与 `add-async-test-verbs` 同 worktree 同分支承载——迭代三件套由异步迭代统一迁移（受理日 `2026.11.07` 前缀，spike 执行日）并覆盖本 change 内容（R 项 / D 项增行 + systest 表态理由改写：engine 变化使 pytest 进义务面）；admit 时两 change 一并归档。
- **执行序依赖**：本 change 在 rebase 取齐 master（含 `2d6125a`）后实现——`dev_notes_layout.py` 为 `2d6125a` 新建文件，rebase 前实现会产生 add/add 冲突；异步实现轮随后进行。
- **影响文件清单**：`skills/_shared/dev_notes_layout.py`、`skills/_shared/worktree_merge_check.py`、`skills/_shared/tests/test_dev_notes_templates.py`、`skills/_shared/tests/test_worktree_merge_check.py`、`deploy/deploy.sh`、`deploy/tests/entry-contract.test.sh`、`norms/AGENTS-docs.md`、`norms/AGENTS-test.md`、`norms/AGENTS-glossary.md`、`norms/agents-defaults.yaml`、`skills/_shared/templates/dev-notes/*.md`（三份）、`skills/_shared/templates/qualify-report.md`、`dev-notes/README.md`、`openspec/config.yaml`。
