# Design

## Context

见 `proposal.md` — Why。设计需要约束的现状（均已实测）：

- 机制闭集与域闭集硬编码在 `scripts/lib/catalog.ps1` 顶部的 `$script:HostCleanMechanisms` / `$script:HostGovernDomains`；校验函数 `Test-HostCleanCatalogRow` 按「八列 + 域/机制/风险/scope/提权闭集 + 目标唯一」逐条拒收。
- `Read-HostCleanCatalog` 按 `Get-HostCleanDedupeKey` 对行去重（其余域为 `target`），空目标 `-` 不参与去重。
- `special` 机制的分派是 `switch ($Id)`（`scripts/lib/special.ps1:34`），未知标识返回 `failed`——这是一个可以照搬的分派形态，但它的**语义**是「OS 专有对象」。
- `Expand-HostCleanPath` 对非路径目标会走 `Get-Item` 失败后原样返回，因此非路径 target 不会炸，但也不该被当成路径处理。
- OpenCode 库 schema（只读实测）：`project`、`project_directory`、`worktree`、`session_v2` 四张表；后三张与 `project` 的外键全部带 `ON DELETE CASCADE`；`project` / `session_v2` 都有 `time_archived`。

## Goals / Non-Goals

**Goals:**

- 让「记录型占用」与「文件型占用」共用同一套声明、同一套产物、同一套风险门，不产生第二套执行入口。
- 让每个可逆动作都留下可执行的逆操作，使「可逆」成为证据而不是口头承诺。
- 让 `suggestions.json` 的 `unknown-large` 有出口。

**Non-Goals:**

- 不做多应用并行铺开：本 change 只落 `opencode` 一个适配器，其余工具等有实测数据再按同一契约新增。
- 不动 `and-env-tidy` 的项目内 git 实体治理（worktree 实体删除、分支、会话回收仍归它）。
- 不在服务运行期间停服务或重启 OpenCode。
- 不做 DB 迁移 / schema 变更。

## Decisions

### D1 新开 `app` 域 + `app-reclaim` 机制，不把应用状态塞进 `special`

`cleanup-standards.md` §2.1 自己写了「机制是**语义**，不是实现细节：新增操作系统只新增适配器与 catalog，[禁止] 改变机制语义」。把 `special`（OS 专有对象）挪用来表达「应用持久状态」正是该条禁止的行为；而且它会打开一个坏口子——此后任何新对象都能自称「特殊」。

| 方案 | 结论 |
|---|---|
| 复用 `special`，参数写 `opencode-project-archive` | 否决：改变机制语义，违反既有标准原文；且 `special` 会退化成垃圾抽屉 |
| 新域 `app` + 新机制 `app-reclaim` | **采纳**：语义干净，后续 Codex / Claude Code / bun 只是新增适配器 |

`special` 仍是「OS 专有对象」的唯一归属，两者不重叠。

### D2 去重键按域分叉：`app` 用 `(target, param)`，其余维持 `target`

一 target 一行在 path 域是对的（同一路径写两行不同年龄参数 = 声明自相矛盾）；在 app 域是错的——`opencode` 天然有五个动作。

```
去重键 = domain == 'app' ? (target, param) : (target)
```

选择「按域分叉」而不是「全局改成 (target, param)」：后者会允许 `%TEMP%` 同时以 7 天与 90 天两行存在，把现有的一致性问题重新打开。

### D3 适配器契约三段式：声明 / 勘探 / 执行分离

```
scripts/app/<tool>.ps1  [必须] 实现三个固定函数（实现时定稿）：

  Get-AppActions
      → @( @{ id; description } )

  Get-AppCandidates -Action <id> -Context <hashtable>
      → 只读。[必须] 不写库。[禁止] 调用 Invoke-AppAction。
        @{ candidates = @(@{ id; summary; ... }); evidence = @{...} }
        每个 candidate 自带引用证据（哪些行引用了它、被谁引用）

  Invoke-AppAction -Action <id> -Candidates <...> -Context <hashtable>
      → @{ applied; skipped; failed; reclaimed_bytes; rollback_path; reason }
        -Candidates 为 Get-AppCandidates 原样返回的候选数组
        rollback_path [必须] 指向已落盘的回滚脚本（不可逆动作留空）
```

适配器 [禁止] 再声明 `risk` / `reversible` / `requires_rollback`：这三个字段曾经写在 `Get-AppActions` 里，但全仓零消费者，风险门实际读的是 catalog 行第 5 列。声明与实际门控不一致就是文档负债，故契约只留 `id` 与 `description`。「每个可逆动作必须可回滚」由 `Invoke-AppAction` 返回非空 `rollback_path` 这条可执行断言兜底（`tests/app.test.ps1` 已覆盖），不靠字段自证。

`-Context` 是框架传给适配器的**只读运行上下文**，键位固定：

| 键 | 含义 |
|---|---|
| `tool` / `action` | 当前 target 与动作标识 |
| `database` | sqlite 库路径（catalog 未声明时取 `Get-HostCleanAppDefaultDatabase`） |
| `rollback_path` | 本次动作的回滚脚本落盘路径（report-only 为空串） |
| `rollback_dir` / `data_dir` | 回滚目录与产物数据根 |
| `now` / `age_days` / `active_window_days` | 判定时间基准与两个年龄参数 |
| `profile` | `apply` / `report-only` |
| `accessor` | 探测到的 sqlite 访问器（`sqlite3` / `node` / `bun`） |

选取三段式而非单函数，是因为 `profile = report-only` 必须能**只出候选**；把候选勘探塞进执行函数会让只读档变成「执行再回滚」，不可接受。

适配器由 `scripts/lib/app.ps1` 按 `target` 动态加载 `scripts/app/<target>.ps1`；文件不存在 → 该行记 `failed`（未知适配器），不影响其余条目——与 `special` 的「未知标识 → failed」同构。

适配器只在 `Invoke-HostCleanAppReclaim` 的函数作用域内 dot-source 并立即调用三个函数：函数定义随作用域回收，同批次多个 app 条目不会互相覆盖（`Get-AppActions` 等通用名不能泄漏到外层）。

### D4 `project` 行只允许归档，绝不删除

实测外键：`project_directory` / `worktree` / `session_v2` 对 `project.id` 全部 `ON DELETE CASCADE`。删一行 `project` 会静默带走它的会话、注册表与目录记录——这正是上一轮「刀一」刻意避开硬删的原因。

因此 `archive-projects` 的动作语义被**收敛为** `UPDATE project SET time_archived = <now> WHERE ...`，适配器 [禁止] 暴露任何 `DELETE FROM project`。

### D5 活跃引用保护：三条判据，任一命中即不归档

```
p 可归档 ⇔  p.time_archived IS NULL
        AND NOT EXISTS (worktree w WHERE w.project_id = p.id
                          AND 目录存在 AND 目录下含 .git)
        AND NOT EXISTS (session_v2 s WHERE s.project_id = p.id
                          AND s.time_archived IS NULL
                          AND (s.time_busy IS NOT NULL
                               OR now(s.time_updated) < active_window))
```

三条判据分别挡住三类事故：正在用的 worktree、正在跑的会话、刚用过还没归档的会话。`active_window` 复用 skill 既有 `age_days` 同族的可配置项，不进 catalog。

判据只对 `archive-projects` 生效；`dedupe-worktree-registry` 与 `drop-empty-worktrees` 有各自的前置（见 D6）。

### D6 每个动作的前置与逆操作，逐条写死

| 动作 | 风险档 | 前置（不满足即跳过该候选） | 逆操作 |
|---|---|---|---|
| `dedupe-worktree-registry` | `medium` | 同 `(project_id, 归一化目录)` 存在 ≥2 行 | 回滚脚本按被删行的原始字段 `INSERT` |
| `drop-empty-worktrees` | `high` | 目录存在 **且** 不含 `.git` **且** 无 `session_v2.directory` 指向它 | 回滚脚本 `INSERT` 注册行（目录内容不可恢复 → 该动作只对**空壳**开放，报告须列出被删目录的条目数=0） |
| `archive-projects` | `high` | D5 三条判据全不命中 | `UPDATE project SET time_archived = NULL WHERE id IN (...)` |
| `reclaim-orphan-sessions` | `high` | 所属 project 已归档 **且** 自身 `time_archived IS NULL` | `UPDATE session_v2 SET time_archived = NULL WHERE id IN (...)` |
| `prune-db-backups` | `high` | 文件名匹配 `opencode.db*.bak-*` **且** 非当前库、非当前 WAL | 文件 [禁止] 恢复（不可逆） |

风险档在 catalog 行第 5 列落地，由 `clean.ps1` 的风险门读取，是唯一门控权威面（适配器不声明风险档，见 D3）。`archive-projects` 定 `high`：它写 `project.time_archived`，会把该 project 下未归档的会话变成 orphan，副作用跨表可见；`dedupe-worktree-registry` 保持 `medium`，它是纯注册表重复行删除、有逐行 `INSERT` 回滚，且是首次 `apply` 的验证对象。

`drop-empty-worktrees` 是唯一动目录的动作，因此它的前置最严：**空壳**（无 `.git`）是硬条件，报告必须给出被删目录内的条目数。这与 `and-env-tidy` 处理空壳 worktree 的既有判据同源，不新造标准。

### D7 路径目标下沉到可再生子目录，不对「含运行中二进制」的目录用整树年龄门

实测 `.cache/opencode` 内有 `opencode-service-30544-0e10dc93.exe`（196 MB）——它不是缓存，是运行中的服务。`age-sweep` 以子树最大 mtime 判定后**删整棵树**，会把这个二进制一起删掉。

因此 catalog 行不写 `.cache/opencode`，改写 `.cache\opencode\node_modules` 与 `.cache\opencode\packages` 两个可再生子目录。这条判据写进 `cleanup-standards.md`：**目标目录内含正在运行的二进制时，[禁止] 用整树机制，必须下沉到可再生子目录或交给 `app-reclaim`。**

### D8 命令面模板不写作用域，由各 SKILL.md 定义

`cli/templates/command.md` 第 7 行的「只处理当前 worktree / 当前项目，不跨项目操作」是对所有 skill 的统一硬编码，对 `and-machine-manage`（远程机器）与 `and-localenv-govern`（本机跨项目）都错。

改为：模板只保留「严格按该 skill 定义的工作流执行；若 skill 缺位，说明原因并停止，不臆断执行」。作用域交给 `SKILL.md`——它本来就是边界的权威面。

### D9 建议箱裁决出口：`observing` → `promoted` / `dismissed`

现状 `suggestions.json` 的 `unknown-large` 只有 `observing`，无出口，同一批大户永远挂着。

新增两个状态：`promoted`（已转成 catalog 行或机器声明，附指针）与 `dismissed`（人工判定保留，附理由与复核日期）。裁决 [必须] 人工触发，agent [禁止] 自行把 `observing` 改成 `dismissed`——这与「建议箱永不参与执行」是同一条地板。

### D10 数据库访问器按序探测，不把 sqlite 绑成核心依赖

`opencode` 适配器要读 / 写 `~/.local/share/opencode/opencode.db`，而 PowerShell 收件箱没有 sqlite 驱动。核心路径机制仍保持「收件箱组件、零外部依赖」；sqlite 访问器只由 `app` 域按需探测：

```
探测顺序：sqlite3（PATH） → node:sqlite（node ≥22.5 内置） → bun:sqlite
全缺 → 该 app 行记 failed（原因：无 sqlite 访问器），不影响路径机制与其他条目
```

- 不做「先装一个 sqlite」：把 DB 驱动变成核心依赖会让整机清理在缺 node / bun 的机器上失效，代价过大。
- 探测结果进产物 `result.json`（`sqlite.accessor`），可复核。
- 只读勘探 [必须] 以只读方式打开（`sqlite3 -readonly` / `node:sqlite` 的 `readOnly`），写动作设 busy timeout，超时记 `skipped`，不停服务、不重试。

判据：依赖要按**能力**声明，不按**实现**声明——路径能力零依赖，DB 能力依赖一个可替换的访问器。

## Risks / Trade-offs

| 风险 | 缓解 |
|---|---|
| `opencode.db` 被服务占用，写事务拿不到锁 | 只读探测用 `-readonly`；写动作设 busy timeout，超时则该动作记 `skipped` 并继续，不重试、不停服务 |
| 斜杠归一化误合并（两个不同目录被归一成同一个） | 归一化只在 `(project_id, lower(replace(dir,'/','\'))` 同等时去重，**不跨 project_id**；`D:/x` 与 `D:\x` 在 Windows 上必然同路径，跨 project 才可能误判 |
| `reclaim-orphan-sessions` 一次性处理 449 条 | 默认只出候选；`apply` 需显式档位，且回滚脚本一次写入全部 449 个 id |
| `drop-empty-worktrees` 误删有内容的目录 | 前置硬条件「无 `.git`」+ 报告中列出条目数 + 报告列出被删路径；条目数非 0 时拒绝执行 |
| 新增 `tests/app.test.ps1` 与既有 10 份测试共享 `_testlib.ps1`，临时目录前缀变化互相影响 | 复用 `_testlib.ps1` 的 `New-TestTempPath`，不新造临时目录策略 |
| `bun` / `poetry` 官方清理命令与既有判据冲突或不可用 | `bun pm cache rm` 实测跟随 `BUN_INSTALL_CACHE_DIR` 漂移、且越界清 `bunx`，与「拒绝 `pip cache purge`」是同一条判据 → 定 `age-sweep`；`poetry` 未安装 → 也不写 `official-cmd`。两条均按年龄门判定 |
| 命令面模板一改，全部 skill 的命令文件同时变更 | 变更内容是删一句作用域声明，语义只会更宽松不会更严；`docs-consistency` 测试同步断言模板不含该句 |

## Migration Plan

1. 依赖 `rename-host-govern-to-localenv` 已合入（目录已叫 `and-localenv-govern`）。
2. 先扩声明层（域 / 机制 / 去重键 / 校验），再落适配器，最后补 catalog 行——顺序反了会出现「catalog 有 app 行但校验拒收」的中间态。
3. `profile = report-only` 先跑一轮，人工核对候选集与证据，再进 `apply`。
4. 首次 `apply` 只开 `dedupe-worktree-registry`（风险最低、纯注册表行变更），确认回滚脚本可用后再开其余动作。

**回滚**：代码侧 `git revert`；数据侧逐动作回滚脚本（`dev-notes/host/<hostname>/rollback/`）；catalog 行删除即回到旧声明。

## Open Questions

无。`.local/share/opencode/bin`（918 MB）已实测：内容是 `kotlin-ls`（OpenCode 按需下载的 Kotlin language server），仍被 CLI 引用 → 不进 catalog。该目标属「应用托管的二进制」，按 D7 的判据应归 `app-reclaim` 而非路径行，留给后续适配器。
