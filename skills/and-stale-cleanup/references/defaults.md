# 默认值与可迭代配置（and-stale-cleanup）

本文件是 and-stale-cleanup skill 的可迭代默认值权威源：`SKILL.md` 只引用本文件，不内嵌默认值常量。

## 不活跃阈值

- **默认值**：`15` 天
- **覆盖方式**：调用者显式给出天数（如"清理 30 天前的"、"n 天"）时以调用者指定值为准
- **语义**：会话 `time.updated`、分支 `committerdate`、worktree `reflog` 最后时间**三种维度均距今超过该阈值**才纳入候选（三种同时满足）

## 其他可迭代默认值

| 配置项 | 默认值 | 说明 |
|--------|--------|------|
| opencode worktree 根 | `~/.local/share/opencode/worktree/` | 判定会话是否「有沙箱」；与 `opencode debug paths` 的 data 根一致 |
| 主干分支名 | `master` | 门禁与「已合并」判定的基准分支 |

> 变更纪律：修改默认值只改本文件，不改 `SKILL.md` 与 spec 正文（默认值属实现细节，行为契约不变）。
