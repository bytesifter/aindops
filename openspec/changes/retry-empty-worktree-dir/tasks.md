# Tasks

## 1. 契约落盘

- [ ] 1.1 `norms/core/reclaim-contract.md` §三 在「失败」态下增子因 `blocked-shell`（注册已移除 + 目录空 + 节点删不掉），并说明它与 `path` / `proof` 同级为附加投影字段、不改四态闭集。验收：`check_norms.py` 0 error，且该节仍只有四态行。
- [ ] 1.2 `norms/core/safety-redlines.md`「删除终态四项核查」补处置序列：退避重试 3 次 → 采集宿主锁诊断（取不到记 `unknown`）→ 终态记 `失败(blocked-shell)`，交 `and-feature-discard`；[禁止] `--force` / 换载体绕过。验收：`check_norms.py` 0 error。
- [ ] 1.3 重生成两件快照（`sync_core_snapshot.py`）。验收：`check_core_snapshot.py` 输出 OK，两年快照生成头哈希与 core 一致。

## 2. 辅助脚本

- [ ] 2.1 新增 `skills/_shared/worktree_shell_clean.py`：入参一个目录；先断言「注册已移除 + 目录为空」，再退避重试删除（3 次），失败输出锁诊断 JSON（占用进程 / 句柄类型 / cwd 链，取不到记 `unknown`）。非空目录直接拒绝并 rc=2。验收：脚本 docstring 写明只删空目录；`--dry-run` 只输出诊断不删。
- [ ] 2.2 为 2.1 写单测（`skills/_shared/tests/test_worktree_shell_clean.py`）：空目录删除成功、非空目录拒绝、模拟占用输出 `blocked-shell`。验收：`python -m pytest skills/_shared/tests/test_worktree_shell_clean.py` 全绿。

## 3. 流程指针

- [ ] 3.1 `norms/flow/discard-standards.md` 本地工作树删除条补一句：空壳终态按 `blocked-shell` 记，候选面不再因「目录节点未消」反复上报。验收：该句为指针 + 一句话口径（不复述 safety-redlines 正文），`check_norms.py` 0 error。

## 4. 集成验收

- [ ] 4.1 在本机复现一次空壳：`git worktree remove` 后保留空目录并用辅助脚本处置；若删除成功记「已收敛」，若失败输出 `blocked-shell` JSON 并引入报告。验收：脚本输出与实际终态一致，报告中该对象有明确终态而非空白。
- [ ] 4.2 确认四项终态核查在「空壳 + 删除失败」时不再判为「未收敛反复上报」。验收：用 4.1 的对象跑一遍 discard 的复核逻辑，输出为 `失败(blocked-shell)` 且带诊断。

## Workflow follow-up

- 若 4.1 证明锁来自本 agent 自身（cwd 落点），在准出报告记「宿主自占用」这一成因，供后续轮次优先排除。
