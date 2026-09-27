# 盘点模块契约（worktree_inventory.py）

本文件是 `worktree_inventory.py` 的数据源与输出契约，供 AI 引用核对，不内嵌默认常量。

## 数据源端点与命令

| 数据 | 来源 | 调用 | 备注 |
|------|------|------|------|
| 会话清单 | opencode API | `GET /api/session?project=<id>&limit=1000` | 含 `location.directory`、`time.updated`（毫秒） |
| worktree 清单（已保存） | opencode API | `GET /api/worktree?projectID=<id>` | 响应 `{value:[{directory,strategy}]}` 或数组 |
| 仓库 worktree | git | `git worktree list --porcelain` | 含 branch/detached/bare |
| feature 分支 | git | `git for-each-ref --format=... refs/heads/feature/*` | committerdate: unix + iso8601 |

## CLI 回退

- 会话 API 失败 → `opencode session list --max-count 1000 --format json`（本地按 projectID 过滤），输出标记 `session_source: "cli"`
- worktree API 无 CLI 回退（git worktree list 已覆盖仓库侧）
- git 命令无回退需求

## 路径归一化规则

- 所有目录输出统一为正斜杠 `/`
- Windows 下 API 返回 `\`、git porcelain 返回 `/`，比较/输出前均归一为 `/`
- `session_by_dir` / `maps` 用归一化后的目录做精确匹配

## 输出 JSON 结构

```
{
  projectID, session_source,
  sessions: [{id, title, projectID, time_updated, time_created, directory}],
  worktrees_api: [{directory, strategy}],
  git_worktrees: [{directory, head, branch?, detached?, bare?}],
  feature_branches: [{name, committerdate_unix, committerdate_iso}],
  maps: [{directory, branch, detached, session_id}]
}
```

## 版本记录

- 2026-09-27：初版（当前 opencode 版本下 session/worktree 端点可用）
