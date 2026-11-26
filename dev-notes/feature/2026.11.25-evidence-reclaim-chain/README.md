# 迭代：evidence-reclaim-chain（2026.11.25）

证据 / 回收链批（台账系列 I）：把「证据产生 → 残留判定 → 回收动作 → 记录回写」四段的既有缺陷收敛为 8 条 change。

- 批次派发：`and-workitem-dispatch` 于 2026-11-25 锁定 F-71 / F-74 / F-61 / F-100 / F-75 / F-80 / F-84 / F-86（台账提交 `a250ed2e..f86e2040`，已推送 `origin/master`）。
- 执行顺序建议按依赖：判据类（F-86 / F-80）→ 记录类（F-74）→ 产生类（F-71 / F-75）→ 回收类（F-84 / F-100 / F-61）。
- 证据寻址默认落本目录 `test-reports/`；三件套在准出阶段按 `and-iteration-draft` 起草。
- 待登记（master 侧）：规范正文相对链接基址不统一（读法约定，可与 F-169 同族；见收口报告「实施发现 / 待登记清单」）。

**分支**：feature/evidence-reclaim-chain
**批次**：2026.11.25
**change 清单**：trace-garbled-evidence-path, anchor-discard-result, recycle-pod-health-aware, extend-once-domain-reclaim, audit-workspace-strays, clarify-ignored-exemption-coverage, retry-empty-worktree-dir, exclude-deploy-baseline-from-residue
**内容面**：mixed

**最后更新**：2026-11-26
**版本**：0.1
