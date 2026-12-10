<!-- andops:snapshot from norms/core/inventory-contract.md @ 5756ddb2e5d0 -->
﻿# 盘点模块契约（worktree_inventory.py）
> 类型：**契约**

本文件是 `worktree_inventory.py` 的数据源与输出契约，供 AI 引用核对，不内嵌默认常量。

> 引用基准：AINDops 仓库根（`norms/...` 按仓库根解析）。

## 执行入口约束

- `--master-dir` 为治理执行入口 worktree 目录（当前会话 worktree，须 checkout 在 master）
- **全部 git 命令显式 `git -C <目录>` 锁定**，禁止依赖进程当前工作目录（spec「master worktree 执行入口」）

## 项目治理锚点

- 以项目（`--project` projectID）为锚点，一次盘点四类对象并关联（spec「项目治理锚点与范围」「项目全量盘点与对象关联」）
- [必须] projectID 为**完整 id**（40 位十六进制），以 `master_dir` 的 canonical 经 `opencode db` 查询 `project` 表、匹配 `project.worktree` 解析；[禁止] 使用路径目录名前缀（如 `338194`）；[禁止] 以 `project_directory` 表为解析源（同目录多写法 + `type` root/main/null 三态，脏）。db 失败 → 回退 `GET /api/project`；再失败 → 完整 id 入参；仍失败 → 跳过 OpenCode 侧对象并记 `project_id_source` 原因（见「回退链」）。

## opencode db 只读查询面（一审入口）

[必须] 以 `opencode db "<SELECT>" --format json` 作为会话 / worktree / project 元数据的**一审**取数面（`opencode` 为发行版自带子命令，已在 `metadata.requires.bins`）。三条查询覆盖全部缺口：

| # | 查询 | 用途 | 失败语义 |
|---|------|------|----------|
| Q1 | `select id, worktree from project` | 解析完整 projectID | 取全表后在 Python 侧按归一化 `worktree` 精确匹配；未命中 → `not-found`；非零退出 → `db-failed:<...>` |
| Q2 | `select id, directory, title, time_created, time_idle, time_updated, project_id, parent_id from session_v2 where project_id = '<完整 id>'` | 会话标题 + 真实空闲时间 | 空集 `[]` + exit 0 = 该项目确无会话（合法）；非零退出 → `db-failed:<...>` |
| Q3 | `select project_id, directory, strategy, time_created from worktree where project_id = '<完整 id>'` | 已保存 worktree 注册表全量 | 同上 |

**为什么不用 `session` 表**：legacy `session` 表自 2026-09-25 起冻结（worktree 会话 0 条、不报错），活数据只在 `session_v2`；HTTP `/api/session` 读的是前者，返回合法空集——静默错答案比显式失败更危险。

**四条护栏**（脚本实现必须同处落笔）：

1. **SELECT 闸**：执行前 `sql.strip().lower().startswith("select")`，否则拒绝执行；[禁止] 非 SELECT 语句通过本模块执行（`opencode db` 自身可跑写语句，闸在本模块）。
2. **argv 数组**：`run([opencode_bin, "db", sql, "--format", "json"])`，[禁止] 拼 shell 字符串或 `shell=True`；`<完整 id>` 先经 40 位十六进制校验再拼入 SQL，不满足则不发起查询并记 `skipped:invalid-projectID`。
3. **schema 指纹**：记 `opencode --version`、命中表名（`session_v2` / `worktree` / `project`）与单条查询耗时，原值进报告「口径与记因」——表名漂移可追到断点。
4. **禁碰 db 文件**：[禁止] 以 sqlite3、文件读取或 `opencode db path` 返回值等任何方式直接读写 `opencode.db`；本模块只走 SELECT 查询面。

## 数据源端点与命令

| 数据 | 来源 | 调用 | 备注 |
|------|------|------|------|
| projectID 解析（一审） | opencode db | Q1（见上节） | Python 侧归一化 + 小写匹配 `project.worktree == master_dir`；未命中 `not-found` |
| projectID 解析（回退） | opencode API | `GET /api/project` | 取 `canonical == master_dir` 的完整 `id`（[禁止] 路径前缀）；db 失败才走此级，再失败回退完整 id 入参 |
| change 清单 | openspec CLI | `openspec list --json` | `[{name, status}]`，in-progress/complete 等 |
| 会话清单（一审） | opencode db | Q2（见上节） | 活表 `session_v2`；空集 = 无会话；[禁止] 读冻结的 `session` 表 |
| 会话清单（回退） | opencode API | `GET /api/session?project=<id>&limit=1000` | db 失败才走此级；含 `location.directory`、`time.updated`（毫秒）、`time_idle`（若返回） |
| worktree 清单（一审） | opencode db | Q3（见上节） | 注册表全量（含 strategy） |
| worktree 清单（回退） | opencode API | `GET /api/worktree?projectID=<id>` | db 失败才走此级；响应 `{value:[{directory,strategy}]}` 或数组 |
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
| ref 最后提交时间（在途活跃） | git | `git -C <master-dir> log -1 --format=%ct <ref>` | ref 取分支名，detached 取 head sha；空 ref / 失败 / 无提交 -> None（存疑） |
| change 目录最后提交时间（在途活跃） | git | `git -C <master-dir> log -1 --format=%ct -- openspec/changes/<name>` | 前提 = change 目录在 master 工作树实有；空输出 = 未提交登记（`registered-uncommitted`，stale_days = 0 新生）；目录缺失 / 失败 -> None（存疑） |
| 分支树上 tasks.md 存在性（B 形态） | git | `git -C <master-dir> ls-tree --name-only <branch> -- openspec/changes/<name>/tasks.md` | rc 0 + 空输出 = 路径不在树上（`branch-file-missing`）；rc != 0 = 读取失败（存疑）；不依赖本地化错误消息判别 |
| 分支侧 tasks.md 读取（B 形态） | git | `git -C <master-dir> show <branch>:openspec/changes/<name>/tasks.md` | 勾选计数 -> `branch_tasks`（source = branch-tasks-md）；解析口径见下 |

## 回退链（db → API → CLI）

元数据三级代换只在**同一类数据**内部降级，逐级记因，[禁止] 吞成空集、[禁止] 混用「半 db 半 API」的拼接结果：

1. **一审 `opencode db`**：成功 → `session_source: "db"`（worktree 注册表同理无独立 source，供数来源随 `worktree_source` 记因键）；失败记 `db-failed:<...>`。
2. **二审 HTTP API**：db 失败才走；成功 → `session_source: "api"`，并保留 db 失败原因。
3. **三审 CLI**：API 失败才走；成功 → `session_source: "cli"`（本地按 projectID 过滤，JSON 解析先 `lstrip("\ufeff")` 去 BOM），并保留 API 失败原因。
4. **全败** → 空清单 + 明确 source（`db-failed:<...>` / `api+cli-failed:<...>`），[禁止] 静默降级为空集。

- **空集 ≠ 失败**：`[]` + exit 0 是合法的「没有对象」（如项目确无会话）；只有非零退出或 JSON 解析失败才算失败。
- change CLI 失败 → 空清单 + `changes_source: "cli-failed:..."`（治理将对象视为孤儿处理）
- **外部命令解析**：所有外部命令（`openspec` / `opencode` / `git`）的 `argv[0]` 先经 `shutil.which` 解析为真实可执行路径（Windows `.cmd` shim 由 which 按 PATHEXT 处理）；解析失败 → `unresolved:<name>`，[禁止] 降级成「命令可用但输出为空」（判据变更 `fix-governance-dataplane-failopen`，对应 F-69）
- projectID 解析失败（`not-found` / `db-failed:<...>` / `api-failed:<...>`）→ OpenCode 侧对象**跳过**：`sessions` 空且 `session_source: "skipped:projectID-unresolved"`、`worktrees_api` / `orphan_records` 空，原因记 `project_id_source`
- [禁止] 假设「git worktree list 已覆盖仓库侧」：OpenCode 已保存 worktree 可含**无 git worktree 支撑**的孤儿记录（见 `orphan_records`），git worktree 覆盖不到该侧

## 路径归一化规则

- 所有目录输出统一为正斜杠 `/`；比较/输出前均归一
- `session_by_dir` / 关联映射用归一化后的目录做精确匹配

## 输出 JSON 结构

默认输出为**摘要信封** `{schema, engine, as_of, root, detail_path?, counts, top?}`（`inventory-summary/v1`）；`--full` 输出下列全量；`--json` 为全量兼容别名；`--out <file>` 全量落盘且 stdout 回摘要 + `detail_path`；`--out` 与 `--output-dir` 互斥。体积报告 `volume_report.py` 只加信封与 `--out`，无 `--full`（无更深明细）。

```
{
  projectID, project_id_source, master_dir, changes_source, session_source, idle_source, worktree_source,
  source_reasons: {project?, sessions?, worktrees?}, db_probe: {opencode_version, tables, queries},
  data_plane: {changes?, sessions?, attribution?, target_branches?, stashes?, worktrees?},
  changes: [{name, status}],
  changes_registry: [{name, last_activity, stale_days, branch_tasks}],
  sessions: [{id, title, projectID, time_idle, time_updated, time_created, directory, parent_id,
              category, source?, idle_source?, archived?,
              host_worktree?, working_directory?, worktree_branch?, attribution_source?,
              worktree_registered?, session_dir_present?, on_disk?, ghost_kind?}],
  worktrees_api: [{directory, strategy}],
  orphan_records: [{directory, strategy}],
  unregistered_worktrees: [{directory, branch, head}] | null,
  target_branches: [{name, tip_sha, worktree_attached, worktree_path, merged_to_master,
                   behind_master, subject, last_commit_unix, undecidable, machine}] | null,
  target_branches_source,
  target_branch_summary: {attached, orphan_merged, orphan_unmerged, undecidable} | null,
  stashes: [{ref, commit, message, base_branch, files, restorable, unreachable_files}] | null,
  stashes_source,
  archived_sessions: [{id, title, directory, dir_path, size_bytes, mtime_unix,
                   idle_days, archived, source, idle_source}] | null,
  archived_sessions_source,
  ghost_sessions: [{id, title, parent_id, host_worktree, working_directory, worktree_branch,
                   directory, session_dir_present, on_disk, registered_in_git, ghost_kind,
                   archived, time_idle, idle_days, source, idle_source}] | null,
  ghost_sessions_source,
  git_worktrees: [{directory, head, branch?, detached?, bare?,
                   dirty, in_merge, is_master, merged_to_master,
                   ahead_master?, behind_master?, commit_subjects?, origin_ref?,
                   ahead_origin?, behind_origin?, changes_tasks, changes_tasks_source,
                   last_activity?, stale_days?}],
  feature_branches: [{name, committerdate_unix, committerdate_iso, merged_to_master,
                   ahead_master?, behind_master?, commit_subjects?, origin_ref?,
                   ahead_origin?, behind_origin?, last_activity?, stale_days?}],
  correlations: {
    change_to_branch: [{change, status, branch|null}],
    branch_to_worktree: [{branch, directory}],
    worktree_to_session: [{directory, session_id, title, time_idle, session_count}],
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
- **在途活跃感知字段（可选键，2026-11-07 起，向后兼容；`last_activity` / `stale_days` 同为 null = 不可得，消费方按存疑处理）**：
  - `last_activity` = `{unix, iso, source}`（unix 秒）；`stale_days` = 距盘点整天数（向下取整，未来时间戳按 0）
  - 挂点一 **现场型 per-site**（`git_worktrees[]`）：= max(目录内会话 `time_idle` 最大值（不可得回退 `time_updated`）, committerdate)，source ∈ `session` / `branch` / `session+branch`（两源并列）；会话侧参与时附 `session_clock` ∈ `idle` / `updated`（记因——`time_updated` 会被浏览抬升）；detached 以 head sha 充当 ref
  - 挂点二 **分支型 per-branch**（`feature_branches[]`）：= committerdate（source = `branch`）
  - 挂点三 **master 登记型 per-change**（顶层 `changes_registry[]`，一行一 change）：= `openspec/changes/<name>/` 在 master 的最后提交时间（source = `master-registry`）；**登记未提交**（source = `registered-uncommitted`，unix/iso 为 null）视为新生，`stale_days = 0`；目录缺失 / git 失败 -> null（存疑）
  - 会话 `time_updated` 为毫秒（>= 1e11 自动折算秒）；分支 `committerdate_unix` 为秒字符串
- `changes_registry[].branch_tasks`（可选键，B 形态分支侧进度）：change 有关联分支时经 `ls-tree` + `git show` 读分支上 `tasks.md` 的勾选计数 `{total, done, incomplete, source}`；source ∈ `branch-tasks-md`（有副本，计数有效）/ `branch-file-missing`（分支实有、路径不在树上，计数 null）/ `branch-tasks-failed`（git 失败，计数 null，按存疑，[禁止] 臆断为「无任务」）；无关联分支 -> null。勾选口径与 openspec 一致：`[x]` / `[X]`（列表符 `-`/`*`/`+`、括号内间距任意）算 done，total 为全部复选框行；total 0 = 任务数不可信
- `sessions[].category`：会话归属类别四值——`master`（directory 落在 master worktree，含普通子目录）/ `attached`（匹配已注册 git worktree，含其子目录）/ `ghost`（宿主声明属本项目 worktree 命名空间，但磁盘缺失或不在 git 注册）/ `orphan`（无工作树关联的游离会话）。`sessions[]` 新增可选键 `host_worktree` / `working_directory` / `worktree_branch` / `attribution_source`（`host-worktree` / `dir-map` / `cwd`）/ `worktree_registered` / `session_dir_present` / `on_disk` / `ghost_kind`（`worktree-missing` / `worktree-unregistered` / `both`）。`directory` 取值 = 宿主工作树 → 会话目录映射 → cwd；`working_directory` 保留真实 cwd。
- `correlations`：change↔分支按 **命名（`feature/<change>`）优先、回退分支 diff 命中 `openspec/changes/<name>/`（排除 `archive/`）**、分支↔worktree 按 checkout、worktree↔会话按 location；孤儿区标记未关联对象——`orphans.sessions` 含 directory 为空或无 worktree 归属的会话（含空目录会话）
- `orphan_records`：OpenCode 已保存 worktree 中**不在 `git_worktrees`** 的目录（记录在、git 无）；供治理对账处置（判据见 `./skills/_shared/worktree_classify.py`）
- `target_branches` / `target_branches_source`（2026-11-16 起，change `closeout-residue-surface`）：**目标机 bare 仓分支面**（经只读 ssh 逐段 `for-each-ref refs/heads` / `worktree list --porcelain` / `ls`，每段尾带 `<MARK>-rc=$?`；祖先判定在**本机**对象库做，[禁止] 逐条 ssh）。三类 = 二元组投影 `worktree_attached` × `merged_to_master`（`attached` / `!attached && merged` / `!attached && !merged`），`target_branch_summary` 为计数投影。repo 定位 = 「候选根（`~/.aindops` / `~/.andops`）× 候选仓名（声明命名空间 / `andops`）」实存探测，`probe.repo_candidates` 留痕；全不中记 `unobserved:repo-not-found`。`target_branches_source` ∈ `observed` / `partial:<faces>` / `unobserved:<reason>`（`declaration-root-*` / `active-missing` / `active-malformed` / `machine-env-*` / `project-namespace-missing` / `repo-not-found` / `ssh-failed:<尾部>`）；`partial` 列出失败面（`refs` / `worktrees` / `ls`），`faces` 逐面记 `{rc, reason}`。**refs 面失败或未观测时 `target_branches: null`**，[禁止] 用 `[]` 冒充空集（判据同 `F-28`）；worktrees 面失败只把 `worktrees` 置 null、`branches` 的 `worktree_attached` 记 null。`veredict`：本机缺对象 -> `merged_to_master: null` + `undecidable: object-not-local`（[禁止] 默认 false）。
- `target_worktrees` / `target_worktrees_source` / `target_worktree_summary`（**F-85 起**）：**目标机工作树面** = `git worktree list --porcelain` 全量记录（**含 detached** 与 `locked` / `prunable`）+ `~/.aindops/worktrees/<repo_name>/` 下**非注册目录**（`registered: false`，前缀由命中 (根, 仓名) 派生）。行含 `path` / `branch`（detached 为 null）/ `head_sha` / `detached` / `locked` / `prunable` / `registered` / `machine` / `dirty_files` / `undecidable`。`source ∈ observed / partial:<faces> / unobserved:<reason>`；**未观测或 worktrees 面失败时 `target_worktrees: null`**，[禁止] 用 `[]` 冒充空集。`summary = {attached, detached, unregistered, undecidable}`；`ls` 子面不可得时 `unregistered: null`（子面未观测，[禁止] 以 0 冒充），并出一行 `undecidable: ls-unavailable` 记因。
- `stashes` / `stashes_source`（2026-11-16 起；**F-158 起双源**）：**仓库级 stash 清单**——本地 master 树 ∪ 目标机 bare 仓（`~/.aindops/repos/<project>.git`），行内 `machine` / `source`（`local` / `target`）标明来源，按 `machine` → `ref` 稳定排序。`restorable` = `skills/_shared/references/safety-redlines.md` §三「内容可由 git 还原」的机械投影（每个改动文件 stash 侧 blob 是否在**排除 `refs/stash`** 的可达集内——`--all` 含 `refs/stash` 自身，不排除则活 stash 恒判可还原、结论假绿），不可达文件入 `unreachable_files`；远端不可判（可达集空 / blob 解析失败）记 `restorable: null` + `undecidable:<reason>`，[禁止] 默认判可还原。`stashes_source` 为对象 `{local, target}`：`local ∈ git` / `unobserved:<reason>`；`target ∈ observed` / `unobserved:<reason>`；两侧均未观测置 `null`。
- `archived_sessions` / `archived_sessions_source`（2026-11-16 起，DSH）：**已归档会话候选面** = `archivedSessionIds ∩ 目录存在`，与 `sessions` 的 id 集合**无交集**（`sessions` 语义不变）。行含 `size_bytes`（目录递归字节）/ `mtime_unix` / `idle_days`（按会话文件 mtime 现算）。非 DSH 宿主或无 `workspace.json` -> `unobserved:not-dsh-host` / `unobserved:project-<reason>`，[禁止] 记空集。**候选 ≠ 授权**：删除按 `./skills/aind-feature-discard/references/discard-standards.md` §三 授权形态（已归档 + 代码工作已入 git → 批清单 + 一次授权；含未入 git 内容降逐对象）与删前复验。
- `ghost_sessions` / `ghost_sessions_source`（2026-12-06 起，change `fix-worktree-session-attribution`）：**幽灵会话面** = 宿主投影仍有记录、但工作树不在磁盘或不在 git 注册的 top-level 会话；行含 `host_worktree` / `working_directory` / `worktree_branch` / `directory` / `session_dir_present` / `on_disk` / `registered_in_git` / `ghost_kind` / `archived` / `time_idle` / `idle_days` / `source` / `idle_source`。`ghost_sessions_source ∈ observed` / `partial:<reason>`（如 `projection-cache-missing` / `projection-unreadable:<n>` / `attribution-gap:<n>`）/ `unobserved:<reason>`（`not-dsh-host` / `project-<reason>`）；未观测时 `ghost_sessions: null`，空集才输出 `[]`，[禁止] 以空集冒充未观测。**候选 ≠ 授权**：归档仅当 `session_dir_present=true`，否则 `blocked-host` 交 `aind-feature-discard`，本引擎不实删。
- `unregistered_worktrees`（2026-11-07 起）：`git_worktrees` 中**不在已保存 worktree 注册表**的目录（git 在、记录无），`[{directory, branch, head}]`；**仅 `worktree_source = "db"` 时可信**，API / CLI 回退时注册表不可得会给空表、差集变全量误报，故置 `null`（存疑）。E3 的机械判据 = `orphan_records` ∪ `unregistered_worktrees` 双向差集
- `source_reasons`（2026-11-07 起）：回退链逐级记因 `{project?, sessions?, worktrees?}`，值为被淘汰级别的失败原值（如 `db-failed:<...>`）；成功走一审时为空对象 `{}`。**DSH 例外**：`sessions` 兼记源名与记因值（`source=dsh-projcache` / `source=dsh-dir-scan`，混合来源为 `source=dsh-dir-scan+dsh-projcache`，另叠加 `cache-miss` / `format-unknown` / `zstd-unavailable` 等）。**F-157 起**：另记 `orphan-dirs=<n>`（mangled 前缀归属本项目、但无现存工作树对应的会话目录数——典型为已回收工作树的孤儿会话）与 `skipped=<reason>:<n>,…`（逐类跳过计数：`dir-missing` / `cwd-mismatch` / `no-session-file`；无法归类记 `degraded:unclassified:<n>`）。任一目录被跳过 [必须] 落一类计数，[禁止] 静默跳过（漏扫必须可从记因面反推）。报告「口径与记因」原值引用
- `data_plane`（2026-11-16 起，change `fix-governance-dataplane-failopen`）：**数据面三态**——逐源 `{status, reason}`，`status` ∈ `ok` / `degraded:<source 原值>` / `unobserved:<reason>`；至少含 `changes` / `sessions` / `attribution`（另含 `target_branches` / `stashes` / `worktrees`）。`attribution` 取 `ok` / `partial:<n>` / `degraded:<reason>`，**partial 视同降级**；输入缺本字段（旧输入）一律按 `degraded:legacy-input`，[禁止] 当「可信空集」。处置侧依赖矩阵（哪个源退化禁哪类处置）见 `./classify-contract.md`
- `db_probe`（2026-11-07 起）：schema 指纹 `{opencode_version, tables, queries}`——`opencode --version` 原值、本轮命中表名（`project` / `session_v2` / `worktree`）、单条查询 `{table, ms, ok}`；不参与判定，只供表名 / 字段漂移时追断点。未发起 db 查询时 `tables` / `queries` 为空、`opencode_version` 为 `null`
- `project_id_source`：projectID 解析来源——`resolved`（按 `project.worktree`）/ `arg`（完整 id 入参）/ `dsh`（DSH 装配面按会话根解析）/ `not-found` / `db-failed:<...>` / `api-failed:<...>`（后四者下 OpenCode 侧对象跳过）
- `session_source`：会话清单供数来源——`db`（一审，活表 `session_v2`）/ `api` / `cli` / `dsh`（DSH 源链）/ `db-failed:<...>` / `api+cli-failed:<...>` / `dsh-failed:<...>` / `skipped:projectID-unresolved`
- `worktree_source`：已保存 worktree 注册表供数来源——`db`（一审，`worktree` 表）/ `api` / `git`（DSH：git 原生，无宿主注册表）/ `db-failed:<...>` / `api-failed:<...>` / `skipped:projectID-unresolved`
- `sessions[].time_idle`（2026-11-07 起，可选键）：会话真正空闲时间（毫秒原值）；`time_updated` 会被 TUI / 桌面端浏览抬升，**审计侧活跃取 `time_idle`**（不可得才回退 `time_updated` 并记因）。`aind-env-tidy` 的闲置判定仍取 `time_updated`（`./classify-contract.md` 不变），本字段只增不改其语义。
- `sessions[].parent_id`（可选键）：父会话 id；同目录多会话选主时只取**顶层会话**（`parent_id is null`）中 `time_idle` 最新者，子会话标题不升为现场主键。
- `idle_source`（2026-11-14 起，顶层键）：会话闲置取源——`file-mtime`（DSH：会话文件 mtime）/ `table`（OpenCode：宿主表时间字段）/ `unknown`（会话源降级或不可得）。两宿主同一天数轴，可比性以本键为可核事实。
- `sessions[].source`（2026-11-14 起，可选键，DSH）：该会话元数据实际取源——`projcache`（投影命中）/ `dir-scan`（投影缺失，目录 + 首帧兜底）。
- `sessions[].archived`（2026-11-14 起，可选键，DSH）：归档态——`true` / `false` / `null`（`null` = 不可判定，如 workspace 缺失或 subagent 父不可解析；[禁止] 默认按活跃）。已归档会话不进入活跃清单，subagent 随父。
- `correlations.worktree_to_session[]`（2026-11-07 起扩展）：`[{directory, session_id, title, time_idle, session_count}]`；`session_id` / `title` / `time_idle` 为所选主会话，`session_count` 为该目录会话总数（含子会话）。[禁止] 把多会话并成一条时丢失计数。

## 范围过滤与分片输出（2026-11-21 起）

本节是 `worktree_inventory.py` **范围过滤参数**与**分片输出形态**的唯一权威；对象类型闭集与其锚点映射表同处本节点，实现 [禁止] 私改名单。

### 参数形态

| 参数 | 形态 | 语义 |
|------|------|------|
| `--only <type,...>` | 逗号分隔对象类型清单，成员限下方闭集 | 只产出点名类型面 |
| `--item <type>:<id>` | 可重复（`action="append"`；对照 `./skills/_shared/scripts/ledger/ledger.py:315` 先例），**最左 `:`** 切分 type 与 id（id 内含 `:` 归 id 侧） | 点名单对象，未命中即 rc=2 非零退出并记因指名（[禁止] 静默空索引） |
| `--since <天数>` | 正整数 | 只保留近 N 天有活跃的对象 |

- 互斥：同一 type 下 `--only` 与 `--item` 并用即参数错误（rc=2，argparse 约定）；`--item` 与 `--since` 可并用（点名后仍按活跃门再收）。
- 过滤挂点 = **收集后、输出前投影**；数据源取数面与回退链 / 记因面（`*_source` / `source_reasons` / `db_probe` / `data_plane`）[禁止] 因过滤改动。查询层下推被否决：会打穿回退链与逐级记因（「未观测 [禁止] 记空集」纪律）。
- 过滤不静默：过滤排除的对象面**省略输出**（[禁止] 以 `[]` 冒充全量事实，判据同 `F-28`）；排除量只经下节 `filter` 面计数体现。

### 对象类型闭集（15）与锚点映射

| type | 对象锚点（`--item` 匹配字段） | `--since` 活跃锚 |
|------|------------------------------|------------------|
| `changes` | `name` | `changes_registry[].last_activity.unix`（同 name 关联） |
| `changes_registry` | `name` | `last_activity.unix` |
| `sessions` | `id` | `time_idle`（毫秒自动折算秒） |
| `ghost_sessions` | `id` | `time_idle`（毫秒自动折算秒） |
| `archived_sessions` | `id` | `mtime_unix` |
| `git_worktrees` | `directory` | `last_activity.unix` |
| `feature_branches` | `name` | `committerdate_unix` |
| `target_branches` | `name` | `last_activity.unix` |
| `target_worktrees` | `path` | 不适用（无活跃字段） |
| `worktrees_api` | `directory` | 不适用（无活跃字段） |
| `orphan_records` | `directory` | 不适用 |
| `unregistered_worktrees` | `directory` | 不适用 |
| `stashes` | `ref` | 不适用 |
| `target_branch_summary` | 不适用（投影面，随 `target_branches` 走） | 不适用 |
| `db_probe` | 不适用（诊断面，过滤不触及） | 不适用 |

- 投影规则：对象型清单键按锚点过滤；投影面（`target_branch_summary`）随其源类型走；诊断面（`db_probe`）过滤不触及；关联面 `correlations` 随其端点类型收缩，孤儿区重算。
- 活跃锚为 `null` 或缺失的对象（不可得存疑）[禁止] 被 `--since` 排除——保守保留并计入 `kept_unverifiable`。
- 闭集成员增删 [必须] 同轮改本表并补映射行；实现侧遇未知 type 一律参数错误。

### `filter` 记因面（可选顶层键）

```text
filter: {
  only: [<type>...] | 缺省,
  item: ["<type>:<id>"...] | 缺省,
  since: <N> | 缺省,
  faces: { <type>: {kept: <n>, excluded: <n>, kept_unverifiable: <n>} }
}
```

- 无任何过滤参数时** `filter` 键不出现**——既有消费者按「无 `filter` = 全量」判读（向后兼容）。
- 含 `filter` 键 = 收窄口径：消费方 [必须] 转记 `inventory_scope`，[禁止] 把收窄结论冒充全量口径。

### 分片输出形态（显式 `--output-dir <dir>` 触发）

| 落点 | 内容 |
|------|------|
| `<dir>/inventory.json` | 过滤后索引（含 `filter` 面） |
| `<dir>/objects/<type>/<anchor>.json` | 逐对象明细（anchor 经路径净化，[禁止] 含路径分隔符 / 非法字符段落盘） |
| stdout | 索引摘要：`--json` 出 `{output_dir, object_count, faces, filter}`；缺省出人类可读摘要行 |

- 按对象读通道 = `./skills/_shared/read_inventory_slice.py`（纯文件读取面）：`--index-dir <dir> --type <type> --anchor <id>` 读单对象文件入 stdout 后立即退出；[禁止] 发起任何数据源查询。
- 无 `--output-dir` 时维持现行全量 stdout 形态（分片纯增量、opt-in）。
- 索引目录属会话可清理面；[推荐] 处置轮收尾清理本轮索引（是否升 [必须] 义务归 tidy / discard 治理标准裁决）。

### 消费侧分工

- 扫描型（`./skills/aind-worktree-audit/`）：L0 采集 [禁止] 传过滤参数，全量发现能力不变。
- 处置型自跑方（`./skills/aind-env-tidy/` / `./skills/aind-env-inspect/`）：自跑盘点可带过滤收窄，[必须] 在报告记 `inventory_scope`（值 = 索引摘要 `filter` 面），收窄结论 [禁止] 冒充全量口径；现行「复用历史报告优先、缺失自跑」链不破（复用仍全量口径）。
- 处置型消费方（`./skills/aind-feature-discard/`）：候选报告带 `inventory_scope` 时 [必须] 沿用其遗漏口径。
- `./skills/_shared/worktree_classify.py` 全量入参行为不变；对含 `filter` 键的子集输入，被省略对象面按**未观测**容错记因（同 `data_plane` 的 `degraded:legacy-input` 语义），[禁止] 判「可信空集」。

## DSH 源（2026-11-14 起）

DSH 装配面（`<master_dir>/.dsh/aindops.yaml` 存在）走独立源链，不发起 `opencode` 查询；OpenCode 装配面行为不变。

| 数据 | 来源 | 位置 / 调用 | 语义 |
|------|------|-------------|------|
| 项目锚点 | DSH 文件 | `~/.dsh/sessions/<mangled-cwd>/` | `mangled` = cwd 去掉 `:`、路径分隔符换 `-`、前后 `--`；目录名快路径 + 首帧/投影 `identity.cwd` 校验；多目录命中同一 cwd → `ambiguous`，未命中 → `not-found` |
| 会话目录 | DSH 文件 | `~/.dsh/sessions/<mangled-cwd>/session-<id>/` 与 `<mangled-cwd>/<id>/` | **双形态**：top-level `session-` 前缀、subagent 裸 UUID；均含 `session.v4.jsonl.zstd`；首帧另带 `parentSession` / `origin` / `delegationDepth` |
| 会话投影 | DSH 文件 | `~/.dsh/storages/session_projcache/sessions/session-<id>.json` 与 `<id>.json` | 标题 / 统计 / `identity.cwd`；缺失 → 目录兜底并记 `cache-miss` |
| 会话归档态 | DSH 文件 | `~/.dsh/storages/workspace.json` 的 `global.archivedSessionIds` | 仅 top-level 登记；subagent 不在 workspace → 继承父会话归档态，父不可解析记 `unknown`（[禁止] 默认活） |
| 闲置 | DSH 文件 | `session.v4.jsonl.zstd` 的**文件** mtime | 闲置 = 当前时间 − 文件 mtime；[禁止] 目录 mtime；输出 `idle_source=file-mtime` |
| 工作树 | git | `git -C <master-dir> worktree list --porcelain` | 与 OpenCode 路径同源；DSH 下 `worktree_source=git`、`unregistered_worktrees=null` |

- **id 归一**：`session-` 前缀可选；目录、投影、workspace 三者先剥前缀再对齐。
- **记因值**：`cache-miss`（投影缺失，目录兜底）/ `ambiguous`（项目锚点碰撞）/ `format-unknown`（`session.vN` 非 v4）/ `zstd-unavailable`（首帧解压失败）/ `workspace-missing`（归档态不可得）；DSH `source_reasons.sessions` 原值引用，并兼记源名（`dsh-projcache` / `dsh-dir-scan`）。
- **E3 判据**：仅 OpenCode `worktree_source=db` 时按双向差集；`worktree_source=git` 时宿主注册表不可得，E3 记 **N/A（无注册表）**，[禁止] 把空注册表当「全量未登记」。

### 能力登记表（opencode / dsh）

> 对象类型 / 寿命 / 归属的语义权威是 `./lifecycle-object-contract.md` §二（A 表）；本表只登记**宿主能力槽位**（能不能做），不定义对象。

| 宿主 | sessions | session_archive | worktrees | app-state | worktree_write | scheduled_trigger | subagent_orchestration | child_session_archive |
|---|---|---|---|---|---|---|---|---|
| opencode | 读 + 写（`session delete`） | 无（`N/A（opencode 无归档）`） | 读 + 建删（治理） | 读（`opencode.db` 回收） | 读 + 建删（治理） | `未验证` | `未验证` | `未验证` |
| dsh | 读 + 写（`archive_session` / `delete_session`，经宿主插件工具；实删 owner 单值为 `aind-feature-discard`，tidy 只归档与出清单） | `tool`（工具可用）/ `host-ui`（回退） | 读（git 原生） | 无（`N/A（dsh 不支持 应用状态回收）`） | 读 + 建删（`create_worktree` 建 + git 原生移除） | `tool` | `tool` | 无（`N/A（dsh 不支持 子会话归档）`） |

- **格值语义**：`未验证` = 本仓**无实证**、**不等于不可用**——消费方须先实测再填，[禁止] 凭推断填「可用」；`无（N/A（<宿主> 不支持 <能力>））` = 已实证的能力缺失；其余沿用既有记法（`读` / `读 + 写（<通道>）` / `tool` / `host-ui`）。
- **F-138 实证**：`child_session_archive` 的 `N/A（dsh 不支持 子会话归档）` 依据 = 台账 F-138 复核（13 条子会话经宿主 `archive_session` 全数返 `session/not-found`；处置口径已定 = 随父级联 / 父态投影 / 父不可解析记 `blocked-host`，见 change `tidy-child-session-channel`）。
- **守卫缺口**：本表当前**无机械守卫**（`check_host_boundary_rows.py` 只守 `./host-boundary.md` 的行集）——改列 / 删列 [必须] 人工复核（列数与两行格数对齐），缺口登记为后续候选。

- dsh 的会话写动作以**当前会话实际可用工具**为准：当前会话具备 `archive_session` / `delete_session` 且语义为宿主归档集合 → skill 直驱；工具缺失或语义不符 → 回退宿主 UI（`session_archive=host-ui`）：归档交人、删除记 `N/A（dsh 不支持 会话删除）` 并说明「通道不可用」。插件装配归宿主 profile，不落项目声明面。
- 直驱只经宿主工具；[禁止] 直接删 `~/.dsh/sessions` 等宿主文件（绕过宿主状态账）。删除的宿主前置（已归档、默认 dry-run、路径校验）由插件把守，skill 侧仍须授权（已归档且代码工作已入 git → 批量清单 + 一次授权；否则逐对象）。
- `session` 对象的生命周期语义（ephemeral / host / `archive-session` / `delete-session` 动作 / `blocked-host`）见 `./lifecycle-object-contract.md` §二 session 行、§三 `archive-session` / `delete-session` 动作行。

消费方按表判：能力缺失 → `N/A（<宿主> 不支持 <能力>）`（记法权威见 `./base-definition.md`）+ 引导人工；能力存在但读取失败 → 红（fail-closed）。

## DSH 输出要点（与统一 JSON 的差异）

- `sessions[]` 同时含 top-level 与 subagent；`parent_id` 取首帧 `parentSession`（归一）。该字段即 `child-session` 的父锚（对象语义见 `./lifecycle-object-contract.md` §二 `child-session` 行、§四 `parent_object_id`）；`sessions[].archived` 随父继承，供 C 行判定（[禁止] 默认活跃）。
- `time_idle` / `time_updated` 由文件 mtime 换算毫秒；`time_created` 取首帧 `createdAt`。
- `session_source=dsh`；`worktree_source=git`；`project_id_source=dsh`；顶层 `idle_source=file-mtime`；`sessions[].source` ∈ `projcache` / `dir-scan`。
- 已归档 top-level 与随父归档的 subagent 不进入活跃 `sessions[]`；归档态不可判定时保留并记 `archived=null` + `unknown`。

## 版本记录

- 2026-12-06：默认摘要信封（`schema` / `engine` / `as_of` / `root` / `detail_path` / `counts` / `top`）+ `--full` / `--out` / `--top`；`--json` 保留全量兼容（change `summarize-engine-output` / F-185）。

- 2026-12-06：会话归属四值（`master` / `attached` / `ghost` / `orphan`）+ 宿主投影工作树 / `workingDirectory` 读取 + `ghost_sessions` 面与 `ghost_sessions_source` 三态 + 对象闭集补 `target_worktrees` / `ghost_sessions` 至 15 类（change `fix-worktree-session-attribution` / F-95）。
- 2026-12-06：目标机取数面改为 repo 实存探测（候选根 × 候选仓名，`probe.repo_candidates` 留痕）+ 三段哨兵 rc + `source` 三态（`observed` / `partial:<faces>` / `unobserved:<reason>`）；`faces` 逐面记 `{rc, reason}`，失败面 `None` 不用空集冒充（change `fix-target-face-probe-path` / F-187）。

- 2026-11-16：数据面字段——新增 `data_plane` 三态；外部命令经 `resolve_executable`（which / PATHEXT）解析，失败记 `unresolved:<name>`；DSH 会话目录集 = master ∪ `.agents/worktrees/*`（归属取目录，change `fix-governance-dataplane-failopen` / F-69·F-52）

- 2026-11-16：dsh 会话写动作接入宿主插件工具通道（`archive_session` / `delete_session`）——能力以当前会话实际可用工具为准，缺失或语义不符回退 `host-ui`；删除不再是绝对 `N/A`。
- 2026-11-20：删除通道扩为 tidy 可消费（前置增「代码工作已入 git」、授权形态批量化；change `upgrade-session-delete-channel` / F-94）。
- 2026-11-27：能力登记表扩列 4 项——`worktree_write` / `scheduled_trigger` / `subagent_orchestration` / `child_session_archive`（此前 `host-boundary.md` §五 自记「未入登记表 / 无对应槽位列」，声明面与权威表不闭合；change `declare-host-capability-slots` / F-160）；同轮修正 `dsh` 行「tidy 亦可消费删除通道」为「实删 owner 单值 `aind-feature-discard`」（随 change `restore-session-delete-ownership` / F-172 归属回退）。登记表**无机械守卫**，改列须人工复核。
- 2026-09-27：初版（三 skill 共用盘点）
- 2026-09-28：治理化改造（dirty/in_merge/is_master、`-C` 锁定）
- 2026-09-28：项目锚点改造（openspec changes 数据源、四对象关联、orphan 标记、merged_to_master 前置）
- 2026-09-29：纯会话治理（会话增加 `category` 标记；orphan 定义扩展至空 directory）
- 2026-10-05：关联补充（`change_to_branch` 由命名匹配扩为「命名匹配 ∪ 分支 diff 命中 `openspec/changes/<name>/`」，支持一分支多 change）
- 2026-10-17：OpenCode 记录对账（增 `project_id_source` / `orphan_records`；补 projectID 解析 + OpenCode worktree 写操作 / loaded location 契约；删「git worktree list 已覆盖仓库侧」错假设）
- 2026-11-06：价值盘点扩展（可选键：领先提交主题 / ahead-behind 计数（vs master 与 vs origin）/ 逐 worktree change 任务完成度；detached 以 head sha 充当 ref；逐 worktree openspec 调用复用 `./skills/_shared/worktree_branch_changes.py` 的 Windows shim 兼容入口）
- 2026-11-07：在途活跃感知 + B 形态进度（可选键：`last_activity` 三挂点——per-site = max(会话 time_updated, committerdate) / per-branch = committerdate / per-change = change 目录 master 最后提交时间（登记未提交 = `registered-uncommitted` 新生，stale_days = 0）+ `stale_days`（距盘点整天数）+ 顶层 `changes_registry[]`（per-change 行）+ `branch_tasks` 分支侧 tasks.md 勾选读取（`ls-tree` 判存缺、失败存疑、勾选口径与 openspec 一致））
- 2026-11-14：DSH 源（项目锚点 / 双形态会话 / 投影兜底 / subagent 归档继承 / 文件 mtime 闲置 / `worktree_source=git` + E3 N/A；新增 `session_source=dsh`、顶层 `idle_source`、`sessions[].source` / `idle_source` / `archived`、`source_reasons.sessions` DSH 源名 + 记因值，与能力登记表）
- 2026-11-15：能力登记表新增 `session_archive` 列（dsh=`host-ui`，sessions=`读 + 归档（宿主 UI）`，删除仍 `N/A（dsh 不支持 会话删除）`）；对象语义改指针 `./lifecycle-object-contract.md`（A/B/C 唯一权威），本表只登记宿主能力槽位。
- 2026-11-07：数据面换代（一审入口改 `opencode db` 只读 SELECT：Q1 `project` / Q2 `session_v2` / Q3 `worktree`；回退链 db → API → CLI 逐级记因；四条护栏（SELECT 闸 / argv 数组 / schema 指纹 / 禁碰 db 文件）；空集 ≠ 失败；`sessions[]` 增 `time_idle` + `parent_id`，`session_source` 增 `db`，新增 `worktree_source` / `unregistered_worktrees`（双向差集，E3 机械判据）/ `source_reasons` / `db_probe`，`worktree_to_session` 增主会话标题、`time_idle` 与 `session_count`；per-site 活跃改取 `time_idle` 并记 `session_clock`；`project.worktree` 取代 `project_directory` 为 projectID canonical；tidy 闲置判定仍取 `time_updated`——有意留边界，另立 change 再议）

- 2026-11-21：范围过滤与分片输出（`--only` / `--item` / `--since` 三参数 + 13 类对象闭集与锚点映射表 + `filter` 记因面 + 显式 `--output-dir` 分片 + `read_inventory_slice.py` 按对象读 + 兼容锁定「无参调用形态不变」+ 扫描型 / 处置型消费分工；设计裁决见 change `scope-aind-shard-inventory-output` 的 design D1-D7）

- 2026-12-08：合并 master 的子会话通道（`tidy-child-session-channel`）与 F-187 / F-95 / F-185 内容；版本 0.9。

**相关文件**：`./classify-contract.md`（处置判定）、`./gate-contract.md`（门禁规则）、./skills/_shared/worktree_inventory.py（实现）、./skills/_shared/read_inventory_slice.py（按对象读）、./skills/_shared/worktree_branch_changes.py（逐 worktree openspec 调用复用）

**最后更新**：2026-12-10
**版本**：0.11
