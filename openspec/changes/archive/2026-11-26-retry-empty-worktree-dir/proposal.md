# Proposal

## Why

Windows 下 `git worktree remove` 把注册与内容都删掉后，空目录仍可能被其他进程占用（实测：`Remove-Item` / `rmdir` / `Directory::Delete` 均报「being used by another process」，且无进程 CommandLine 命中）。当前契约的「删除终态四项核查」只有三态（已收敛 / 空壳残留 / 删除未生效），**空壳残留的处置止于「删空目录」**；删不掉时无重试、无锁诊断、无终态记录，对象只能停在原地，四项终态中的「目录节点」永远达不成。

## What Changes

- `norms/core/reclaim-contract.md` 的三态账**不改闭集名称**（四态仍是「已回收 / 已不存在 / 不应删 / 失败」），在「失败」态下增**子因** `blocked-shell`：注册已移除 + 目录为空 + 目录节点删不掉（宿主锁），逐条记锁诊断。
- `norms/core/safety-redlines.md`「删除终态四项核查」补处置序列：空壳残留删除失败 → 退避重试（3 次，间隔递增）→ 采集宿主锁诊断（占用进程 / 句柄类型，取不到记 `unknown`）→ 终态记 `失败(blocked-shell)`，对象交 `and-feature-discard` 记录，[禁止] 用 `--force` 或换载体绕过。
- 新增只读辅助 `skills/_shared/worktree_shell_clean.py`：输入一个「注册已移除的空目录」，做空目录断言 → 退避重试删除 → 失败时输出锁诊断 JSON（供报告引用）。只删空目录，[禁止] 递归删除非空目录。
- `norms/flow/discard-standards.md` 的本地工作树删除条补一句指针：空壳终态按 `blocked-shell` 记，候选面不再把「目录节点未消」当未收敛反复上报。

## Capabilities

本仓 `openspec/` 不设 specs（见 `AGENTS.md` §六.9）；本 change 改删除终态口径、加只读辅助与流程指针，无 spec 级行为声明。`.openspec.yaml` 置 `skip_specs: true`。

### New Capabilities

无（同上）。

### Modified Capabilities

无（同上）。

## Impact

- 契约：`norms/core/reclaim-contract.md`（失败态子因）、`norms/core/safety-redlines.md`（终态处置序列）。
- 快照：上述两件重生成到 `skills/_shared/references/`。
- 新增工具：`skills/_shared/worktree_shell_clean.py`（只读 + 空目录删除）。
- 流程：`norms/flow/discard-standards.md`（指针一句）。
- 不引入 `--force`，不改 `git worktree remove` 语义。

## 触碰路径

```text
norms/core/reclaim-contract.md
norms/core/safety-redlines.md
skills/_shared/worktree_shell_clean.py
norms/flow/discard-standards.md
skills/_shared/references/reclaim-contract.md
skills/_shared/references/safety-redlines.md
```
