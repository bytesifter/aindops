# Tasks

## 1. 枚举面扩展

- [x] 1.1 编写测试：`skills/_shared/tests/test_dsh_sessions.py` 增用例——构造「会话目录存在于 `~/.dsh/sessions/` 但对应 worktree 已删」的夹具，断言该会话被扫描、`directory` 仍为原始 cwd、`category = orphan`；再构造前缀相邻项目（`--D-code-andops2--`）断言不被误收。验证：实现前红、实现后绿。实测：新增 4 例（枚举含孤儿 / 孤儿保留原 cwd / cwd 越界跳过 / 无会话文件计数），11 例全绿。
- [x] 1.2 实现代码：`skills/_shared/dsh_source.py` 的 `project_session_dirs` 增全域前缀预筛 + 分隔符边界 + cwd 校验，返回 `{目录: worktree|None}`；碰撞记 `ambiguous`（fail-closed）。验证：调用方签名兼容，既有 `test_worktree_inventory.py` 不回归。实测：前缀源落 `project_session_dirs`（`None` = 孤儿目录、cwd 校验落 `scan`）；`test_worktree_inventory.py` 3 个 `scan` 测试替身补 `project_root=None` 形参后 59 例全绿。

## 2. 归属态与记因

- [x] 2.1 编写测试：断言 `scan` 的 `reasons["sessions"]` 含 `orphan-dirs:<n>` 与逐因 `skipped:<reason>` 计数；断言被跳过的目录必落一类计数（无静默）。验证：用例覆盖三类跳过因。实测：`orphan-dirs=1` / `skipped=cwd-mismatch:1` / `skipped=no-session-file:1` / `skipped=subagent-archived` 四类均有断言。
- [x] 2.2 实现代码：`dsh_sessions.scan` 对无现存工作树对应的目录照常产行（`directory` 保持原始 cwd，不新增枚举值、不替换为标记字符串）；归属类别交由既有 `category` 三值自动归口（`master` / `attached` / `orphan`）；`reasons` 结构化逐类计数，无法归类记 `degraded:unclassified:<n>`。验证：`build_sessions` / `archived_sessions` 双出口同口径；`category` 闭集未变。实测：`_project_pairs` 增孤儿计数（`None` 不算 `partial`），`scan` 增 `orphan-dirs` / `skipped` 与 `project_root` 边界校验；`worktree_inventory.py` 调用点传 `project_root=master_dir`。

## 3. 契约与现场复验

- [x] 3.1 文档：`skills/_shared/references/inventory-contract.md` 的 `source_reasons.sessions` 补 `orphan-dirs` / `skipped` / `unclassified` 口径与「跳过必记因」要求。验证：字段名与实现一致（grep 对拍）。实测：`inventory-contract.md` §source_reasons 行已补三键与「[禁止] 静默跳过」。
- [x] 3.2 测试：本机实跑一次盘点，比对「磁盘会话目录数」与「引擎 sessions 数 + 记因计数」守恒（差值必须被记因解释）。验证：守恒等式成立且差集为空；结果落 `test-reports/`。实测（2026-11-24）：前缀目录 3 个、磁盘会话目录 96；引擎 active 70 + archived 19 + `skipped=subagent-archived:7` = 96，差值 0；`source_reasons.sessions` = `attribution=ok; orphan-dirs=2; source=dsh-projcache`（修复前盘上 68 / 引擎 63，漏扫 663e6b84 无记因）。

## Workflow follow-up

- Archive the change after the project's review requirements are satisfied.
- Verify the archived result.
