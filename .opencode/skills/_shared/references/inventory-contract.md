# 盘点模块契约（worktree_inventory.py）

本文件是 `worktree_inventory.py` 的数据源与输出契约，供 AI 引用核对，不内嵌默认常量。

> 引用基准：AndOps 仓库根（`norms/...` 按仓库根解析）。

## 执行入口约束

- `--master-dir` 为治理执行入口 worktree 目录（当前会话 worktree，须 checkout 在 master）
- **全部 git 命令显式 `git -C <目录>` 锁定**，禁止依赖进程当前工作目录（spec「master worktree 执行入口」）

## 项目治理锚点

- 以项目（`--project` projectID）为锚点，一次盘点四类对象并关联（spec「项目治理锚点与范围」「项目全量盘点与对象关联」）
- [必须] projectID 为**完整 id**（40 位十六进制），以 `master_dir` 的 `canonical` 经 `GET /api/project` 解析；[禁止] 使用路径目录名前缀（如 `338194`）。解析失败 → 跳过 OpenCode 侧对象并记 `project_id_source` 原因（见「CLI 回退」）。

## 数据源端点与命令

| 数据 | 来源 | 调用 | 备注 |
|------|------|------|------|
| projectID 解析 | opencode API | `GET /api/project` | 取 `canonical == master_dir` 的完整 `id`（[禁止] 路径前缀）；失败回退完整 id 入参，再失败跳过 OpenCode 侧对象 |
| change 清单 | openspec CLI | `openspec list --json` | `[{name, status}]`，in-progress/complete 等 |
| 会话清单 | opencode API | `GET /api/session?project=<id>&limit=1000` | 含 `location.directory`、`time.updated`（毫秒）、`category`（master/attached/orphan） |
| worktree 清单（已保存） | opencode API | `GET /api/worktree?projectID=<id>` | 响应 `{value:[{directory,strategy}]}` 或数组 |
| 仓库 worktree | git | `git -C <master-dir> worktree list --porcelain` | 含 branch/detached/bare |
| loaded location 清单 | opencode API | `GET /api/debug/location` | OpenCode 已加载目录（每条已保存记录一个，持目录句柄）；**审计辅助**，不写 |

**OpenCode 工作树写操作契约**（本模块只读，此处供 skill 执行删除时引用；删/建见治理标准）：

| 动作 | 方法 | 端点 | 体 | 备注 |
|------|------|------|----|------|
| 删除工作树 | DELETE | `/api/worktree` | `{projectID, directory, force}`（三者必填） | [必须] 在 worktree **仍可用**时删除；已 orphan（git 无）时返回 `400 WorktreeError`，`force` 无效 |
| 刷新工作树 | POST | `/api/worktree/refresh` | `{projectID}` | 对 orphan 记录为**空操作**（不回收） |

| 脏检测 | git | `git -C <dir> status --porcelain` | 非空 = dirty（有未提交/未跟踪改动） |
| 合并冲突检测 | git | `git -C <dir> rev-parse -q --verify MERGE_HEAD` | exit 0 = 冲突中 |
| feature 分支 | git | `git -C <master-dir> for-each-ref ... refs/heads/feature/*` | committerdate: unix + iso8601 |
| 已合并判定 | git | `git -C <master-dir> merge-base --is-ancestor <branch> master` | exit 0 = 已合并 |
| 分支 diff 命中的 change | git | `git -C <master-dir> diff --name-only master...<branch> -- openspec/changes` | 关联补充：命名匹配之外的「搭车」/ 多 change；取直接子目录、排除 `archive/` |
| ahead/behind 计数 | git | `git -C <master-dir> rev-list --left-right --count master...<ref>` | 输出 `behind\tahead`（左 = base 独有 / 右 = ref 独有）；ref 取分支名，detached 取 head sha；失败 -> None |
| 领先提交主题 | git | `git -C <master-dir> log --format=%H%x1f%s master..<ref>` | 新到旧 `[{sha, subject}]`；空区间 `[]` 与失败 `None` 区分；单元分隔符切分，主题含 `|`/空格不受影响 |
| origin 同名 ref | git | `git -C <master-dir> rev-parse -q --verify refs/remotes/origin/<branch>` | 存在 -> `origin/<branch>`；否则 None（未推送 / 无远端） |
| 逐 worktree change 完成度 | openspec CLI | `openspec list --json`（cwd=worktree，经 `worktree_branch_changes.change_statuses_with_source`） | name -> {status, total, done}；**含基线继承的 change**（滞后副本信号源：worktree 0/23 vs master 归档 23/23）；来源标记 cli / cli-failed |

## CLI 回退

- change CLI 失败 → 空清单 + `changes_source: "cli-failed:..."`（治理将对象视为孤儿处理）
- 会话 API 失败 → `opencode session list`（本地按 projectID 过滤），标记 `session_source: "cli"`
- projectID 解析失败（`not-found` / `api-failed:<...>`）→ OpenCode 侧对象**跳过**：`sessions` 空且 `session_source: "skipped:projectID-unresolved"`、`worktrees_api` / `orphan_records` 空，原因记 `project_id_source`
- [禁止] 假设「git worktree list 已覆盖仓库侧」：OpenCode 已保存 worktree 可含**无 git worktree 支撑**的孤儿记录（见 `orphan_records`），git worktree 覆盖不到该侧

## 路径归一化规则

- 所有目录输出统一为正斜杠 `/`；比较/输出前均归一
- `session_by_dir` / 关联映射用归一化后的目录做精确匹配

## 输出 JSON 结构

```
{
  projectID, project_id_source, master_dir, changes_source, session_source,
  changes: [{name, status}],
  sessions: [{id, title, projectID, time_updated, time_created, directory, category}],
  worktrees_api: [{directory, strategy}],
  orphan_records: [{directory, strategy}],
  git_worktrees: [{directory, head, branch?, detached?, bare?,
                   dirty, in_merge, is_master, merged_to_master,
                   ahead_master?, behind_master?, commit_subjects?, origin_ref?,
                   ahead_origin?, behind_origin?, changes_tasks, changes_tasks_source}],
  feature_branches: [{name, committerdate_unix, committerdate_iso, merged_to_master,
                   ahead_master?, behind_master?, commit_subjects?, origin_ref?,
                   ahead_origin?, behind_origin?}],
  correlations: {
    change_to_branch: [{change, status, branch|null}],
    branch_to_worktree: [{branch, directory}],
    worktree_to_session: [{directory, session_id}],
    orphans: { branches: [...], worktrees: [...], sessions: [...] }
  }
}
```

- `git_worktrees[].dirty`：是否有未提交/未跟踪改动；`in_merge`：合并冲突中；`is_master`：执行入口
- **价值盘点扩展字段（可选键，2026-11-06 起，向后兼容；`None` = 不可得，消费方按存疑处理，禁止臆断）**：
  - `ahead_master` / `behind_master`：ref 相对 master 的领先 / 落后提交数；detached 以 head sha 充当 ref；master 自身恒 0/0
  - `commit_subjects`：`master..<ref>` 领先提交主题（新到旧 `[{sha, subject}]`）；空区间 `[]` 与失败 `null` 区分
  - `origin_ref` / `ahead_origin` / `behind_origin`：本地 ref 相对 `origin/<branch>` 的推送差距（`ahead_origin` = 未推送量）；`origin_ref` 为 null 即无远端同名 ref
  - `changes_tasks` / `changes_tasks_source`（仅 `git_worktrees[]`）：worktree 内 `openspec list --json` 的任务完成度 `[{name, status, total, done, incomplete}]`（按名排序）；**含基线继承的 change**——滞后副本信号源；source ∈ `cli` / `cli-failed` / `skipped:dir-missing`，失败时清单为空（禁止当作「无 change」臆断）
- `sessions[].category`：会话归属类别——`master`（directory 等于 master worktree 目录）/ `attached`（属于其他 git worktree）/ `orphan`（directory 为空，或不属于任何 git worktree；即游离会话，供纯会话治理）
- `correlations`：change↔分支按 **命名（`feature/<change>`）优先、回退分支 diff 命中 `openspec/changes/<name>/`（排除 `archive/`）**、分支↔worktree 按 checkout、worktree↔会话按 location；孤儿区标记未关联对象——`orphans.sessions` 含 directory 为空或无 worktree 归属的会话（含空目录会话）
- `orphan_records`：OpenCode 已保存 worktree 中**不在 `git_worktrees`** 的目录（记录在、git 无）；供治理对账处置（判据见 `../../worktree_classify.py`）
- `project_id_source`：projectID 解析来源——`resolved`（按 canonical）/ `arg`（完整 id 入参）/ `not-found` / `api-failed:<...>`（后两者下 OpenCode 侧对象跳过）

## 版本记录

- 2026-09-27：初版（三 skill 共用盘点）
- 2026-09-28：治理化改造（dirty/in_merge/is_master、`-C` 锁定）
- 2026-09-28：项目锚点改造（openspec changes 数据源、四对象关联、orphan 标记、merged_to_master 前置）
- 2026-09-29：纯会话治理（会话增加 `category` 标记；orphan 定义扩展至空 directory）
- 2026-10-05：关联补充（`change_to_branch` 由命名匹配扩为「命名匹配 ∪ 分支 diff 命中 `openspec/changes/<name>/`」，支持一分支多 change）
- 2026-10-17：OpenCode 记录对账（增 `project_id_source` / `orphan_records`；补 projectID 解析 + OpenCode worktree 写操作 / loaded location 契约；删「git worktree list 已覆盖仓库侧」错假设）
- 2026-11-06：价值盘点扩展（可选键：领先提交主题 / ahead-behind 计数（vs master 与 vs origin）/ 逐 worktree change 任务完成度；detached 以 head sha 充当 ref；逐 worktree openspec 调用复用 `../worktree_branch_changes.py` 的 Windows shim 兼容入口）

**相关文件**：`./classify-contract.md`（处置判定）、`./gate-contract.md`（门禁规则）、../worktree_inventory.py（实现）、../worktree_branch_changes.py（逐 worktree openspec 调用复用）
