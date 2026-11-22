# 迭代测试计划：skill-evidence-engine

- 分支：feature/skill-evidence-engine
- 批次：2026.11.22

## 覆盖取舍

- 覆盖 R-1 ~ R-7：门禁口径（R-1/R-2）、收口证据（R-3/R-4）、台账写链（R-5）、副本可见（R-6）、携带集 phantom（R-7）。
- 本迭代改的是**收口链自身工具面**：门禁判定器、证据契约与模板、台账写入口、副本同步、携带集派生。风险集中在「判据被改错 → 后续所有门禁失真」，因此以单元测试 + 契约测试为主，系统内验证次之。
- unit 层覆盖新增判据函数（口径哈希、四态比较、判定器自校验、bootstrap 触发、窗口类、`append` 即渲染、phantom 过滤）——这些是纯函数，成本低、回归价值高。
- systest 覆盖「入口动词链」（`deploy.sh` check/build/up 与 `test --layer`），必须在目标机 101 的执行位内跑才有意义；本机无 kubectl，不能代表目标机结论。
- e2e 覆盖真实部署链（build → up → check → smoke → recycle）。是否本轮执行待定：目标机正常，但代价是分钟级；若取舍为不跑，`test-plan` 需在表态段写 `not_needed` 并给出理由。
- 结论：三层**建议全 needed**，但最终由人确认（下方表态段留空槽位，未填视同 needed、从严）。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "test_units 声明 andops / cli 两单位，unit 层为义务层"
  - layer: systest
    stance: not_needed
    reason: "本项目零工作负载（deploy 空镜像清单），test_units 未声明 systest 层，无义务单位可跑"
  - layer: e2e
    stance: not_needed
    reason: "无应用入口与用户场景；入口全链由 static 检查与 deploy/tests/entry-contract.test.sh 覆盖"
```

## 通过标准

- **unit**：`python -m pytest skills/_shared/tests/` 全绿（含 `test_worktree_merge_check.py` 124 例、`test_workitem_ledger.py` 49 例、`test_worktree_branch_changes.py` 16 例、`test_local_copy_sync.py` 7 例）。
- **systest**：目标机 101 的迭代 worktree 内 `test --layer systest` 通过（`summary.json` 的 `status=pass` 且 `code_fingerprint` 与当前树一致）。
- **e2e**：`test --layer e2e` 的整项目演练证据 `status=pass`；若本轮不跑，`not_needed` 理由须写「本轮改动不触碰用户场景，且入口全链已由 systest 覆盖」之类可复核结论。
- 三层证据落 `dev-notes/feature/2026.11.22-skill-evidence-engine/test-reports/latest/<层>/`，`runs/` 与目标机集合相等。
- 契约测试：`deploy/tests/entry-contract.test.sh` pass/fail=0（本轮已跑 213 pass）。
