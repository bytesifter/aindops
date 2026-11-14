# Design：add-dsh-state-reader

## Context

见 `proposal.md` 的 Why。设计只需三个既有事实：

- `skills/_shared/references/inventory-contract.md` 已定义「数据源端点 → 回退链 → 统一输出 JSON → `source_reasons` 逐级记因」——这是本设计**接入**的契约，不新建层。
- DSH 存储事实（已实测，2026-11-14 复核）：`~/.dsh/sessions/<mangled-cwd>/` 下有两种会话目录——top-level `session-<id>/` 与 subagent `<id>/`；两者均含 `session.v4.jsonl.zstd`，首帧为 `{"type":"session",...cwd}` 头，subagent 首帧另带 `parentSession` / `origin=subagent` / `delegationDepth`。`~/.dsh/storages/session_projcache/sessions/` 同样有 `session-<id>.json` 与 `<id>.json` 两种投影（identity / `turnBoundary` / `sessionStats` / 标题）。`~/.dsh/storages/workspace.json`（version 2）的归档态在 `global.archivedSessionIds`（数组），工作区 sessionIds 在 `tables.workspaces[<ws>].sessionIds`（**空格拼接字符串**，只登记 top-level，不含 subagent）。
- `norms/AGENTS-openspec.md` §六「幂等键与绑定判定」已定义 change 名 ↔ worktree 名 ↔ `feature/<change>` 分支名的幂等键，同节「分支兜底」与「降级」两条条款也已在位——缺的是**执行判据**，不是规则本身。（引用按条款名，不按行号：master 上该处已由 127/128 漂移到 129/130。）

## Goals / Non-Goals

**Goals**

- DSH 装配面的项目上，`and-worktree-audit` / `and-env-tidy` 的**工作树与分支面**与 opencode 项目等价。
- 会话面在 DSH 上可读（元数据与闲置），**不可写**（删除明确 N/A）。
- 加第三个宿主时，只需在源链登记一条源 + 在能力登记表加一行。
- §六 身份链在 DSH 建树流程下可机械通过。

**Non-Goals**

- 任何会话删除 / 归档写动作（DSH 无 CLI 等价，且删除不可逆）。
- `and-localenv-govern` 的 DSH 应用适配器（另案：治理对象应是 `~/.dsh` 缓存与会话）。
- 解压会话正文或事件流（只用头部帧与投影缓存）。
- 改造 opencode 源链行为。

## Decisions

### D1 接源链，不新建「宿主抽象层」

`worktree_inventory.py` 现有三档（db → API → CLI）是 opencode 内部的回退；扩为**按宿主探测的源链**：探测装配面（`add-dsh-target` 的宿主根）→ 命中 dsh 则先跑 DSH 源，否则跑 opencode 源。输出结构、`source_reasons` 语义、`project_id_source` 字段全部沿用。

**否决**「新建 `StateAdapter` 接口 + 每个宿主实现类」：与 `add-dsh-target` 的 D1 同理——第三个宿主的形态未知，接口会把未知压成错误抽象；且现有契约已能承载"多源 + 记因"，新增一层是重复机制。

### D2 四个数据源与对象映射

| 对象 | opencode 源 | DSH 源 | 备注 |
|---|---|---|---|
| project | `project` 表（`worktree` 匹配 canonical） | `<mangled-cwd>` 目录名 + `identity.cwd` 校验 | 碰撞或多 cwd 归一化同名 → `ambiguous` |
| session | `session_v2` 表 | `session_projcache/sessions/`（`session-<id>.json` ∪ `<id>.json` 投影）+ `~/.dsh/sessions/<dir>/`（`session-<id>/` ∪ `<id>/` 真源清单） | 投影缺失 → 目录兜底 + `cache-miss`；子代理会话一并入列并带 `parent_id` |
| session 归档态 | `time_archived` 列 | `workspace.json` 的 `global.archivedSessionIds`（仅 top-level） | top-level 直接查；subagent 继承父会话归档态，父不可解析记 `unknown`，[禁止] 默认判活 |
| worktree | `worktree` 表 | **`git worktree list --porcelain`** | 工作树是 git 事实，不是宿主事实；输出 `worktree_source=git` |
| change | `openspec list --json` | 同 | 不变 |

**理由**：把 worktree 面拉出宿主读取器是关键决定——它让「盘点四类对象」里最重的一类（工作树）跨宿主零成本，也让 DSH 源只需覆盖会话与项目。

### D3 闲置口径：会话**文件**的 mtime，且暴露来源

会话闲置天数 = 会话目录内 `session.v4.jsonl.zstd` 的 **文件 mtime** 与当前时间差。

两条禁令都是有实测依据的：

- [禁止] 用**目录** mtime：追加写只更新文件 mtime，目录 mtime 只在条目增删时变，用它会退化成"会话创建时刻"，闲置天数系统性偏大。实测（2026-11-10 15:08 本机）：本会话文件从 13:51 的 67,355 字节增至 898,888 字节，文件 mtime 同步推进到当下；13:49 结束的会话文件 mtime 停在 13:49；约 17 小时前的旧会话 mtime 停在 21:40。三例均与"最后活动时刻"一致。
- [禁止] 解压取尾事件：尾帧读取代价大且无必要（上面已证明文件 mtime 足够）。

输出增 `idle_source`（`file-mtime` / `table` / `unknown`），让"两个宿主的闲置天数可比性"成为可核事实而不是隐含假设。

### D4 project 锚点：目录名 + cwd 校验，碰撞 fail-closed

mangled 目录名是 cwd 的投影，可能在不同路径上碰撞（如 `D:\code\a-b` 与 `D:\code\a\b`）。判定次序：目录名快路径 → 读该目录下会话头的 `cwd` 字段确认 → 多目录命中同一 cwd，或多 cwd 落在同一目录名 → `ambiguous` 并记因，[禁止] 猜。

### D5 `feature/` 前缀保留，`named_change` / `feat_dir_of` 不改

**采纳**「保留前缀 + DSH 流程补 `switch`」；**否决**「放宽 `named_change` 接受裸 `<change>`」：

- 放宽会让身份链出现两种合法方言（`feature/a-b` 与 `a-b` 同 change），`feat_dir_of` 的派生名撞车面扩大，而 `resolve_iteration` 的消歧只靠 README 页脚，容错余量被吃光；
- DSH 的 `create_worktree` 让**目录名 = change 名**，主判据（目录名 == change 名）反而成立，比 opencode 的随机目录名更贴合 §六——此时唯一缺的是分支名那一步 `switch`，补一步比放宽一套规则便宜。

§六 补文落在「分支兜底」条款旁（同一段，不新开小节）：DSH 宿主 [必须] `create_worktree` 的 name 传 change 名，建后 [必须] `git switch -c feature/<change>`；若 `git branch --show-current` 为空（detached HEAD）即失败 → 停止并报告。

### D6 能力登记表：两行、三列，消费方按表判

| 宿主 | sessions | worktrees | app-state |
|---|---|---|---|
| opencode | 读 + 写（`session delete`） | 读 + 建删（治理） | 读（`opencode.db` 回收） |
| dsh | 读（元数据 / 闲置） | 读（git 原生） | 无 |

消费方（audit / tidy / discard）按表判定：能力缺失 → 按 `skills/_shared/references/base-definition.md` 的 `N/A（<宿主> 不支持 <能力>）` 记法记因（**记法正文的唯一权威在该文件**，本文件与 `add-dsh-target` 只引用、不复述）+ 引导人工；能力存在但读取失败 → 红（fail-closed）。**理由**：这条把 §六「降级」条款从一句原则变成可执行判据——降级必须指名是哪一项、记什么状态。

`worktrees` 槽位在 DSH 下以 `worktree_source=git` 供数：此时**不存在宿主 worktree 注册表**，`unregistered_worktrees` 置 `null`，E3 的「git ∖ 注册表」半边按 **N/A（无注册表）** 处理，[禁止] 把空注册表当成「全量未登记」误报；opencode 侧 `worktree_source=db` 的 E3 语义不变。该口径需同步到 audit / tidy 的判据（任务 5.1 / 5.2）。

### D7 会话写动作：显式 N/A，不伪造等价

`and-feature-discard` 的会话回收在 DSH 下记 `N/A（dsh 不支持 会话删除）`（按 base-definition 记法，能力槽位填「会话删除」），引导用户在 DSH 面板/文件层人工处理，[禁止] 由 skill 直接删 `~/.dsh/sessions` 下的文件（不可逆且会绕过 DSH 自身的状态账）。

### D8 存储格式 fail-closed

读取器只认已知版本前缀（当前 `session.v4`）；遇到未知版本 → 该源记 `format-unknown` 并降级到下一源，[禁止] 按"猜测结构"解析。**理由**：DSH 还在快速演进（本机 0.2.2-rc.1），硬解析迟早静默错读，错读比读不到更坏。

### D9 会话双形态与子代理（2026-11-14 实测补正）

DSH 的会话标识有**两种形态**，读取器 [必须] 同时接受，不得只认 `session-` 前缀：

| 形态 | 目录 | 投影 | 首帧 |
|---|---|---|---|
| top-level | `session-<id>/` | `session-<id>.json` | `id=session-<id>`，无 `parentSession` |
| subagent | `<id>/`（裸 UUID） | `<id>.json` | `id=<id>`，`parentSession=session-<parent>`、`origin=subagent`、`delegationDepth≥1` |

规则：

- **canonical id 归一**：比较 / 去重前 [必须] 先剥掉可选的 `session-` 前缀；目录名、投影 id、`workspace.sessionIds` 三者以归一值对齐。
- **输出取值**：`session_source` 取 `dsh`（源链命中），`source_reasons.sessions` 记 DSH 源名（`dsh-projcache` / `dsh-dir-scan`）；`worktree_source` 取 `git`。
- **subagent 入列**：按首帧 `parentSession` 映射为 `parent_id`，`origin` 映射来源；不因裸 UUID 目录而漏读或误判为孤儿。
- **归档态分层**：top-level 用 `global.archivedSessionIds`；subagent 不在 workspace 登记，按父会话归档态继承；父会话不可解析 → `unknown`，[禁止] 默认活。
- **报告口径**：DSH 无 opencode 版本 / 表名，头部口径改记 `dsh` 版本或 `N/A`（模板与任务 5.4 同步）。

**理由**：子代理会话在盘面已实证存在（如 `a0a96ec5-…` 的 `parentSession=session-5a3779e1-…`），只认 `session-*` 会系统性漏读，并让「会话数 / 活跃 / 归档」三面全部偏；这不是新增能力，而是同一读取面的形态覆盖。

## Risks / Trade-offs

- [projcache 是缓存，可能被清空或重建] → 目录扫描兜底 + `cache-miss` 记因；兜底路径只依赖文件 mtime 与目录存在性，不依赖缓存内容。
- [mangled 目录名碰撞] → D4 的 cwd 校验 + `ambiguous`，fail-closed 而非取第一个。
- [DSH 存储版本演进] → D8 版本前缀检测 + fail-closed。
- [既有 opencode 用例回归] → 源链改造不改 opencode 分支语义，`test_worktree_db_plane.py` 与 `test_worktree_inventory.py` 的既有断言必须全绿；DSH 源用例单独文件，不改既有用例。
- [工作树面用 `git worktree list` 后，与 opencode 的 `worktree` 表出现两套真源] → 只读场景以 git 为权威（表只作补充字段），写治理场景（建删）仍归宿主；输出标 `worktree_source`，不一致时以 git 为准并记因；DSH 侧无注册表时 E3 按 N/A，不做空表差集。
- [子代理会话归档态不可直接读] → subagent 不在 workspace 登记；按父会话归档态继承，父不可解析记 `unknown`，[禁止] 默认判活或默认判死。

## Migration Plan

0. **开工前置**：本 change [必须] 在独立 feature worktree（分支 `feature/add-dsh-state-reader`）内实施，[禁止] 与 `add-dsh-target` 共用 worktree——合并门禁的 `branch_binding` 会把两个 change 目录数成基数 2 并判违规；基线取已合入 `add-dsh-target` 的 master。
1. 先在 andops 自仓跑一次 `and-worktree-audit`，记录改造前的 opencode 结果作为对照。
2. 落 DSH 源后，在 DSH 装配的本仓再跑一次，人工比对工作树清单与 git 输出一致。
3. 下游 DSH 项目按需重启会话后复跑，确认 `source_reasons` 里出现 `dsh-projcache` / `dir-scan` 记因。
4. 回滚：本 change 全程只读、零写动作，回滚即 revert 本 change 的提交，配置与项目侧零改动。运行期韧性 [禁止] 靠开关——DSH 源读不到 / 格式未知时按 D8 自动降级到下一源（`format-unknown` / `cache-miss` 逐级记因）。**否决** 运行时开关（`--source` 参数或声明面 `state.source` 键）：探测是按装配面自动进行的，加开关会把"探测"多态化成三个覆盖值，且开关自身成为需要维护与测试的第三个面。

## Open Questions

- `workspace.json` 是否可能多份（多工作区/多 profile），本机只见一份；单份的 shape 已确认（`global.archivedSessionIds` 数组 + `tables.workspaces[<id>].sessionIds` 空格串、只含 top-level）；若多份，归档态需按 cwd 归属合并，待实测确认后定。

> 原「DSH 会话 mtime 是否随活跃更新」已在 D3 以实测关闭（并同时修正为**文件** mtime），不再列为未决。
