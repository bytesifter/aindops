# 门禁模块契约（worktree_gate.py）

本文件是 `worktree_gate.py` 的门禁规则契约，供 AI 引用核对。

## 门禁规则

| 门禁 | 规则 | 依据 |
|------|------|------|
| G1 当前应用限定 | 只处理盘点 projectID 内对象（盘点已按 projectID 过滤，此处复核） | spec「当前应用范围限定与自保护」 |
| G2 当前会话自保护 | 调用会话（`--session`）及其 worktree 目录从候选**硬性排除** | spec「自保护」：当前会话即使满足全部条件也 SHALL NOT 删除 |

## 排除逻辑

- 定位调用会话：`inventory.sessions[].id == --session`
- 取其 `directory` 加入排除集
- `--exclude` 可追加额外排除目录（可多次，如调用会话 worktree）
- 排除集作用于 `sessions` / `worktrees_api` / `git_worktrees` / `maps` 四类候选

## 输出 JSON 结构

```
{
  projectID, session_source,
  sessions, worktrees_api, git_worktrees, feature_branches, maps,  <- 过滤后的盘点结构(兼容 classify)
  gate: {
    current_project, current_session, current_session_directory,
    excluded_dirs: [...],
    candidates: { sessions, worktrees_api, git_worktrees, maps }
  }
}
```

- 顶层保留过滤后的盘点结构（可作 classify 输入），`gate` 附门禁元数据
- 执行顺序建议：inventory → gate → classify（先排除自保护对象，再分类展示）

## 版本记录

- 2026-09-27：初版
