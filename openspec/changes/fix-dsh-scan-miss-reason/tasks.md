# Tasks

## 1. 枚举面扩展

- [ ] 1.1 编写测试：`skills/_shared/tests/test_dsh_sessions.py` 增用例——构造「会话目录存在于 `~/.dsh/sessions/` 但对应 worktree 已删」的夹具，断言该会话被扫描、`directory` 仍为原始 cwd、`category = orphan`；再构造前缀相邻项目（`--D-code-andops2--`）断言不被误收。验证：实现前红、实现后绿。
- [ ] 1.2 实现代码：`skills/_shared/dsh_source.py` 的 `project_session_dirs` 增全域前缀预筛 + 分隔符边界 + cwd 校验，返回 `{目录: worktree|None}`；碰撞记 `ambiguous`（fail-closed）。验证：调用方签名兼容，既有 `test_worktree_inventory.py` 不回归。

## 2. 归属态与记因

- [ ] 2.1 编写测试：断言 `scan` 的 `reasons["sessions"]` 含 `orphan-dirs:<n>` 与逐因 `skipped:<reason>` 计数；断言被跳过的目录必落一类计数（无静默）。验证：用例覆盖三类跳过因。
- [ ] 2.2 实现代码：`dsh_sessions.scan` 对无现存工作树对应的目录照常产行（`directory` 保持原始 cwd，不新增枚举值、不替换为标记字符串）；归属类别交由既有 `category` 三值自动归口（`master` / `attached` / `orphan`）；`reasons` 结构化逐类计数，无法归类记 `degraded:unclassified:<n>`。验证：`build_sessions` / `archived_sessions` 双出口同口径；`category` 闭集未变。

## 3. 契约与现场复验

- [ ] 3.1 文档：`skills/_shared/references/inventory-contract.md` 的 `source_reasons.sessions` 补 `orphan-dirs` / `skipped` / `unclassified` 口径与「跳过必记因」要求。验证：字段名与实现一致（grep 对拍）。
- [ ] 3.2 测试：本机实跑一次盘点，比对「磁盘会话目录数」与「引擎 sessions 数 + 记因计数」守恒（差值必须被记因解释）。验证：守恒等式成立且差集为空；结果落 `test-reports/`。

## Workflow follow-up

- Archive the change after the project's review requirements are satisfied.
- Verify the archived result.
