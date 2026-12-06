# 迭代：converge-ledger-delivery-chain（2026.12.05）

交付链与台账批（批次计划 C 批，7 条）：已立并完成 apply 的 change 为 `deembed-ledger-doc-header-names`（台账四册文档头去 skill 名）；D-38 `streamline-dispatch-batch-plan`、D-39 `add-worktree-switch-skill`、F-174 `dedupe-fingerprint-excludes`、F-179 `wire-stray-shellclean-into-closeout`、F-182 `fix-shell-clean-path-attribute`、F-181 `document-capability-boundary` 六项待 propose。

- 本迭代树（`feature/converge-ledger-delivery-chain`）为批次树，一行承载批次内 7 个 change。
- 页脚 `**change 清单**` 只声明**已立** change，随每项 propose 追加——门禁 `iteration_binding` 按「分支携带集 ↔ 清单」双向核对，提前声明未携带的 change 会判「声明了没做」fail-closed。
- 三件套由 `aind-iteration-draft` 于 2026-12-06 起草，首轮覆盖 `deembed-ledger-doc-header-names`；后续 change 落地时增补需求与判据（不覆盖既定条目）。
- 证据寻址默认落本目录 `test-reports/`，由 `aind-feature-qualify` 产出。

**批次**：2026.12.05
**change 清单**：deembed-ledger-doc-header-names
**内容面**：code

**最后更新**：2026-12-06
**版本**：0.1
