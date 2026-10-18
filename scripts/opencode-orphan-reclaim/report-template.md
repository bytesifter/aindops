# OpenCode 孤儿工作树清理报告 <ts>

- 时间：<YYYY-mm-dd HH:MM:SS>
- 应用：<projectID>
- 动作：停 OpenCode 服务 → 只删空目录 → 起服务（**记录由 OpenCode 自动回收**）
- 说明：本工具**不改 DB、不备份**；OpenCode 在服务启动/对账时回收「目录已不存在」的记录。

## 总览

- 计划可处置（purge）：<N>
- 实删目录：<a>；跳过（非空）：<b>；失败（被占用）：<c>
- 保留（keep，被活跃/当前会话落点引用）：<k> [<names>]
- 未完成 / 异常：<无 / 摘要>

## 结果

| 对象 | 动作 | 结果 |
|------|------|------|
| <目录名> | rmdir | 已删 |

## 复验（服务重启后）

- `python scripts/opencode-orphan-reclaim/reclaim.py verify --repo .`（会自动等对账稳定）
  → 孤儿数由 <N> 降至 <M>；`GET /api/worktree` 不再含已删目录。
- 保留项：<keep 列表及原因>

## 回滚

- 目录为**空**（0 文件），无数据可回滚；若需保留某目录，停止后重新 `git worktree add` 即可。
- 本工具不写 DB，故无需 DB 备份。
