# 环境治理报告模板（aind-env-tidy）

本模板是**环境治理报告结构的唯一权威**（`aind-env-tidy` 的 `references/governance-standards.md` 报告要求只定义规则，结构以本文件为准）。报告写入 `<master worktree>/dev-notes/governance/<YYYYmmdd-HHMMSS>/report.md`（时间戳子目录 + 固定文件名）。[必须] 报告**分两次写同一文件**：**总览节在动手前先落盘** → 固化/清理 → **结果节动手后补落**（保证「会话删除前总览已在盘上」）。

**受众面**（三面定义见 `norms/core/AGENTS-writing.md` §11.1）：**人读面** = 要点 / 总览 / 残区 / 图例（可自由重排）；**交接面** = `## 候选对象（未合并）` 与 `## 派生残留（无主）`（契约小节，供 `aind-feature-discard` 消费）；机器读面 = 无。交接面落点 [禁止] 随人读面重排而改动。

> 本报告只记录**环境看管**（游离态固化 / 清理 / 回收 / 环境回收）结果；合并、归档、M 链收口由 `aind-feature-admit` 产出的集成收口报告记录。

```markdown
# worktree 环境治理报告 <时间戳>

- 时间：<YYYY-mm-dd HH:MM:SS>
- 应用：<projectID（由宿主源链解析：opencode project 表 / dsh 会话首帧 identity.cwd）>
- 执行入口：<master worktree 目录>
- 数据面：<宿主与版本（opencode / dsh，不可得记 N/A）+ session_source + worktree_source；`git` 宿主 E3 记 N/A>
- 盘点范围（inventory_scope）：full / sessions（`sessions` = 会话面增量轮，非会话小节记「不适用」）
- 受众面：人读面 = 要点/总览/残区/图例；交接面 = 候选对象（未合并）+ 派生残留（无主）；机器读面 = 无
- 操作档（profile）：apply / report-only / apply（会话面增量）
- 环境看管规范版本：<references/governance-standards.md 版本>
- 会话闲置阈值：<session_idle_days> 天（取源：opencode `time_updated` / dsh `idle_source=file-mtime`）

## 要点（先看这里）

- 需要你处理：<N> 项 — <一句话摘要；无则「无」>
- 本轮动作：固化 <a> / 清理 <b> / 回收 <c>（含纯会话 <d>）
- 未完成 / 异常：<无 / 摘要>

<示例：「需要你处理：1 项——W2 有 1 个未合并对象待废弃；本轮动作：固化 2 / 清理 1 / 回收 0（含纯会话 0）；无异常」>

## 总览（一行一会话）

> 行键＝会话（见「图例」短把手）。master 会话（N:1）默认折叠为一行 `master 会话 ×N`，明细见「会话明细」。

| 会话 | worktree | branch | changes | 状态 | 处置 |
|------|----------|--------|---------|------|------|
| <ses_… 「title」 / `master 会话 ×N`> | <M / W# / -> | <branch / -> | <[change:状态] / -> | <活跃/闲置/- > | <游离固化/清理/回收/保留/卡死/待合并> |

## 残区（无会话对象）

> 不属于任何会话的 worktree / branch / 残留目录（会话已回收或从未有会话）。

| 对象类型 | 对象 | worktree | branch | 说明 |
|----------|------|----------|--------|------|
| <worktree / branch / 残目录> | <短把手 / 分支名> | <W# / -> | <branch / -> | <无会话残留 / 会话已回收> |

## 候选对象（未合并）

> **契约小节**（`aind-feature-discard` 候选来源）：所有**未合并 master** 的对象。[禁止] 随人读层重排改名或改列语义。

| 对象 | 类型 | change | 未合并原因 |
|------|------|--------|-----------|
| <短把手 / 分支名 / ses_…> | <worktree / branch / session> | <change / -> | <待合并 / 归 aind-feature-qualify 固化 / ...> |

## 派生残留（无主）

> **契约小节**（`aind-feature-discard` 第二候选来源）：集群侧对账发现的、归属分支**已合并或消亡**的派生对象（ns / 镜像 tag）。[禁止] 随人读层重排改名或改列语义。与「应用制品 / 缓存占用」节分工：本节由 **ns 归属标注 × 分支台账**驱动（判归属），后者由 **registry 占用画像**驱动（析容量）。

| 对象 | 归属分支 | 判定依据 | 丢失清单摘要 |
|------|----------|----------|--------------|
| <ns / 镜像 tag> | <标注 `*-ns-owner` 的分支名 / -> | <已合并 / 分支消亡 / 未归类（保留标注）> | <PVC、helm release、pod 数 / -> |

## 已合并载体残留（无主）

> **契约小节**（`aind-feature-discard` **乙档**候选来源）：主回收（`aind-feature-admit` 生命终点）之后仍残留的**已合并 git 对象**——远端 `feature` 分支、目标机工作树、未删净的本地工作树 / 分支。[禁止] 随人读层重排改名或改列语义。逐条 [必须] 带**尖端 SHA**（远端删除不可回滚，SHA 是索引）。

| 对象 | 类型 | 尖端 SHA | 未收敛项（附「可由 git 还原」判据结论） |
|------|------|----------|------------------------------------------|
| <分支名 / 工作树路径> | <remote-branch / target-worktree / local-worktree / local-branch> | <40 位 SHA> | <目标机 git 拒绝（脏且不可还原）/ 主回收未执行 / 记录未消失 / ...> |

- **已合并载体残留（无主）**：**契约小节**——主回收后仍残留的已合并 git 对象（远端 `feature` 分支 / 目标机工作树 / 本地工作树 / 分支）；逐条带**尖端 SHA**，由 `aind-feature-discard` **乙档**批量授权回收，本 skill 只读枚举、[禁止] 自动删。
- **执行入口（部署基准 `master`）不在本表**：其处置固定为 `keep`，只允许在「总览 / 图例」记名；本小节收到该对象即视为报告缺陷（判据见 `./norms/flow/governance-standards.md`）——不是「保留并标注」，而是根本不成行（F-86）。**按授权单元立目**（F-87）：同一单元内「工作树 + 其 checkout 的分支 ref」列在一起（ref 标 `orphan-after-removal`），一次授权覆盖单元全部成员；C 表按单元落行并以 `members[]` 逐项投影，[禁止] 把 ref 拆成独立候选等下一轮。

## 目标机分支残留（无主）

> **契约小节**（`aind-feature-discard` 候选来源）：目标机 bare 仓（`~/.aindops/repos/<project>.git`）中**无工作树承载**的分支 ref——已合并孤儿与未合并孤儿两类（被工作树占用的分支不进本节，见「残区」）。数据面 = 盘点 JSON 的 `target_branches`，三类由 `worktree_attached` / `merged_to_master` 二元组投影。[禁止] 随人读层重排改名或改列语义。逐条 [必须] 带**尖端 SHA**。

| 对象（分支名） | 类型 | 尖端 SHA | 未收敛项 |
|---|---|---|---|
| <分支名> | <orphan-merged / orphan-unmerged> | <40 位 SHA> | <主回收未执行 / 盘点面此前未覆盖 / ...> |

- **目标机分支残留（无主）**：**契约小节**——目标机 bare 仓里无工作树承载的分支 ref；`target_branches_source ∈ observed / unobserved:<原因>`，未观测（`target_branches: null`）时本节记「**未观测（原因）**」，[禁止] 以「空集」代替未观测；空集也 [必须] 落行。**候选 ≠ 授权**：删除仍按 `../../aind-feature-discard/references/discard-standards.md` 的授权与复验执行。

## 已归档会话（可删候选）

> **契约小节**（`aind-env-tidy` / `aind-feature-discard` 共同候选来源 · **批清单 + 一次授权**，含未入 git 内容降逐对象）：宿主归档面（`archivedSessionIds`）命中且会话目录仍存在的会话——已归档 ≠ 已删除，目录仍占盘。数据面 = 盘点 JSON 的 `archived_sessions`。[禁止] 随人读层重排改名或改列语义。

| 会话 | 标题 | 目录 | 大小 | 闲置天数 |
|---|---|---|---|---|
| <会话 id> | <title / -> | <目录> | <MB> | <天数> |

- **已归档会话（可删候选）**：**契约小节**——「可删候选」[禁止] 读作授权：删除由 `aind-env-tidy`（tidy 轮）或 `aind-feature-discard`（存量兜底）经 `delete_session` 执行（前置：已归档 + 代码工作已入 git + `dry_run` 预览），[必须] 批清单 + 一次授权，含未入 git 内容降逐对象授权并展示丢失清单；`archived_sessions_source ∈ observed / unobserved:<原因>`；空集也 [必须] 落行。**子会话随父**（归档态继承 / 删除随父级联），不单列本节；其处置只在 C 表与「会话回收」结果节（保留 / 已归档（继承）/ `blocked-host`）。

## 幽灵会话（工作树已不在磁盘）

> **契约小节**（`aind-feature-discard` / `aind-env-tidy` 共同候选来源之一 · **候选 ≠ 授权**）：宿主投影仍记录、但工作树已不在磁盘或不在 git 注册的会话。数据面 = 盘点 JSON 的 `ghost_sessions`（`ghost_kind` 四态：`worktree-missing` / `worktree-unregistered` / `both`）。[禁止] 随人读层重排改名或改列语义。

| 会话 | 标题 | 宿主工作树 | 分支 | 会话目录 | 磁盘 | git 注册 | 闲置天数 | 处置 |
|---|---|---|---|---|---|---|---|---|
| <会话 id> | <title / -> | <宿主工作树> | <分支 / -> | <有 / 无> | <在 / 不在> | <已注册 / 未注册> | <天数 / -> | <交 discard / 保留 / 待人工确认> |

- **幽灵会话（工作树已不在磁盘）**：**契约小节**——`ghost_sessions_source ∈ observed / partial:<原因> / unobserved:<原因>`；未观测（`ghost_sessions: null`）时本节记「**未观测（原因）**」，[禁止] 以「空集」代替未观测；空集也 [必须] 落行。归档前置 = `session_dir_present=true`；`false` 记 `blocked-host` 交 `aind-feature-discard`，本 skill 不实删。**候选 ≠ 授权**：删除仍按 `../../aind-feature-discard/references/discard-standards.md` 的授权与复验执行。

## 目标机游离工作树（detached / 非工作树目录）

> **契约小节**（`aind-feature-discard` 候选来源之一）：目标机 `~/.aindops/worktrees/<project>/` 下**未被当前分支面覆盖**的工作树——`detached` 树（无分支承载）与**非注册目录**（不在 `git worktree list` 注册表中）。数据面 = 盘点 JSON 的 `target_worktrees`（`detached` / `registered` 两维投影）。[禁止] 随人读层重排改名或改列语义。

| 路径 | 形态 | HEAD | dirty | 判定 |
|---|---|---|---|---|
| <路径> | <detached / 非注册目录> | <短 SHA / -> | <件数 / -> | <已合并 / 未合并 / 未判定（附因）> |

- **目标机游离工作树**：**契约小节**——`target_worktrees_source ∈ observed / unobserved:<原因>`；未观测（`target_worktrees: null`）时本节记「**未观测（原因）**」，[禁止] 以「空集」代替未观测；空集也 [必须] 落行。`ls` 子面不可得时「非注册目录」记 `未观测（ls 不可得）`。**候选 ≠ 授权**：删除仍按 `../../aind-feature-discard/references/discard-standards.md` 的授权与复验执行。

## stash 残留

> **契约小节**（`aind-feature-discard` 甲档候选来源 · **需逐对象授权**）：`git stash` 堆栈里长期未对账的保全条目。数据面 = 盘点 JSON 的 `stashes`（**双源**：本地 master 树 + 目标机 bare 仓，按 `machine` 分列）；「可还原」按 `../../_shared/references/safety-redlines.md` §三 判据机械投影（改动件是否在**排除 `refs/stash`** 的可达对象集内）。[禁止] 随人读层重排改名或改列语义。

| 机器 | ref | 提交 | 改动文件面 | 可还原 |
|---|---|---|---|---|
| <machine / local> | <stash@{n}> | <40 位 SHA / -> | <n> 文件（<主题>） | <是 / 否（附因）/ 未判定> |

- **stash 残留**：**契约小节**——`stashes_source` 为对象 `{local, target}`，逐值 ∈ `git` / `observed` / `unobserved:<原因>`，两侧均未观测置 `null`（[禁止] 空集冒充）；可还原 = 全部改动件在**排除 `refs/stash`** 的可达对象集内；不可还原 [必须] 附因并列入丢失清单，删除 [必须] 逐对象授权；空集也 [必须] 落行。本节行 [必须] 可投影为 C 行（`object_type=stash`、`identity_value=<machine>:stash@{<n>}`、`<machine>` 取盘点行的 `machine` 字段），报告为只读投影（[禁止] 手写第二份）。

## 生命周期对象清单

> **C 表**（唯一运行清单；权威 = `../../_shared/references/lifecycle-object-contract.md` §四）：tidy / discard 只读本轮 C 实例行；`audit` / `delete` 动作结果回写对应行的 `state`。`object_type` / `last_action` / `next_action` [必须] 引用契约 A / B 表。**一行一对象**：host 对象 `identity_value` 单值、[禁止] `×N` 聚合；`child-session` 行 [必须] 带 `parent_object_id`（父行同表）；本节以治理轮 `dev-notes/governance/<YYYYmmdd-HHMMSS>/lifecycle.json`（`scope=governance`）为源，报告为只读投影（[禁止] 手写第二份）。

| object_id | object_type | identity_value | parent_object_id | lifetime | owner | stage | state | last_action | next_action | evidence | blocked | skip_reason | skip_authority |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| <短 id> | <A 表 object_type> | <identity> | <父对象 id / null> | <ephemeral / durable / released> | <repo / host / machine> | <tidy / discard> | <C 状态闭集> | <B 表 action> | <B 表 action / -> | <路径 / 输出指针> | <null / blocked-host 等> | <null / 原因> | <null / plan / gate / human / policy> |

## 体积预算（测量 · 软监控）

- **体积预算**：测量器 `../../_shared/scripts/volume_report.py <仓库根>`（判据 `agents-defaults.yaml` `volume` 段 + `raw-evidence-contract.md`；软监控不阻断）。四分项结果逐项引用测量 JSON 原值，超线（`over: true`）[禁止] 静默——经台账写通道登记观察项；[禁止] 以历史重写冒充瘦身（红线判据 `governance-standards.md` §四）。

| 分项 | 字节 | 件数 | 预算字节 | over | 30天净增(行) |
|---|---|---|---|---|---|
| runs | <原值> | <原值> | <原值> | <true / false> | <原值> |
| raw_manifest | <原值> | <原值> | <原值> | <true / false> | <原值> |
| events | <原值> | <原值> | <原值> | <true / false> | <原值> |
| archive | <原值> | <原值> | <原值> | <true / false> | <原值> |

## 动作结果（证据）

### 游离态固化（无条件）

| 目录 | 分支 | 提交 hash | 合并 master 同步 | 推送 |
|------|------|-----------|------------------|------|
| <W# / dir> | feature/<名> | <hash> | 成功 / 未合并(原因) | 成功 / 失败(原因) |

- 仅游离态（detached）worktree 固化；feature 态固化归 `aind-feature-qualify`，本 skill 不执行。

### 清理（代码终端态：已合并+干净+非 in-progress）

| 对象类型 | 标识 | 结果 |
|----------|------|------|
| worktree | <W# / dir> | 已删除 / 删除被拒(原因) |
| branch | <name> | 已删除 / 跳过(无分支) |
| session | <ses_… / <UUID>> | 已归档（cleanup=…）/ 已删除 / 保留(活跃) / 保留（宿主拒绝）/ 通道不可用 |

### 环境回收（目标机分支派生对象）

| 对象 | 分支 | 目标机工作树 | ns | 镜像 tag |
|------|-----------|-------------|----|---------|
| <W#/dir>/<branch> | <分支> | 已移除 / 跳过(原因) | 已回收 / 跳过(原因) | 已清 / 跳过(原因) |

- **目标机工作树**归 skill（`git worktree remove`）；**ns + 镜像 tag** 归入口 `recycle --env <活跃环境> --branch <分支>`（幂等）。**主回收在 `aind-feature-admit` 合并该分支时执行**；本 skill **只读枚举 + 出清单**，残留交 `aind-feature-discard`（乙 / 丙档），[禁止] 自行删除。未声明部署入口 → 跳过并记原因。

### 应用制品 / 缓存占用（建议清理 · 人工确认）

| 命名空间 / 仓库 | tag 数 | 占用 | 活跃分支引用 | 建议 |
|-----------------|-------|------|-------------|------|
| <namespace> | <n> | <size> | <n> / - | 清理 / 保留（原因） |

- 依据：机器岗提供的 registry 占用画像（线下）+ 本 skill 自身分支台账。
- [必须] 本 skill **不自动删**；人工从本报告确认后，经入口 `prune` 执行。

### 回收（会话闲置, recycle：回收沙箱会话, 保留分支）

| 对象 | 沙箱 | 会话 | 分支(保留) |
|------|------|------|-----------|
| <W# / dir> | 已删除 | 已归档（dsh）/ 已删除（opencode） | <branch> 待合并（交 aind-feature-admit） |

### 纯会话回收（master/游离会话, 仅删会话）

| 类别 | 会话 | 闲置 | 结果 |
|------|------|------|------|
| master 会话 / 游离会话 | <ses_… / <UUID>> | <天数> | 已删除（opencode）/ 已归档（dsh）/ 保留（活跃 / 宿主拒绝）/ 通道不可用 |

### 会话明细（master 会话展开）

| 会话 | 状态 | 闲置 | 处置 |
|------|------|------|------|
| <ses_… 「title」> | 活跃/闲置 | <天数> | keep / recycle（dsh 归档） |

### 保留

| 对象 | 原因 |
|------|------|
| <W#/branch> | 活跃会话 / 非 feature 分支 / change in-progress / **feature 态脏（归 aind-feature-qualify）** |

### 卡死

| 对象 | 原因 | 建议 |
|------|------|------|
| <W# / dir> | 删脏被拒 / 冲突态 | 人工介入 |

### 异常

| 停止点 | 原因 |
|--------|------|
| <门禁/盘点/固化/清理/报告> | <git 失败 / 标准缺失 / 显式中断> |

### 声明落点之外的游离物（物主清理 · 验收）

| 对象 | 位置 | 规模 | owner | 动作 | 验收判据 | 上轮状态 |
|------|------|------|-------|------|----------|----------|
| <name> | <home 根 / 一次性域 / 其他> | <size> | 入口 / 人 / 未归类 | <入口 prune / 人处置 / 保留待归类> | <该路径不再出现在下轮该节 / 人判保留> | 首次 / 已处置 / 保留（原因） |

- 依据：目标机只读盘点（`ls` / `du`）+ owner 三分；**本 skill [禁止] 自行删除**，清理归物主（入口 `prune` 或人）。
- 本地执行侧：树根 / 源码树下的**未跟踪散落件**（不在 `temp/` 与受管面）按 `norms/core/AGENTS-project.md` §5.2 判「违规落点」，同样入本表只读清单；本 skill [禁止] 删除。
- 验收：下一轮报告该条状态 [必须] 前进（`已处置` 或 `保留（人判）`），[禁止] 连续两轮同值且无原因。

## 结果

- **本轮结论**：<一句话结论（固化 / 清理 / 回收 的落定状态）>
- **处置计数**：固化 <N> / 清理 <N> / 回收 <N> / 保留 <N> / 卡死 <N>
- **遗留项**：<下轮处理 / 需人工介入 / 无>

## 图例

- 短把手：M = <master worktree 完整路径>；W1 = <完整路径>；W2 = <完整路径> …
- 会话：ses_… ←→ title
```

## 填写规则

- **要点**：结论先行，3 条以内；「需要你处理」优先列需人工介入项（未合并待废弃 / 语义冲突 / 异常）；短句一句一断言（密度对齐骨架内示例句，[禁止] 照抄示例内容）。
- **总览**：一行一会话（**会话为锚**）；`ses_…` 与 title 成对；master 会话（N:1）默认折叠为 `master 会话 ×N` 一行，明细见「会话明细」；迭代 worktree 与会话近 1:1。
- **残区**：只列**无会话对象**（worktree / branch / 残留目录），不并入总览。
- **候选对象（未合并）**：**契约小节**——`aind-feature-discard` 的候选来源；列所有**未合并 master** 的对象。[禁止] 改名或改列语义。
- **派生残留（无主）**：**契约小节**——集群侧对账产物；判主只读（归属标注优先、ns 前缀兜底），未归类对象**保守保留**并在「判定依据」列标注；回收一律交 `aind-feature-discard` 经入口 `recycle --ns --branch` 执行，本 skill **不自动删**；观测不可达（未声明 / 未就绪 / 无运行时）时本节记「**未观测（原因）**」并同步「要点·需要你处理」，[禁止] 记「不适用」。
- **目标机分支残留（无主）**：**契约小节**——数据面 = 盘点 JSON 的 `target_branches`（三类由 `worktree_attached` / `merged_to_master` 二元组投影，被工作树占用的分支不进本节）；`target_branches_source ∈ observed / unobserved:<原因>`，未观测记「**未观测（原因）**」、[禁止] 记「空集」；空集也 [必须] 落行；**候选 ≠ 授权**，删除纪律指向 `../../aind-feature-discard/references/discard-standards.md`。
- **已归档会话（可删候选）**：**契约小节**——数据面 = 盘点 JSON 的 `archived_sessions`；「可删候选」[禁止] 读作授权，删除前置（已归档 + 代码工作已入 git）与 `dry_run` 预览见 `../../aind-feature-discard/references/discard-standards.md` §四；空集也 [必须] 落行。
- **幽灵会话（工作树已不在磁盘）**：**契约小节**——数据面 = 盘点 JSON 的 `ghost_sessions`；`ghost_sessions_source ∈ observed / partial:<原因> / unobserved:<原因>`，未观测记「**未观测（原因）**」、[禁止] 记「空集」；归档前置 = `session_dir_present=true`，否则记 `blocked-host` 交 `aind-feature-discard`；空集也 [必须] 落行。
- **stash 残留**：**契约小节**——数据面 = 盘点 JSON 的 `stashes`；「可还原」判据指针 `../../_shared/references/safety-redlines.md` §三，不可还原 [必须] 附因；空集也 [必须] 落行。
- **动作结果**：各小节按动作逐对象填写（证据）；`git branch -d` 失败 → 记「异常」。
- **结果**：动手后补落；结论一句 + 处置计数 + 遗留项。结果节非空是完成前置（判据 `../../references/report-contract.md` §五），写完 [必须] 以 `check_report_schema.py --type governance --report <本报告>` 复核。
- **会话面增量轮**：`inventory_scope=sessions` 时，非会话小节逐节记「不适用（会话面增量：本轮未扫描 / 未观测）」，[禁止] 留空或写全量结论；`## 会话回收` 与 C 表照常填。
- **应用制品 / 缓存占用**：机器岗占用画像（线下）与本 skill 分支台账合并分析、给出建议；[必须] 人工确认后才经入口 `prune` 清理，本 skill 不自动删。
- **短把手**：`M` = master；`W1/W2…` = 迭代 worktree；完整路径**只在「图例」出现一次**；图例**随每份报告自带**（快照自洽），不复用跨报告编号。
- **取值枚举**（权威在 `../../references/inventory-contract.md`，此处只列报告可见值）：`worktree_source` ∈ `db` / `api` / `cli` / `git`；`idle_source` ∈ `file-mtime` / `table` / `unknown`；`session_source` ∈ `db` / `dsh` / 降级值；宿主能力缺失记 `N/A（<宿主> 不支持 <能力>）`。DSH 会话：有 `archive_session` 工具 → `已归档（cleanup=…）`；无工具 → `通道不可用` 并引导人工；宿主拒绝（仍有运行中工作）→ `保留（宿主拒绝）`。[禁止] 直接删 `~/.dsh/sessions` 文件；`worktree_source=git` 时 E3 / 注册表对账记 `N/A`。
- **报告 [必须] 独立于被删除的会话存在**；**总览节在动手（含删会话）前先落盘**，结果节动手后补落。

## 版本记录

- 2026-12-09：新增 `## 结果` 节（动作结果之后、图例之前）；schema 重写为交接契约（必填 6 节 + 可选长尾节 + 三表对齐本骨架）（change align-governance-report-shape）。

- 2026-12-06：新增「幽灵会话（工作树已不在磁盘）」契约小节（位置在「已归档会话（可删候选）」之后、「目标机游离工作树」之前；数据面 `ghost_sessions` / `ghost_sessions_source`；change fix-worktree-session-attribution）。

- 2026-12-06：新增头部 `盘点范围（inventory_scope）` 行与「apply（会话面增量）」操作档取值、非会话小节「不适用」写法（change `add-session-reclaim-trigger` / D-19）。
- 2026-11-20：新增「体积预算（测量 · 软监控）」节（`## 动作结果` 之前；四分项 + 超线登记判据；change repo-volume-budget）。

- 2026-11-16：动作结果节增「声明落点之外的游离物（物主清理 · 验收）」（只读清单升级为动作 + 验收 + 下轮复核）。

- 2026-09-28：初版
- 2026-09-29：master 工作区提交（M 链小节）
- 2026-09-30：change 归档小节
- 2026-10-03：合并小节 / 未合并（原因）
- 2026-10-04：职责收窄（移出归档/合并/M 链小节，改为「待合并（交 aind-feature-admit）」；固化限定游离态）
- 2026-10-06：迁入 `_shared/templates/`（报告结构唯一权威），补「环境回收（派生 ns）」小节
- 2026-10-08：环境回收节改 `recycle`（目标机分支派生三对象：目标机工作树 / ns / 镜像 tag）
- 2026-10-09：新增「应用制品 / 缓存占用（建议清理 · 人工确认）」节（机器画像 + 分支台账，经入口 `prune`，人工确认）
- 2026-10-09：双面重构（要点 + 会话锚总览 + 残区 + 图例；契约小节 `## 候选对象（未合并）`；短把手/图例约定）
- 2026-10-24：新增契约小节 `## 派生残留（无主）`（集群侧对账，`aind-feature-discard` 第二候选来源；「未观测」三态）
- 2026-11-08：受众三面声明（人读面 / 交接面 / 机器读面落点，见 `norms/core/AGENTS-writing.md` §11.1）+ 要点示范句（密度基准，[禁止] 照抄）
- 2026-11-08：落盘路径随 dev-notes 动作分类学改版——`governance/<YYYYmmdd-HHMMSS>.md` 平文件 → `governance/<YYYYmmdd-HHMMSS>/report.md` 时间戳子目录 + 固定文件名（对齐文档规范顶层动作分类学）
- 2026-11-16：DSH 会话经宿主 `archive_session` 工具归档；会话结果取值换代（`已归档（cleanup=…）` / `保留（宿主拒绝）` / `通道不可用`），删除仅 discard 经授权（`delete_session`）
- 2026-11-14：DSH 宿主口径同步——头部「应用」补宿主源链解析、「会话闲置阈值」补取源（opencode `time_updated` / dsh `idle_source=file-mtime`）、新增「数据面」行（宿主版本 / `session_source` / `worktree_source` / E3 N/A）；会话结果列补 DSH `N/A（dsh 不支持 会话删除）`；填写规则补取值枚举与 DSH 记因
- 2026-11-16：新增三个交接面契约小节——「目标机分支残留（无主）」（`target_branches` 三类投影）、「已归档会话（可删候选）」（`archived_sessions`）、「stash 残留」（`stashes`）；位置固定在「已合并载体残留（无主）」之后、「生命周期对象清单」之前；只增不改，既有三小节的名称 / 列语义 / 位置不动
