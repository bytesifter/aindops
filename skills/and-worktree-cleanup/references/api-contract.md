# opencode API 契约（and-worktree-cleanup / and-worktree-solidify 数据源）

本文件记录本 skill 依赖的 opencode server API 端点契约（2026-09 实测），作为 `SKILL.md` 的实现参考。端点变化时更新本文件并在 skill 内回退。

## 端点契约

| 操作 | 端点 | 用途 | 备注 |
|------|------|------|------|
| 会话清单 | `GET /api/session?project=<id>&limit=&cursor=` | 按当前应用取会话（含 `location.directory`、`time.updated`） | `project` 过滤当前应用 |
| 删会话 | `DELETE /api/session/{sessionID}` | 删会话及子会话 | 204；不可逆 |
| worktree 清单 | `GET /api/worktree?projectID=<id>` | 项目已保存 worktree 清单（含 `strategy`） | 需 projectID |
| 删 worktree | `DELETE /api/worktree` body `{projectID, directory, force}` | 按记录的 strategy 删除 | 错误含 `forceRequired`；`force` 本 skill 不使用 |
| 刷新 worktree | `POST /api/worktree/refresh` | 重建 inventory | 本 skill 不常用 |

## 调用方式

- 用 `opencode api <METHOD> <path>` 调用（`--param key=value` 传参失败时，直接拼 URL query，如 `GET "/api/worktree?projectID=<id>"`）
- 会话清单经 `session.list` 返回的 `location.directory` 与会话 `projectID` 是映射与过滤的权威字段
- 共享盘点模块（`../_shared/worktree_inventory.py`）已封装会话/worktree 清单获取，skill 优先调用共享模块而非手写 API 调用

## CLI 回退（API 失败时）

API 不可用或报错时回退到等价 CLI，并报告已回退：

| API | CLI 回退 |
|-----|----------|
| `GET /api/session` | `opencode session list --max-count <N> --format json`（需本地按 projectID 过滤） |
| `DELETE /api/session/{id}` | `opencode session delete <id>` |

git 命令（`worktree list/remove`、`branch -d`、`merge-base --is-ancestor`、`for-each-ref`、`reflog`、`symbolic-ref`）无 CLI 回退需求，为 git 原生能力。

## 版本记录

- 2026-09-27：由旧 `and-stale-cleanup/references/api-contract.md` 迁移；补充共享盘点模块封装说明。
