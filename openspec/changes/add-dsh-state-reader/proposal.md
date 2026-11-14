# Proposal：add-dsh-state-reader

## Why

治理面（盘点 / 收敛 / 回收）的一审数据源是 `opencode db` 的只读 SELECT：`project` / `session_v2` / `worktree` 三张表，共被 11 个文件 68 处调用（`worktree_inventory.py` 31 处、`inventory-contract.md` 18 处、`and-worktree-audit` 11 处、`and-env-tidy` 4 处、`and-feature-discard` 4 处）。DSH 侧没有等价入口——会话是 `~/.dsh/sessions/**/session.v4.jsonl.zstd`，有 top-level `session-<id>/` 与 subagent `<id>/` 双形态，首帧带 `parentSession` / `origin`；项目是 cwd 派生目录，工作树是 git 原生。结果是：在 DSH 上，`and-worktree-audit` 看不见任何现场，`and-env-tidy` 的会话回收与闲置判定失效，`and-feature-discard` 的 `opencode session delete` 无对应动作。

同时 §六 的分支绑定在 DSH 建出的分支名上退化：`named_change` 只认 `feature/` 前缀，`feat_dir_of` 拿整个分支名当迭代目录后缀；DSH `create_worktree` 默认给的是 `<change 或随机名>`，于是身份链从「声明」降级为「diff 推断」，`resolve_iteration` 直接报 missing。

本 change 只做**读取面**与**身份链补步**，不含任何写动作。

本 change 是同一扩展形态的**第二张表**：装配面 profile 表归 `add-dsh-target`，状态面源链与能力登记表归本 change；两者都以数据 / 模块承载，「加宿主 = 加一行 + 一个模块」，[禁止] 引入接口层或框架层（分工判据见 `add-dsh-target/design.md` D1.1）。

## What Changes

- **状态面接进既有回退链（不新建层）**：`worktree_inventory.py` 的数据源从「db → API → CLI（三档全 opencode）」扩为「按宿主探测的源链」，DSH 源与 opencode 源并列，输出仍走 `inventory-contract.md` 的统一 JSON 与 `source_reasons` 逐级记因。
- **DSH 数据源四件**：`~/.dsh/storages/session_projcache/sessions/`（会话投影：`session-<id>.json` 与 subagent `<id>.json` 双形态，含 identity / cwd / 统计 / 标题）、`~/.dsh/sessions/<mangled-cwd>/`（真源：`session-<id>/` 与 subagent `<id>/` 双形态；`session.v4.jsonl.zstd` 的**文件 mtime** 作活跃度，目录 mtime 不随追加写变化，[禁止] 使用；subagent 首帧另带 `parentSession` / `origin`）、`~/.dsh/storages/workspace.json`（归档态 `global.archivedSessionIds` + 工作区 `tables.workspaces[].sessionIds`）、`git worktree list --porcelain`（工作树与分支）。**工作树与分支是 git 的事实，不入宿主读取器**。
- **子代理会话**：首帧 `origin=subagent` / `parentSession` / `delegationDepth` 是既成事实；subagent 会话按 `parent_id` 归并进统一会话清单。其归档态不直接读 workspace（workspace 只登记 top-level），按「父会话归档态继承 / 父不可解析记 `unknown`」判定，[禁止] 默认判活。
- **契约扩写**：`skills/_shared/references/inventory-contract.md` 增 DSH 源端点、四对象映射表、源取值（`session_source=dsh` / `worktree_source=git`）与三个新记因值（`cache-miss` / `ambiguous` / `format-unknown`）；其余消费方（audit / tidy / discard 的 standards）改为指针引用该契约，不复述判据。
- **空闲口径统一**：会话闲置 = 会话文件的 mtime 与当前时间差（[禁止] 用目录 mtime，[禁止] 解压取尾事件），与 opencode 侧 `time_idle` 语义对齐但来源不同，[必须] 在输出里标 `idle_source`。
- **§六 身份链补步（保留 `feature/` 前缀）**：`norms/AGENTS-openspec.md` §六 补「DSH 宿主：`create_worktree` 的 name 传 change 名，建后 [必须] `git switch -c feature/<change>`」，并把 §六「降级」条款（非 opencode 宿主）改为可执行判据（哪个检查项、记什么状态、fail 还是 skip）。`named_change` / `feat_dir_of` **不改**。（按条款名引用，不按行号——行号已不可靠。）
- **能力登记表**：新增一张两行登记表（opencode / dsh × sessions / worktrees / app-state），声明某宿主是否具备某状态能力；消费方按表判「该面可用 / 该面 N/A」，[禁止] 用 try-catch 猜。
- **会话写动作不支持**：DSH 下删除会话无 CLI 等价（文件删除属破坏性动作），`and-feature-discard` 的会话回收记 `N/A（dsh 不支持 会话删除）` 并引导人工处理（记法正文见 `skills/_shared/references/base-definition.md`）。
- **不做**：`and-localenv-govern` 的 DSH 应用适配器（DSH 侧应治理 `~/.dsh` 缓存与会话，属本地环境治理域，另案）；任何宿主的会话删除写动作。
- 无 **BREAKING**：opencode 源链行为不变，只在探测到 DSH 装配面时追加源。

## Capabilities

> 本仓 `openspec/` 不设 specs（根 `AGENTS.md` §六.9），本 change 于 `.openspec.yaml` 声明 `skip_specs: true`。

### New Capabilities

无。

### Modified Capabilities

无。

## Impact

| 面 | 触点 | 量 |
|---|---|---|
| 盘点引擎 | `skills/_shared/worktree_inventory.py`（源链与 DSH reader）、`worktree_gate.py`、`worktree_classify.py` | 3 文件，新增 ~250 行 |
| 盘点契约 | `skills/_shared/references/inventory-contract.md`（DSH 端点 + 映射 + 记因值） | 1 文件 ~60 行 |
| 消费方判据 | `and-worktree-audit`（SKILL + audit-standards）、`and-env-tidy`（SKILL + governance-standards）、`and-feature-discard`（discard-standards） | 6 文件 |
| 规范 | `norms/AGENTS-openspec.md` §六（身份链补步 + 降级判据） | 1 文件 2–3 行 |
| 测试 | `test_worktree_inventory.py`、`test_worktree_db_plane.py`、`test_worktree_classify.py`、`test_worktree_merge_check.py` | 4 文件，新增 DSH 源用例 |
| 报告模板 | `_shared/templates/worktree-audit-report.md`、`governance-report.md`（`idle_source` / `worktree_source` 取值；头部口径支持 `dsh` 版本 / `N/A`） | 2 文件 |

**依赖**：`add-dsh-target` 产出的**宿主根**概念（声明面根探测）——本 change 用它判定"该项目装了哪个宿主"，故两者可并行立提案，落地顺序为 `add-dsh-target` 先行。

**风险**：DSH 存储格式带版本号（当前 `session.v4.jsonl.zstd`），版本演进会导致读取器失效 → 以版本前缀检测 + fail-closed 兜住；`session_projcache` 是缓存，且子代理会话会多出裸 UUID 目录（投影数与目录数不必相等），缺失时必须目录扫描兜底并记 `cache-miss`，[禁止] 当作「无会话」。

**上游确认**（`norms/AGENTS-project.md` §6.3）：技术方案层 `docs/technical/skill-system/`（shared-engine / entry-matrix）存在，本 change 属该层细化；愿景层 `docs/roadmap.md`、架构层 `docs/architecture/` 沿用不新建。按「上游存在但需同步」处理——tasks 4.3 与 5.1–5.4 即该层同步任务，归档前须一致。
