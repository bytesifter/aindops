# 分类判定模块契约（worktree_classify.py）

本文件是 `worktree_classify.py` 的分类口径与判定规则契约，供 AI 引用核对，不内嵌默认常量。

## 五类分组

| 分类 | 判定 | 处置 |
|------|------|------|
| `active_solidifiable` | 会话 location 在 opencode worktree 根下（有沙箱） | 可进入固化（analyze 提示） |
| `stale_cleanable` | feature 分支 + 各时间维度独立超龄标注 | 可进入清理（analyze 提示；merged 筛选在 cleanup 执行） |
| `detached` | git worktree 为 detached HEAD | 仅提示，不清理 |
| `no_sandbox` | 会话 location 不在 opencode worktree 根下 | 仅提示，不清理 |
| `non_feature` | 本地分支不以 `feature/` 为前缀 | 仅提示，不清理 |

## 阈值与时间维度

- 阈值默认 `15` 天，`--days` 参数覆盖
- 判定基准 `cutoff = now - days*86400`（秒）
- **各时间维度独立判定**（spec「各时间维度独立超龄」）：
  - 分支维度：`committerdate_unix`（秒）
  - 会话维度：`time.updated`（毫秒，>10^12 自动转秒）
  - worktree 维度：`git -C <dir> reflog -1 --format=%ct`（秒）
  - 任一维度超龄即标注 `stale_dimensions.<dim>=true`；不要求三者同时超
  - 时间戳缺失/未知 → 该维度返回 `null`，不算超龄

## 已合并判定

- `merged_into_master(branch)`：`git merge-base --is-ancestor <branch> master`（exit 0 = 已合并）
- 结果写入 `stale_cleanable.<item>.merged_to_master`；**最终清理筛选由 cleanup skill 执行**（本模块只标注）

## 输出 JSON 结构

```
{
  threshold_days, cutoff_unix,
  active_solidifiable: [{session_id, title, directory, time_updated, session_stale}],
  stale_cleanable: [{branch, directory, session_id, merged_to_master,
                     stale_dimensions:{branch,session,worktree},
                     times:{...}}],
  detached: [{directory, head}],
  no_sandbox: [{session_id, title, directory, time_updated}],
  non_feature: [{branch, directory}]
}
```

## 版本记录

- 2026-09-27：初版
