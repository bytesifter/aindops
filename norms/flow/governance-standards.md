# 环境看管标准（流程层正文）
> 类型：**标准**

本文档是环境看管与只读巡检的**流程层正文唯一权威**：定义项目级**本地环境看管 + 游离态固化**的判定规则。本文件随 skill 分发（位于 `skills/aind-env-tidy/references/`）；规范语义依赖 AINDops 规范体系（根相对引用），本文件只写编排。

> 引用基准：AINDops 仓库根（`norms/...` 按仓库根解析）。

**边界**：本 skill 只做本地环境看管（盘点 / 清理 / 回收 / 报告）、**游离态固化**与应用制品 / 缓存占用分析（经入口清理）；feature 态固化归 `aind-feature-qualify`，feature→master 合并、master 收口提交（M 链）、变更归档归 `aind-feature-admit`，**基础镜像预热归 `aind-feature-qualify` / `aind-feature-admit`**。[禁止] 在本文件定义 feature 态固化、合并规则或预热规则。

## 一、定位与加载

- 归属：skill 内部参考文件（随 `aind-env-tidy` skill 分发）
- 执行入口：**master worktree**（非 master 会话拒绝）
- 操作对象：项目全部本地工作树 / feature 分支 / 会话（含游离态，`git -C <目录>` 定向）+ 目标机应用制品 / 缓存（经入口）
- 加载条件：执行 `aind-env-tidy` 时加载
- 边界：本文件只收环境看管约定

## 二、双信号模型

[必须] 处置判定以双信号驱动；判定机制（会话活跃计算、处置分类、git 判定命令）的权威实现与契约见 `./skills/_shared/references/classify-contract.md`（本文件不复述实现细节）：

1. **代码对象**（分支/worktree）由 **git 状态**驱动：分支已合并 master + 工作区干净 = 代码终端态，直接清理，[禁止] 因会话未闲置而推迟代码对象清理。
2. **会话对象**由**会话闲置时间**驱动：会话闲置天数按**宿主源链**换算——opencode 取 `time_updated`，dsh 取会话文件 `session.v4.jsonl.zstd` 的 mtime（`idle_source=file-mtime`，[禁止] 用目录 mtime），距今超过 `session_idle_days`（默认来自 aind-env-tidy skill（可经项目 `<声明面根>/aindops.yaml` 覆盖））视为过期。会话对话内容对 git 不可见，闲置时间是其「没有新内容」的代理信号；两宿主口径同一天数轴，可比性由 `idle_source` 记因。

[必须] **数据面三态先于处置**：盘点 `data_plane`（`changes` / `sessions` / `attribution`，三态 `ok` / `degraded:<reason>` / `unobserved:<reason>`；字段语义唯一权威 `./skills/_shared/references/inventory-contract.md`，依赖矩阵唯一权威 `./skills/_shared/references/classify-contract.md`「数据面三态与拒判」）任一非 `ok` 时，依赖该源的处置 [禁止] 出清理结论——引擎已降为 `keep` + `undecidable=true`；报告 [必须] 如实记「未可判 + 原因」，[禁止] 把退化读成「空集是事实」。

## 三、游离态固化（本 skill 拥有的固化）

[必须] 对**其他会话 / 无会话的游离态**（`detached`，无 checkout 分支）有未提交工作或未入主干提交的对象执行固化链：提交未提交工作 → 落分支（`git -C <目录> switch -c feature/<候选名>`）→ 合并 master→feature 同步 → 推送远端。**当前会话所在的游离态不在此列**（归 `aind-feature-qualify`，见本 §末段）。

[必须] 游离态视为 feature 分支的前置状态（opencode 先建 HEAD 型 worktree，分支是固化产物），落分支是核心动作；但落分支的归属按**会话**切——当前会话的游离态由 `aind-feature-qualify` 落分支，本 skill 只对其他会话 / 无会话的游离态落分支（归属按会话切：当前会话见 `./skills/aind-feature-qualify/SKILL.md` 的「安全红线」段，其他 / 无会话见消费方 skill 的 `SKILL.md`「安全红线」段）。

[必须] 固化操作通过 `git -C <目录>` 定向执行，[禁止] 依赖 shell 当前工作目录执行任何 git 命令。

[推荐] commit message 基于关联会话内容主题化总结（一句话）；不满意可 `git commit --amend`。

[禁止] 本 skill 对 **feature 态**（有 checkout 分支）或**当前会话所在的游离态**的 worktree 执行固化——两者固化均归 `aind-feature-qualify`。遇此类脏对象 [必须] 保留、报告（不删除、不落分支、不提交），报告显式给出「归 aind-feature-qualify 固化」指引。

## 四、清理审计与兜底（代码对象 / host 对象）

[必须] **环境层适用性先读声明**：`<声明面根>/aindops.yaml` 的 `env`——`skip` → 无环境层：派生对象（ns / 镜像 tag）回收审计记「**不适用（已声明 skip）**」；`auto`（缺省）→ 按本节执行。

[必须] 回收的**对象归属 / 可删性判据 / 四态账**的唯一权威见 `./skills/_shared/references/reclaim-contract.md`；本 skill 只做**只读枚举与清单输出**，[禁止] 复述契约正文，[禁止] 在本 skill 内执行代码对象删除（由 `aind-feature-admit` 主回收、`aind-feature-discard` 兜底）。

[必须] **代码对象的删除一律不属本 skill**：本地工作树 / 分支、目标机工作树、`ns` / 镜像 tag 的**主回收**归 `aind-feature-admit`（分支生命终点，见其 `references/integration-standards.md` §四），**漏项与存量**归 `aind-feature-discard`（甲 / 乙 / 丙档）。本 skill 只做**审计 + 出清单**，[禁止] 在本 skill 内执行任何代码对象删除（含 `DELETE /api/worktree`、`git worktree remove`、`git branch -d` / `-D`、入口 `recycle`）。

[必须] **审计（只读）**：对「分支已合并 master + 工作区干净 + change 非 in-progress（或孤儿已合并）」的代码对象，[必须] 核查四项终态——① 本地工作树是否仍被 git 注册 / 目录是否仍在 ② 本地分支是否仍存在 ③ 目标机工作树（`ssh` 只读 `git worktree list` 求差得孤儿）④ 宿主工作树记录是否已消失（**仅 `worktree_source=db` 时校验**，opencode 走 `GET /api/worktree`；`worktree_source=git`（如 dsh）宿主无注册表 → 该项记 `N/A`）。任一未收敛 → [必须] 记入报告稳定小节 `## 已合并载体残留（无主）`（结构见 `./skills/_shared/templates/governance-report.md`），逐条带**尖端 SHA** / 目录 / 分支名 / 未收敛项，交 `aind-feature-discard` **乙档**批量回收。git 状态足以判定终端态，[禁止] 因会话未闲置推迟。宿主能力与记因取值见 `./skills/_shared/references/inventory-contract.md` 的能力登记表。

[必须] **执行入口不参与候选**：checkout 在 `master` 的工作树（部署基准，`is_master=true`）**不参与任何候选 / 残留小节**——不是「保留并标注」，而是**不成行**；报告只允许在总览或图例中以「部署基准」记名，其处置固定为 `keep`。报告任一候选小节出现该对象即视为报告缺陷，人与 `aind-feature-discard` 均 [禁止] 把它当候选处理。

[必须] **孤儿记录对账**：对盘点产出的 `orphan_records`（宿主注册表记录在、`git_worktrees` 无），[必须] 按 `./skills/_shared/worktree_classify.py` 的判据处置——目录空且**非活跃 / 当前会话落点** → 记为可处置（`disposal=purge`）；被活跃 / 当前会话落点引用或目录非空 → **保留**并在报告标注。[禁止] 臆断删除被引用或非空目录。对 `purge` 项 [必须] **执行空壳清理**：删除空目录（普通目录删除，非 git 动作；[禁止] `git worktree remove` / `--force`），并核验目录已消失。宿主记录在该目录不存在后由服务重启自动回收（`DELETE` 对 orphan 返回 `400 WorktreeError`、`refresh` 为空操作，见 `./skills/_shared/references/inventory-contract.md`），未重启时记「记录待回收」。`[禁止]` 清理非空目录。**`worktree_source=git`**（宿主无注册表，如 dsh）→ 无 `orphan_records`，本项记 `N/A（无注册表）`，[禁止] 以空表构造差集。

[必须] 游离态纯残留（干净 + HEAD 已入 master）在会话过期 / 无会话时 [必须] 记入 `## 已合并载体残留（无主）` 交 `aind-feature-discard` 乙档；会话仍活跃时保留沙箱（固化链见 §三）。

[必须] **目标机分支残留审计（只读枚举）**：枚举目标机 bare 仓（`~/.aindops/repos/<project>.git`）的分支 ref，按「被工作树占用 / 无工作树已合并孤儿 / 无工作树未合并孤儿」三类投影（三类由盘点字段二元组得出），后两类 [必须] 逐条带**尖端 SHA** 入报告 `## 目标机分支残留（无主）`。列语义与表格骨架的唯一权威 = `./skills/_shared/templates/governance-report.md`，字段结构与降级三态的唯一权威 = `./skills/_shared/references/inventory-contract.md`（`target_branches` / `target_branches_source`），本条 [禁止] 复述列语义。`target_branches: null`（未观测）→ 记「**未观测（原因）**」，[禁止] 以「空集」代替。本项 **候选 ≠ 授权**：删除归 `aind-feature-discard`（乙档批量 / 逐对象授权），本 skill [禁止] 删除目标机分支。

[必须] **已归档会话审计（只读枚举）**：枚举宿主归档面命中（`archivedSessionIds`）且会话目录仍在的对象（盘点字段 `archived_sessions`），入报告 `## 已归档会话（可删候选）`；「可删候选」**不构成授权**——删除 [必须] 经批清单 + 一次人工授权后由本 skill（tidy 轮）或 `aind-feature-discard`（存量兜底，同形态）执行，前置 = 已归档 + **代码工作已入 git** + `dry_run` 预览；含未入 git 内容者降逐对象授权（形态见 `./skills/_shared/references/reclaim-contract.md` §一，判据指针见 `./skills/aind-feature-discard/references/discard-standards.md` §四）。删除结果 [必须] 逐条落：会话 id / 代码工作已入 git 判定 / 授权标记 / `dry_run` 预览结果 / 四态；`blocked-host` 记原因并标注「已复查 N 轮」。`archived_sessions_source` 取值与未观测记法同上。

[必须] **stash 残留审计（只读枚举）**：枚举 `git stash` 堆栈（盘点字段 `stashes`），按 `./skills/_shared/references/safety-redlines.md` §三 判据机械投影「可还原」（改动件是否在可达对象集内），入报告 `## stash 残留`；不可还原 [必须] 附因并列入丢失清单。处置 **候选 ≠ 授权**：交 `aind-feature-discard` 甲档逐对象授权，本 skill [禁止] `git stash drop` / 写动作。

[必须] **集群侧派生残留对账（cluster → 台账反向枚举）**：派生规则变更后旧名不可由分支台账推出（`./norms/flow/AGENTS-deploy.md` §四 造态政策），ns 残留 [必须] 自集群侧反向对账——经 ssh 目标机**只读**执行 `kubectl get ns -o json`（只读直连依据 `./skills/_shared/references/safety-redlines.md` §二 测试验证类只读条款），按归属标注（`<项目>-ns-owner`，入口部署时写）优先、ns 前缀（`deploy/project.yaml` 项目身份）兜底圈定本项目 ns，与**分支台账**判主：① 归属分支活且未合并 → 有主保留；② 已合并或分支消亡 → **派生残留**，入报告稳定小节 `## 派生残留（无主）`，交 `aind-feature-discard` **丙档**（经入口 `recycle --ns --branch` 执行）；③ 无标注且前缀不匹配 → **未归类保守保留**并报告标注。[禁止] 直连集群执行变更；[禁止] 以「无异常」替代对账记录。镜像 tag 的占用证据源沿用本节「应用制品 / 缓存占用分析」的 registry 画像（本对账只判 ns 归属）。

[禁止] 本 skill 发起任何 git 写动作（`branch -d` / `-D` / `worktree remove` / `--force`）或入口回收动词；发现残留只记账并交办，[禁止] 以「本 skill 兜底」为由自行删除。

[必须] **应用制品 / 缓存占用分析**：审计时 [必须] 合并**机器岗提供的 registry 占用画像（线下）**与本 skill 的**分支台账**，产出「应用制品 / 缓存占用（建议清理 · 人工确认）」报告节（结构见报告模板）：给出各命名空间 / 仓库的 tag 数、占用、活跃分支引用与建议。

[必须] **应用制品清理经入口、人工确认为前提**：应用制品（应用镜像 tag / 构建基础镜像缓存）的清理 [必须] 经**标准入口**执行，调用形态 = `deploy/deploy.sh prune --scope images|ns|tmp [--dry-run]`（候选通道 / 保留集 / 四态判据的唯一权威 = `./norms/flow/AGENTS-deploy.md` §3.2，本节 [禁止] 复述）；[必须] 以治理报告的**人工确认**为前提，本 skill [禁止] 自动删除应用制品。**入口不可用**（目标机不可达 / 入口未部署 / 无 POSIX bash 执行面）→ 记原因并按本节末失败纪律继续，[禁止] 直连集群 / registry 改。本 skill **不承担预热**（基础镜像预热归 `aind-feature-qualify` / `aind-feature-admit`）。入口返回四态时 [必须] 逐态计数落报告（**已回收** / **已不存在** / **仍被引用** / **删除失败**）；入口返回 `not_applicable` 时 [必须] 记「候选空集（事实）」而非「跳过原因」——两者语义不同，[禁止] 混同。

[必须] **声明落点之外的游离物审计**：对**声明落点之外**的对象——目标机 home 根等位置的项目副本 / 运行产物（游离的仓库克隆、部署日志、临时脚本、临时 env 文件）——[必须] 入报告 `### 声明落点之外的游离物（物主清理 · 验收）` 节，并按 owner 三分给出**动作 + 验收 + 下轮复核**（判据表的列语义以报告模板为唯一权威）：

本地执行侧同口径：树根 / 源码树下**未跟踪且不在 `temp/` 与受管面**的散落件，按 `norms/core/AGENTS-project.md` §5.2 判「违规落点」（不因「入口自保护」放行），同样入本节的只读清单；处置归物主（人 / 入口 `prune`），[禁止] 本 skill 删除。

[必须] **体积预算软监控（治理轮执行面）**（change repo-volume-budget，判据 `./skills/_shared/references/raw-evidence-contract.md` + `agents-defaults.yaml` `volume` 段）：每轮治理 [必须] 运行 `./skills/_shared/scripts/volume_report.py <仓库根>` 并把四分项结果入报告「体积预算」小节；超线项（`over: true`）[禁止] 静默——[必须] 经台账写通道登记观察项（超线处置 = 登记不阻断，软监控）。瘦身红线正文唯一权威 = `./norms/flow/AGENTS-deploy.md` §八「仓库体积治理红线」条（本节只留治理轮执行面，[禁止] 复述红线正文）。

| owner | 动作 | 验收判据（可机械判） |
|---|---|---|
| **入口** | 由入口自身清理（`prune` / 一次性域「用后即清」） | 该路径不再出现在下一次盘点的该节 |
| **人** | 交人处置（物主确认后由人删除） | 下一轮报告该条记「已处置」或「保留（人判）」，不重复出现为空值 |
| **未归类** | 保守保留 + 报告标注待归类 | 下一轮仍记「未归类」并附一次归类建议 |

[禁止] 本 skill 自行删除 / 移动 / 处置（清理归物主：入口 / 人）；安全地板见 `./skills/_shared/references/safety-redlines.md`。落点约定见 `./norms/flow/AGENTS-deploy.md` §五。

## 五、会话闲置回收与未合并对象

[必须] 会话闲置天数按宿主源链换算（opencode `time_updated` / dsh `idle_source=file-mtime`）超过 `session_idle_days` 的过期会话：其代码工作已固化后 [必须] 回收；活跃会话（阈值内）[必须] 保留。opencode 回收会话记录；dsh 由本 skill 执行**三件可恢复动作**——① 归档：闲置 **top-level** 会话经宿主 `archive_session` 工具批量归档（可恢复），工具不可用回退宿主 UI 交人并复核 `archivedSessionIds`，记「通道不可用」；宿主拒绝（仍有运行中工作）记「宿主拒绝」并保留；② 出候选批清单：按 `idle_days` 过滤，逐条带 `idle` 值与「代码工作已入 git」判定，落治理报告稳定小节；③ 显式交接：清单交 `aind-feature-discard`（实删 owner 见 `./skills/_shared/references/lifecycle-object-contract.md` §三）。**本 skill 不执行实删**：[禁止] 调用 `delete_session`，[禁止] 直接删 `~/.dsh/sessions` 文件（能力表见 `./skills/_shared/references/inventory-contract.md`）。subagent 归档态沿父会话继承、父不可解析记 `unknown`（[禁止] 默认活跃）。

[必须] **子会话不单列归档动作**：`child-session` [禁止] 单独调用 `archive_session`（宿主对非 top-level 恒返 `session/not-found`）；按父态投影——父 `archived` → 子判「已归档（继承）」，不产生动作；父活跃 → 子随父保留；父不可解析（父目录不在宿主账）→ 子行 `blocked = blocked-host` 记因（父行缺席例外见 `skills/_shared/references/lifecycle-object-contract.md` §4.1），报告逐条列原因并保留。子会话删除只能随父（`delete-session` + `cascade`），本 skill 不出子会话可删候选。

[必须] **回收触发面**：会话回收 [必须] 由宿主定时任务（`scheduled_trigger` 槽位按 rrule 投递）按声明周期触发本 skill 的**会话面增量轮**——周期取项目声明 `skills.aind-env-tidy.reclaim_trigger.interval_hours`（兜底 6h），[必须] ≤ `idle_days` 判定粒度；[禁止] 过线即收（阈值语义不变）。增量轮 [必须] 只取 `sessions` 面（`inventory_scope=sessions`）、只做会话归档与 C 行推进，不跑代码对象审计 / 清理 / 集群对账；每轮 [必须] 复验实时闲置、同一会话一轮只归档一次；宿主拒绝记 `blocked-host`、触发不可用（会话被占 / 定时任务未注册）记因保留、不阻断下一轮。触发 [禁止] 扩删除权（过保删除仍归 `aind-feature-discard` 经授权执行）。

[必须] 「先固化后回收」前提仅适用于回收会删除代码对象（worktree/分支）的场景；纯会话回收（仅删除会话记录，不删除任何 worktree/分支，如 master 非当前会话与游离会话）无代码损失，[必须] 豁免该前提。

[必须] master worktree 上的非当前会话与游离会话（`location.directory` 为空或不属于任何 git worktree）[必须] 纳入会话闲置驱动治理：闲置超阈值 → 归档并出候选批清单交接 `aind-feature-discard`（opencode 回收会话记录；dsh 归档 + 交接），活跃 → 保留。master worktree 对象保持自保护。执行治理的当前会话 [必须] 无条件保留（会话 id 级保护）。

[必须] 对未合并 master 的分支：分支 [必须] 保留（change in-progress → 迭代在飞；否则待合并 pending_merge，**合并门禁与 feature→master 合并归 `aind-feature-admit`**）；其沙箱与会话按会话闲置判定回收（recycle：opencode 回收沙箱 + 会话；dsh 回收沙箱并归档会话；保留分支）。

[必须] **幽灵会话候选义务**：宿主投影仍记录、但工作树已不在磁盘或不在 git 注册的 top-level 会话（盘点 `ghost_sessions`），[必须] 入治理报告 `## 幽灵会话（工作树已不在磁盘）` 稳定小节；归档仅当 `session_dir_present=true`；`false` 记 `blocked-host` 并交 `aind-feature-discard`，本 skill 不实删，[禁止] 以「会话目录不存在」自证会话不存在。

## 六、change 状态门控

[必须] 以 openspec change 状态门控**分支**处置：change in-progress → 其关联分支 [禁止] 清理（迭代在飞）；complete / archived → 分支可进入终端态 / 待合并判定。孤儿对象（无 change）按代码状态判定（已合并=完成可清理，未合并=待合并保留），会话仍按 §五 闲置单独判定。

> change 归档（complete + 分支已合并/无分支 → `openspec archive`）归 `aind-feature-admit`（见其 `references/integration-standards.md`）；本 skill 只标注分支可清理/待合并，不执行归档。

## 七、停止纪律（少用阻断）

[必须] 无异常时连续执行、不停顿等待确认；仅在「目标塌」时停下：

1. **单对象 git 命令失败**（删脏 worktree 被拒、删 checkout 中分支被拒）→ 该对象停、报告，**继续其他对象**
2. 治理标准未覆盖某对象 → 停下报告，[禁止] 自行臆断标准执行删除
3. 调用者显式中断

[必须] **环境回收（入口 `recycle`）失败 → 记原因，继续**（不阻断治理链）。

[必须] **应用制品清理（入口 `prune`）失败 / 入口不可用 → 记原因，继续**（不阻断治理链）；[禁止] 以直接操作集群 / registry 替代。

[禁止] 使用 `git branch -D`、`git worktree remove --force` 等强制手段绕过 git 拒绝。合并冲突与归档错误由 `aind-feature-admit` 处理，不在本 skill 范围。

## 八、报告要求

[必须] 每次治理产出**环境治理报告**并落盘。[必须] 报告**分两次写同一文件**：**总览节**在动手前先落盘 → 固化/清理 → **结果节**动手后补落（保证「会话删除前总览已在盘上」）。结果节补落后、报告视为完成之前，[必须] 跑 `python skills/_shared/tests/check_report_schema.py --type governance --report <本报告>`；非零即停并补写（判据见 `./norms/core/report-contract.md` §五，本节只写调用点、不复述判据）。

[必须] 报告**结构**（总览节与结果节的小节、表格）以 `./skills/_shared/templates/governance-report.md` 为**唯一权威**；本文件不复述结构，只定义规则。[必须] 报告按**受众三面**落点（`norms/core/AGENTS-writing.md` §11.1）：**人读面**（要点 / 总览 / 残区 / 图例）可自由排布，**交接面**（契约小节 `## 候选对象（未合并）` / `## 派生残留（无主）` / `## 已合并载体残留（无主）` / `## 目标机分支残留（无主）` / `## 已归档会话（可删候选）` / `## 幽灵会话（工作树已不在磁盘）` / `## 目标机游离工作树（detached / 非工作树目录）` / `## stash 残留`）稳定、[禁止] 改动；机器读面 = 无。

[必须] **盘点取源记法 `inventory_source`**：报告头部「数据面」行 [必须] 记盘点取源——复用最近一份盘点报告 → `inventory_source=reuse:<报告路径>`；未命中而自跑引擎 → `inventory_source=self-run:<原因>`。取值口径见 §四 的审计义务与消费方 `SKILL.md` 的委托段，本文件不复述判定顺序。

[必须] **数据面行引用三态**：同一「数据面」行 [必须] 原值引用盘点 `data_plane` 的三态（`changes=<三态> · sessions=<三态> · attribution=<三态>`，取值原值不翻译）；三态非全绿时报告 [禁止] 出现「可清理」结论，只在「要点·需要你处理」列未可判对象与原因（依赖矩阵见 §二 末段）。

报告作为证据留存，[必须] 独立于被删除的会话存在。报告落盘至项目根 `dev-notes/governance/<YYYYmmdd-HHMMSS>/report.md`（每次治理一个时间戳子目录 + 固定文件名 `report.md`，判据 `./norms/core/AGENTS-docs.md` §1.8）。

[必须] **治理轮 C 实例表先落盘**：报告「生命周期对象清单」节的数据源 = 同一时间戳子目录下的 `lifecycle.json`（`scope=governance`、`objects[]`）——[必须] 先写该文件（无对象也落盘 `objects: []`，未观测 ≠ 空集），再据其渲染报告 C 表；对象面含会话与 stash（`object_type=stash`，与盘点 `stashes` 面一一对应）。表形态（schema / `parent_object_id` / 一行一对象）与「报告是只读投影」的判据指针引用 `skills/_shared/references/lifecycle-object-contract.md` §4.5，本文件不复述。

[必须] **会话面增量轮的报告记法**：报告头部 `操作档` 行 [必须] 记 `apply（会话面增量）`、数据面行 [必须] 记 `inventory_scope=sessions`；非会话小节 [必须] 记「不适用（会话面增量：本轮未扫描 / 未观测）」，[禁止] 留空或冒充全量结论；`## 会话回收` 与 C 表为实质内容。

[必须] **缺陷 / 债务登记与定级**：治理中发现的需入台账事项 [必须] 委托 `aind-workitem-register` 登记 / `aind-workitem-grade` 定级（master 侧单写者）；本文件不复述评分 / 状态逻辑。台账为只读投影：写入一律经 `ledger.py append`（register / grade 内部承接），[禁止] 直接编辑 `issues.md` / `backlog.md`（判据 `./skills/aind-workitem-register/references/ledger-standards.md` §九）。

[必须] **集群侧对账的观测三态**：入口未声明（`./norms/flow/AGENTS-deploy.md` §七①）/ 未就绪（②）/ 无运行时（③）→ 集群侧派生残留对账 [必须] 记「**未观测（原因）**」并入报告「要点·需要你处理」，[禁止] 记「不适用」——三态判据指针引用 `./norms/flow/AGENTS-deploy.md` §七，本文件不复述；`env: skip` 项目整体不适用（§四 环境层适用性先读声明）。

[必须] **产物必达**（`./skills/_shared/references/base-definition.md` §二）：运行末以**显式路径**提交本轮自己产出的治理报告并推送（`git -C <master worktree> add <报告路径>` → commit → HEAD 领先 `origin/master` 时 `push`）；[禁止] `git add -A`。提交 / 推送失败 → 记账（报告已在盘上），不阻断治理链。

## 默认值

- `session_idle_days`：见 aind-env-tidy skill 默认（可经项目 `<声明面根>/aindops.yaml` 覆盖）
- 报告目录：**`dev-notes/governance/<YYYYmmdd-HHMMSS>/report.md`**（master worktree 根下相对路径；时间戳子目录 + 固定文件名；skill 内置）

[推荐] 执行时可按需手动输入覆盖（如 `--idle-days <天数>`）。

## 档位（profile）

| 档位 | 行为 |
|------|------|
| apply（默认） | 盘点 + 游离态固化 / 清理 / 回收（动手） |
| report-only | 只盘点、只出报告，不动手 |

两档都 [禁止] 放宽安全红线（共享块见 `./skills/_shared/references/safety-redlines.md`）。
**最后更新**：2026-12-10
**版本**：3.2
**相关文件**：../SKILL.md（执行步骤）、./skills/_shared/references/classify-contract.md（双信号模型机制）、./skills/_shared/references/base-definition.md（运行时基础定义）、./norms/flow/AGENTS-deploy.md（部署接口 / 对象归属）、./norms/core/AGENTS-docs.md（§1.8 四层分层）
