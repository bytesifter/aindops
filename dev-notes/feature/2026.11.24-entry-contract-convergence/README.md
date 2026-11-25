# 迭代：entry-contract-convergence（2026.11.24）

入口契约收敛批：把「入口动词契约 / T2 契约断言 / 目标机 Job 树一致性」三件收敛为可信的机械事实，使 master 集成验证（T2）的 e2e 层不再每轮必红。

- 批次派发：`and-workitem-dispatch` 于 2026-11-24 锁定 F-59 / F-131 / F-162 / F-99 / F-89（台账提交 `3187846d..5a607485`，已推送 `origin/master`）。
- 本迭代树承载本批 5 个 change（同树多 change，批次形态见 `ledger-standards.md` §八）。
- 实施顺序（已裁决 2026-11-24）：`pin-contract-test17-evidence-sandbox`（F-131，解沙箱失供）→ `fix-entry-contract-dup-assertions`（F-162，改断言）→ `guard-job-worktree-snapshot`（F-59，执行树快照）→ `document-async-verbs-and-ns-derivation`（F-99）→ `sync-deploy-port-verbs`（F-89）。前两件同改 `deploy/tests/entry-contract.test.sh` 组 (17)，顺序不可颠倒。
- 证据寻址默认落本目录 `test-reports/`。

**批次**：2026.11.24
**change 清单**：guard-job-worktree-snapshot，pin-contract-test17-evidence-sandbox，fix-entry-contract-dup-assertions，document-async-verbs-and-ns-derivation，sync-deploy-port-verbs
**内容面**：mixed

**最后更新**：2026-11-24
**版本**：0.2
