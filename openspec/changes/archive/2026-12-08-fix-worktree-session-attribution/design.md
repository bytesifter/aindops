# Design

## Context

见 `proposal.md` Why。当前实现与约束如下：

- DSH 装配面判定后，`worktree_inventory.py:1295-1311` 用 `dsh_source.project_session_dirs(master_dir)` 取「master ∪ 现存 `.agents/worktrees/*` ∪ 前缀归属孤儿目录」，`dsh_sessions.scan` 逐目录枚举 session 文件；归属只在 `:1339-1356` 按 `directory` 字面比较补 `master` / `attached` / `orphan`，`:1475-1489` 的 `worktree_to_session` 也只按目录精确交集。
- `dsh_sessions.py:57-75` 的 `read_projections` 仅取 `identity.cwd` / 标题 / 统计；宿主投影里的 `worktree`（旧 schema，`created[]`）、`forgeWorktree`（新 schema，`created`）与 `workingDirectory` 归属字段未被读取（本机 2026-12-05 对 `~/.dsh/storages/session_projcache/sessions/*.json` 实证：172 份投影中 9 份带非空工作树关联，其中 8 份的 worktree 路径已不在磁盘——5 × `closeout-chain-hardening` + 3 × `dsh-c51d59cd-9b35` / `dsh-7d6abda0-796d` / `dsh-7ece9a84-46de`；仅 1 份 myagent 树仍在）。
- 2026-11-18 的失败链是「`worktree_to_session` 无映射 + `~/.dsh/sessions` 无对应目录 ⇒ 判所属会话不存在 ⇒ 删工作树」（`dev-notes/governance/20261118-224536/report.md:128-129` / `:142-143`）。同一形态在 cache 幽灵上已有先例：`session-663e6b84` 经宿主 `archive_session` 返 `session/not-found`，但宿主 CRUD 面仍列该会话（`dev-notes/governance/20261121-223138/report.md:112`）。**会话存在性不能由会话目录存在性推断**；宿主投影与 `archivedSessionIds` 才是可读的宿主事实面。
- 约束：盘点引擎是纯标准库脚本，不能调用宿主工具（`list_sessions` / `archive_session` 在 skill 会话侧，不在脚本侧）；只读；`.dsh/skills/_shared/` 为镜像副本；`sessions[]` / `correlations` / `FILTER_TYPES` 已有消费方（`aind-env-tidy` / `aind-worktree-audit` / `aind-feature-discard` / `aind-feature-admit`）；报告契约小节按「只增不改」扩。

## Goals / Non-Goals

**Goals：**

- 归属判定与宿主事实对拍：宿主投影的工作树关联、`workingDirectory`、会话目录三源合并；子目录启动、盘符大小写、worktree 内嵌 worktree 均可正确归属。
- 会话存在性不因目录缺失被误判：宿主投影有记录、会话目录已缺失的会话可被识别并进入盘点面。
- 幽灵会话可机械发现、可复核、fail-closed：新增 `ghost_sessions` 面与 `source` 三态；报告有稳定小节；未观测 [禁止] 记空集。
- 回收前置可信：`aind-feature-admit` 不再以「盘点无映射」当「会话不存在」，归属面降级时 fail-closed 保留。
- 向后兼容：`sessions[]` 既有字段语义不变；新增均为可选键；`--only` 闭集只增。

**Non-Goals：**

- 不改目标机取数路径与面板失败显式化（F-187 / `fix-target-face-probe-path`，同文件不同函数面）。
- 不实删幽灵会话：删除授权归 `aind-feature-discard`，本 change 只让候选面可见。
- 不做「无宿主工作树关联的纯投影 cache 幽灵」的通用对账（如 master 会话目录已删、投影仍在）——记 `source_reasons.projection`，不在 `ghost_sessions` 面以空集冒充；如需覆盖另立条目。
- 不改 `aind-worktree-audit` 的 E1-E3 与看板口径；不改 `aind-env-tidy` 的「不实删」边界。
- 不迁移 / 清理宿主 `~/.dsh` 存储（只读）。

## Decisions

**D1 宿主投影是会话存在性与工作树关联的一级事实；会话目录与 cwd 为回退。**

- `read_projections` 返回新增 `working_directory`（`rows.workingDirectory.val`）、`worktree_path` / `worktree_branch`（优先 `rows.forgeWorktree.val.created`，缺失回退 `rows.worktree.val.created` 的最后一条；两者冲突时以 `forgeWorktree` 为准并记 `attribution_source=host-worktree-conflict`）、`worktree_owned`、`last_activity`（`rows.timeContext.val.lastMessageTime`，可缺）。
- `scan` 对每个会话产出 `host_worktree` / `working_directory` / `worktree_branch` / `attribution_source`（`host-worktree` / `dir-map` / `cwd`），`directory` 取「宿主工作树 → 会话目录映射 → cwd」；`working_directory` 保留真实 cwd 供报告复核。
- `scan` 增出「投影有、会话目录无」的记录（`session_dir_present=false`），供幽灵面使用；`sessions[]` 仍只收目录扫描结果，不改既有计数口径。
- 备选：①继续只用 cwd（现行 bug：目录缺失即判不存在）；②让引擎调用宿主 `list_sessions`——脚本侧无该工具、无稳定机器格式；③只扩会话目录集——能补 F-157 的 orphan-dir，但补不了投影有目录无的记录与宿主显式 worktree 关联。均不采纳。

**D2 归属类别扩为四值，并与 `git worktree list` 注册面双向对拍。**

- `category` 闭集 = `master`（归属落点为 master）/ `attached`（命中现有 git worktree 注册）/ `ghost`（宿主声明属本项目 worktree 命名空间，但路径不在磁盘或不在 git 注册）/ `orphan`（无工作树关联的游离会话）。
- 新增 `worktree_registered`（`true` / `false` / `null`）与 `attribution_source`；`ghost` 行另带 `on_disk` / `session_dir_present`，使「路径没了」与「宿主记录残留」两类可分辨。
- `worktree_to_session` 改为按**归属工作树**聚合：一个 git worktree 目录可收到在子目录启动的会话；`session_count` 语义不变。`orphans.sessions` 只含 `orphan`，不含 `ghost`（避免同一对象进两个候选集）。
- 备选：①保留三值 + 布尔 `on_disk`——消费方要两个字段组合才判幽灵，报告与 C 表易误读；②把 `ghost` 并入 `orphan`——tidy 会把幽灵当游离会话闲置处理，回收对象集再次失真；③新开两个数组 `attached` / `ghost`——破坏既有 `sessions[]` 行模型。均不采纳。

**D3 路径对拍 = `norm_key` 精确 + 目录边界包含 + 最长前缀。**

- 精确匹配用 `dsh_source.norm_key`（正斜杠 + 小写）；包含匹配要求分隔符边界（`_under` 同口径），先判 master，再在 worktree 集合内取最长前缀（支持 `.../dsh-e87f0e4b-0e97/.agents/worktrees/split-ring-planning-two-parts` 这类内嵌树）。
- 相邻项目 / 前缀撞名（`andops2`）不误收；master 目录自身及其普通子目录（如 `docs/`）归 `master`，不误判为 worktree。
- 备选：①`realpath` 解析——已删路径无法解析、平台差异、反而不稳定；②裸 `startswith`——把 `andops2` 与兄弟树误收；③保持字面相等——现行 bug。均不采纳。

**D4 新增 `ghost_sessions` 面与报告稳定小节，source 三态 fail-closed。**

- `ghost_sessions` 行：`{id, title, parent_id, host_worktree, working_directory, worktree_branch, directory, session_dir_present, on_disk, registered_in_git, ghost_kind, archived, time_idle, idle_days, source, idle_source}`；只收 top-level（subagent 随父，不单列），归档态照实记 `archived`。
- `ghost_kind` ∈ `worktree-missing` / `worktree-unregistered` / `both`：`on_disk=false` → missing；`registered_in_git=false` 且 `on_disk=true` → unregistered；两者皆假 → both。
- `ghost_sessions_source` ∈ `observed` / `partial:<reason>`（如 `projection-cache-missing` / `projection-unreadable:<n>` / `attribution-gap:<n>`）/ `unobserved:<reason>`（`not-dsh-host` / `project-<reason>`）。未观测时 `ghost_sessions: null`，[禁止] 以 `[]` 冒充空集；空集才输出 `[]`。
- 报告模板新增 `## 幽灵会话（工作树已不在磁盘）` 契约小节（列：会话 / 标题 / 宿主工作树 / 分支 / 会话目录 / 磁盘 / git 注册 / 闲置天数 / 处置），位置在 `## 已归档会话（可删候选）` 之后、`## 目标机游离工作树（detached / 非工作树目录）` 之前；空集也 [必须] 落行；「候选 ≠ 授权」指向 `aind-feature-discard`。
- `FILTER_TYPES` 增 `ghost_sessions`（锚 `id`，活跃锚 `time_idle`），`FACE_SOURCE_KEYS` 增 `ghost_sessions_source`；过滤收缩不涉及 `worktree_to_session`（幽灵无现存工作树端点）。契约表当前缺既有 `target_worktrees` 行（码 14 类 / 表 13 类，F-85 残项），本 change 同轮补齐为 15 类，避免新增行落在自相矛盾的表上。
- 备选：①复用 `correlations.orphans.sessions` 加标记——报告无稳定数据面，且 `orphan` 语义被污染；②tidy 现场用 `Test-Path` 推导——逻辑出引擎、记因不可复核；③并入 `archived_sessions`——幽灵多数未归档，语义错。均不采纳。

**D5 回收前置只认宿主事实 + fail-closed，不再接受「无映射 = 不存在」。**

- `integration-standards.md` §五「会话前置」改写：删工作树前 [必须] 同时满足——① `data_plane.attribution` 为 `ok`（非 `partial` / `degraded`）；② DSH 宿主另要求 `ghost_sessions_source` 为 `observed`（`partial` / `unobserved:project-*` 即停删；`unobserved:not-dsh-host` 按 OpenCode 既有 `session_source` 口径判）；③ 该工作树的归属会话已归档（`archivedSessionIds` 命中 / `sessions[].archived=true`），或归属面确无活跃会话（`worktree_to_session` 无行且 `ghost_sessions` 无该工作树行、宿主投影无该工作树关联）；④ 报告并列工作树路径 / 宿主会话 id / 归属记因。
- 归属面或幽灵面降级 → 保留载体，C 行 `blocked-host`，交接 `aind-feature-discard`；[禁止] 以 `~/.dsh/sessions` 无目录或 `worktree_to_session` 空表自证「会话不存在」。
- 备选：①只修引擎、不动标准——同一误读仍可复发（11-18 的 C 表写法就是标准缺口径）；②改 `safety-redlines.md`——那是安全地板，不是收口前置；③标准里让 skill 自 grep 会话目录——正是被证伪的判定。均不采纳。

## Risks / Trade-offs

- [投影是宿主私有存储，schema 可能漂移] → 双 schema 防御式读取；字段缺失记 `None` + 记因，回退目录/cwd；契约注明「只读宿主事实面、不承诺私有格式稳定」，单测同时覆盖新旧 schema。
- [类目包含匹配把相邻树 / master 子目录误收] → 分隔符边界 + 最长前缀 + 先 master 后 worktree；补 `andops2`、master `docs/`、内嵌 worktree 三组夹具。
- [幽灵面与 `archived_sessions` / `orphans.sessions` 重叠] → 三类定义互斥：活跃 top-level 中 `ghost` 不入 `orphan`，归档面仍以目录存在为前提；单测断言集合不重叠。
- [新增第 15 类过滤对象 + 契约表既有缺行] → 纯增量新增 `ghost_sessions`；同轮补 `target_worktrees` 行（F-85 残项）使表与代码对齐；既有 `--only` 清单与输出键不变；`test_inventory_scope_contract.py` 与契约表同轮核对。
- [报告契约小节改动破坏既有报告回归] → 只增不改、位置固定；`test_governance_report_template.py` 同组更新；既有三小节名称 / 列语义 / 顺序不动。
- [宿主对 cache 幽灵归档返 `not-found`] → 幽灵面记 `blocked-host` / 通道不可用原因，不伪造「已归档」；删除仍归 discard，禁止绕过宿主删文件。
- [每轮多读全量投影（本机 172 份）] → `scan` 本就读取投影；新增仅多解析两个 row，量级不变。

## Migration Plan

- **实施顺序**：在 `fix-target-face-probe-path` 之后合入（同一 `worktree_inventory.py`，避免冲突）；先落 `dsh_sessions` 事实读取，再落归属 / 幽灵面，随后契约 / 报告 / 消费标准，最后镜像与回归。
- **数据迁移**：无。纯只读取数 + 文档/契约扩面；不迁移 / 不清理 `~/.dsh`。
- **回滚**：revert 本 change 的合并提交即可；新增字段均为可选键，回滚不影响既有报告解析。
- **合并后验收**：master worktree 跑一轮 `aind-env-tidy` 只读盘点，`ghost_sessions_source` 不再 `unobserved`，报告 `## 幽灵会话（工作树已不在磁盘）` 小节出现；用宿主投影 ground truth（worktree 路径存在性）逐条对拍；在 `aind-feature-admit` 对一棵已知有归属会话的工作树做不删树的准入演练，确认 `worktree_to_session` 有映射且归属面降级时不删。
- **存量 5 条幽灵**：本 change 只让其在报告中可见；删除走 `aind-feature-discard` 授权，不在本 change 内执行。

## Scope

初始触碰路径集（任务给定）= `skills/_shared/worktree_inventory.py`、`skills/_shared/dsh_sessions.py` 及 `.dsh/skills/_shared/` 两份镜像。据实扩展（均已在本 design / proposal 说明理由）：

- `skills/_shared/references/inventory-contract.md`：新面 / 新字段 / source / 对象闭集 [必须] 同轮改契约，否则消费方按旧表读不到；同轮补表内既有 `target_worktrees` 缺行（码 14 类 / 表 13 类，F-85 残项）。
- `skills/_shared/templates/governance-report.md` 与 `norms/flow/governance-standards.md` §六：报告的契约小节清单是稳定面，模板改了不同步规范正文会判「结构权威漂移」；同轮补齐 §六 既有 `## 目标机游离工作树（detached / 非工作树目录）` 缺行（F-85 残项）。
- `skills/aind-feature-admit/references/integration-standards.md` §五：回收前置的可信度是本条影响的另一半，只修引擎不修口径会留下同一误读通道。
- `skills/aind-env-tidy/SKILL.md` 会话回收义务段：幽灵候选面的消费点。
- `skills/_shared/tests/` 四个测试文件与 `.dsh/` 镜像：回归与副本一致性。

不扩展：`aind-worktree-audit` 标准、`safety-redlines.md`、`reclaim-contract.md`、`lifecycle-object-contract.md`（本 change 不新增对象类型，幽灵仍属 `session`）。
