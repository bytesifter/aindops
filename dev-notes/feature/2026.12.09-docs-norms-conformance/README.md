# 迭代：docs-norms-conformance（2026.12.09）

本批收口 docs / 规范 / 取值面三类符合性欠账：内容面路由闭集补全、技术方案五篇补决策摘要与上游章节锚、`dev-notes/host/` 补内部结构、`pick_n` 措辞同词、skill-map 围栏标注、产品 tag 命名口径统一。

- 派发：`aind-workitem-dispatch` 于 2026-12-09 锁定 7 条台账项（F-14 / F-154 / F-155 / F-113 / F-129 / F-110 / F-111），承接 `2026.12.09-docs-norms-conformance/...`，台账提交已推送。
- 本批 6 个 change（一条分支承载，`AGENTS-workbench.md:101`）：F-110 与 F-111 同源合一 `align-product-tag-naming`；F-155 台账拟立名为 `align-host-doc-落点`（含中文，不合 change 名 kebab-case 惯例），立 change 时改定 `align-host-doc-placement`——台账去向回写待办（本批不写台账）。
- 探查发现两条台账条目已失效，结论如下（均支撑 master 侧关闭，本批不写台账）：
  - **F-129 三子项全部失效**：① charter「读者」「不覆盖」与 ③ README「特性」段由 `8ae130a3 docs(restructure)` 补齐；② skill-map 四张 ASCII 图的**开符**已由同笔 `8ae130a3` 加 `text`（首版 `cb59f7b1` 全无标注 → 现 `:12/:33/:54/:76` 均带 `text`，`:29/:50/:70/:92` 为闭合符、按语法本不该带语言）。台账原证据「`:12`、`:33`、`:54`、`:74` 四处无语言标注 fence」与实况相反。**任务 1.1 的"补标注"不可执行**（会给闭合符加语言而改坏文档），故该 change 挂起待裁决。
  - **F-111 判据脱管**：`docs/user-guide/windows-nginx-frontdoor.md` 实测不存在（已迁 `dev-notes/host/LAPTOP-54A5IK37/windows-frontdoor.md`，页脚仍 `1.2.0`）；`norms/core/AGENTS-docs.md` §1.4 只约束 `docs/**` 页脚，迁出即失去判据对象 → 建议以「判据脱管」关闭，依据写本次实测；不回改新址页脚。
- 根因登记：本批实测暴露「台账条目前置复效缺失」（83% 开放行证据不含路径、43% 指针不解析、陈旧条目无回溯关闭），已登记 `D-51`（`harden-ledger-entry-freshness`，69/P0），不属本批承接面。
- **废弃 1 个 change**：`clear-doc-conformance-debts`（F-129）经 apply 期核实，其唯一任务对象不存在——**三子项均已由 `8ae130a3` 修复**，其中 skill-map 四处围栏的**开符**已带 `text`（`:29/:50/:70/:92` 为闭合符，按语法本不该带语言；首版 `cb59f7b1` 全部无标注）。照原 tasks「补标注」会把闭合符改成开符、改坏文档，故按人裁（2026-12-09）废弃该 change 并从本清单移除，F-129 回 master 以「三子项均已修复」关闭。
- 证据寻址默认落本目录 `test-reports/`；三件套（requirements / design / test-plan）与测试按全三件套口径执行——本批触及 `norms/` 与 `skills/`，**不得**声明纯文档豁免（`AGENTS-docs.md` §1.8）。

**批次**：2026.12.09
**change 清单**：complete-content-face-routing, conform-technical-doc-obligations, align-host-doc-placement, align-priority-pick-n-wording, align-product-tag-naming
**内容面**：mixed

**最后更新**：2026-12-09
**版本**：0.1
