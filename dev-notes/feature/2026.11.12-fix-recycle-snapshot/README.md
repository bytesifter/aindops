# 2026.11.12 fix-recycle-snapshot 迭代索引

本迭代承载「残留物回收链拉回设计」：入口判据解耦与 Job 持有期（止血）、tidy 只读化 / discard 三档兜底 / admit 六件套（补链）、存量归零 episode（清偿）。

- 执行场地：worktree `.agents/worktrees/fix-recycle-snapshot`，分支 `feature/fix-recycle-snapshot`。
- 承载 change：`close-reclaim-chain`（`openspec/changes/close-reclaim-chain/`）。
- 落地证据：治理报告 `dev-notes/governance/20261112-142700/`（含 `inventory/` 逐条 SHA 与 rc）；本迭代 `test-reports/` 落分层证据。
- 迭代与 worktree / 分支不绑定：分支名只作执行场地，迭代身份由下方清单声明。
- 证据寻址默认落在本目录 `test-reports/`；入口未命中时回落根 `dev-notes/test-reports/<feat_dir>/`。

**批次**：2026.11.12
**change 清单**：close-reclaim-chain
**内容面**：code
**分支**：feature/fix-recycle-snapshot

> 注：`**分支**` 为**兼容注记**（入口迭代解析器仍按它定位 `test-reports/`），规范按「旧行读入忽略」处理，不参与迭代身份判定。
> 注：内容面记 `code`——本轮材料面为入口脚本与共享引擎；规范 / skill 文本改动（`AGENTS-deploy` §八/§3.2、`agents-defaults`、三份 skill 标准、`docs/` 四处口径）由确定性检查器 `check_norms`（errors 0）与 `check_skill_contracts`（0 命中）覆盖，未另调 norm / design 审计（改动为口径与指针重排，无新设计结论）。
