# Tasks

## 1. 契约落盘

- [x] 1.1 `norms/core/reclaim-contract.md` §三 在「失败」态下增子因 `blocked-shell`（注册已移除 + 目录空 + 节点删不掉），与 `path` / `proof` 同级为附加投影字段、不改四态闭集。验收：`check_norms.py` 0 error，四态行数未变。
- [x] 1.2 `norms/core/safety-redlines.md`「删除终态四项核查」补处置序列：退避重试 3 次 → 采集宿主锁诊断（取不到记 `unknown`）→ 终态记 `失败(blocked-shell)`，交 `and-feature-discard`；[禁止] `--force` / 换载体绕过。验收：`check_norms.py` 0 error。
- [x] 1.3 重生成快照。验收：`check_core_snapshot.py` 输出 OK（19 件），`reclaim-contract` / `safety-redlines` 生成头哈希与 core 一致。

## 2. 辅助脚本

- [x] 2.1 新增 `skills/_shared/worktree_shell_clean.py`：先断言「目录存在且为空（可选 `--repo` 校验注册已移除）」，再退避重试空目录删除（3 次），失败输出锁诊断 JSON（`cwd_inside` / `last_error` / `holders`，取不到记 `unknown`）；非空目录拒绝 rc=2；目录不存在记已收敛 rc=0；`--dry-run` 只诊断不删。验收：脚本 docstring 写明只删空目录；实跑见 4.1。
- [x] 2.2 单测 `skills/_shared/tests/test_worktree_shell_clean.py` 6 例全绿：空目录回收 / 目录不存在已收敛 / 非空拒绝 / dry-run 不删 / 重试后 `blocked-shell` / cwd 占用诊断。验收：`python -m pytest skills/_shared/tests/test_worktree_shell_clean.py` 6 passed。

## 3. 流程指针

- [x] 3.1 `norms/flow/discard-standards.md` §四 本地 worktree 删除步补调用面：空壳删不掉 → `worktree_shell_clean.py` 退避重试并记 `blocked-shell`；判据指 `./norms/core/reclaim-contract.md` §三（不复述判据）。验收：该句为调用面 + 指针，`check_norms.py` 0 error。

## 4. 集成验收

- [x] 4.1 本机复现空壳锁：用 `cmd /c cd <空目录> && timeout` 持有 cwd → `worktree_shell_clean.py temp/shell-demo` 输出 `blocked-shell`（`attempts=3`，`last_error` = `WinError 32 另一个程序正在使用此文件`，`cwd_inside=false`，`holders=unknown`，rc=1）；释放持有者后再跑 → `reclaimed`（`attempts=1`，rc=0）。验收：两态输出与描述一致（已实测）。
- [x] 4.2 四项终态在「空壳 + 删除失败」时按 `失败(blocked-shell)` 记（不再反复上报未收敛）：由 1.1/1.2 的契约与 2.1 的输出契约共同满足；报告侧按 `blocked` 状态 + 子因落行。验收：脚本输出可被报告直接引用（status / attempts / diagnostics 三键齐备）。

## Workflow follow-up

- 下一轮 discard 实跑若遇真实空壳，用本工具落 `blocked-shell` 并在报告「异常」节引用诊断；如证明锁来自本 agent 自身（`cwd_inside=true`），先 `cd` 离开再重试。
