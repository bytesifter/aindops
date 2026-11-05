# 任务 4.2 端到端演练留档：测试 change 走 qualify 门禁两态

- 日期：2026-11-05
- 方式：临时 fixture worktree（系统临时目录，change 名 `test-triad-drill`，纯文档变更 fixture）跑 `worktree_merge_check.py`，不触碰仓库真实 `dev-notes/`；引擎同 qualify 门禁消费路径（同一 `judge()` 入口）。
- 态一（`state1-blocked.json`）：requirements / proposals 齐、test-plans 缺 → `allowed: false`，`docs_triad.test-plans: missing`，reasons 含补课路径（缺哪个文件 + 落点指引 + 判据指针）。
- 态二（`state2-passed.json`）：补齐 test-plans（三层显式豁免 + R-1 互引齐）→ `allowed: true`，`docs_triad` 全 `ok`，reasons 空。
- 判读：fail-closed 与放行两态均有运行证据；「先缺被拦 → 补齐后过」路径按 D3 生效，无过渡期。
