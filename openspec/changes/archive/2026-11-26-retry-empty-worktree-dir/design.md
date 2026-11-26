# Design

## Context

- `norms/core/safety-redlines.md` §三 的「删除终态四项核查」给出三态：已收敛 / 空壳残留 / 删除未生效；空壳残留的处置只有「删除空目录（普通目录删除）」一句。
- 实测（Windows）：`git worktree remove` 后注册已移除、目录为空，但 `Remove-Item` / `rmdir` / `Directory::Delete` 均报「being used by another process」；无进程 CommandLine 命中，锁来源不可定位。
- `norms/core/reclaim-contract.md` §三 的四态账是 reclaim 动作的状态投影，闭集为「已回收 / 已不存在 / 不应删 / 失败」，并已引入附加投影字段 `path` / `proof`。

## Goals / Non-Goals

**Goals:**

- 空壳删不掉时有一个**可记录、可复验**的终态，而不是「对象停在原地」。
- 重试与锁诊断可机械执行，不靠人反复手敲命令。

**Non-Goals:**

- 不引入 `--force`、不改 `git worktree remove` 语义、不换载体绕过。
- 不递归删除非空目录。
- 不改四态闭集的名称与语义（只加子因与字段）。

## Decisions

### D1 四态闭集不动，「失败」增子因 `blocked-shell`

新增第五态会破坏「四态账」的契约名与所有引用该表的检查（`check_*` 与报告模板）。把「空壳删不掉」表达为 `失败` 的子因（与 `path` / `proof` 同层级的附加投影字段），既保留闭集，又让终态可区分。

### D2 辅助脚本只碰「注册已移除 + 目录为空」的目录

先断言两条前提（`git worktree list` 无该注册、目录内文件数为 0），再退避重试删除；非空即拒并输出原因。这样脚本不会成为「递归删除」的后门。

### D3 锁诊断取不到就记 `unknown`，不阻塞终态

Windows 句柄工具（如 `handle.exe`）不保证存在；诊断字段允许 `unknown`，终态仍写 `失败(blocked-shell)` 并交 discard，避免「因为查不到持有者所以永远不结案」。

## Risks / Trade-offs

- [Risk] 重试 3 次仍失败 → Mitigation：记 `blocked-shell` 并交 `and-feature-discard`；不再无限重试，也不升级手段。
- [Risk] 句柄占用来自本 agent 自身（例如 shell cwd 在该目录）→ Mitigation：诊断输出 cwd 链（已知的自家占用来源），提示先 `cd` 离开；这也是本轮实测的可能成因。
- [Trade-off] 终态从「三态」变「三态 + 子因」 → 报告与 C 表多一个字段，但比新增状态便宜。
