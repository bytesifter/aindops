---
name: aind-env-tidy
version: 0.15.4
description: "项目级环境收敛（执行入口=master worktree，单 skill，AI 自主执行，双信号模型）：以项目（宿主源链解析的 projectID）为锚点盘点关联 change / worktree / 功能分支 / 会话，先落报告总览再快速处理——游离态固化（其他/无会话的 detached worktree 有工作即落分支保工作；当前会话游离态归 aind-feature-qualify）→ 清理审计（只读；已合并载体残留逐条带尖端 SHA 入清单，交 aind-feature-discard 乙档）→ 集群侧派生残留对账（只读；残留入报告稳定小节，交 aind-feature-discard 经入口回收）→ 会话闲置回收 → 应用制品/缓存占用分析（报告 · 人工确认后经入口清理）。feature 态固化与当前会话游离态固化归 aind-feature-qualify，feature→master 合并与 master 收口提交与变更归档归 aind-feature-admit，基础镜像预热归 aind-feature-qualify / aind-feature-admit，本 skill 只做环境看管、其他/无会话游离态固化与应用制品清理。当用户要求看管项目 worktree 状态、游离态收尾固化、回收本地残留与过期会话、排查集群侧无主残留、分析清理应用制品/缓存时使用。反触发：feature 侧准出与固化、当前会话游离态固化（走 aind-feature-qualify）、feature→master 合并 / 归档（走 aind-feature-admit）、基础镜像预热（走 aind-feature-qualify / aind-feature-admit）、worktree 创建（opencode 内置）、普通 git 操作。"
metadata:
  requires:
    bins: [git, python, opencode, openspec]
---

# aind-env-tidy 环境收敛（执行入口=master · 游离态固化 · 双信号驱动）

本 skill 是**项目级环境收敛的唯一入口**：以项目（**宿主源链**解析的 projectID：opencode 经 `project` 表、dsh 经会话首帧 `identity.cwd` 反向命中）为锚点，一次盘点关联四类对象——openspec change / 本地工作树 / 功能分支 / 会话，**先落报告总览（动手前，看清）**再快速处理（游离态固化 → 清理审计（只读，出残留清单）→ 会话闲置回收），最后向同一报告补落结果节。代码对象的删除 [禁止] 在本 skill 执行（主回收归 `aind-feature-admit`、兜底归 `aind-feature-discard`）。

**执行入口 vs 操作对象**：执行入口 = **master worktree**；操作对象 = 项目全部本地工作树 / 分支 / 会话（含游离态，`git -C <目录>` 定向）与目标机分支派生对象（审计；形态判据 `./norms/flow/AGENTS-deploy.md` §四）。

**标准权威源**：`references/governance-standards.md`（skill 内部唯一权威，随 skill 分发）。
**共享引擎**：`./skills/_shared/`（inventory / gate / classify，均只读判定）。

## 目标（终态，AI 判定）

环境收敛为——**无常驻的「可回收」对象**（游离工作 / 终端态本地工作树 / 闲置会话）；已固化的工作都入 git；产出治理报告。

## 执行入口


**模式**（`profile` / `action` 选择）：

| mode | 类型 | 线 | 路径 | 终态 | 门 | 契约 |
|------|------|----|------|------|----|------|
| `apply` | 流程 | 环境 | observe→assess→execute | 环境收敛 | 信号/人工 | reclaim, report |

- 执行入口判定权威表：`./skills/_shared/references/safety-redlines.md` §一（锚点域 `governance`）；本 skill 只保留下列入口细节，[禁止] 复述表内判据。
- **Step 0（入口自查）**：确认执行入口 = master worktree（`git branch --show-current` 输出 `master`，PWD 与 `git rev-parse --show-toplevel` 一致）；不符即停。
- [必须] 报告落 `entry_fingerprint`（`branch` / `worktree` / `host` / `session`；缺映射能力记 `N/A（宿主不支持会话映射）`，判据 `./base-definition.md` §七）。

## 入参

加载面零参数：调用方点名经本表参数传递；缺参数时 [必须] 显式声明作用范围（全量 / 点名）。

| 参数 | 必填 | 默认 | 类型 | 引擎绑定 | 缺席行为 |
|------|------|------|------|----------|----------|
| `idle_days` | 可选 | 本次输入 > 项目声明 > 兜底 2（见下） | 天数 | skills/_shared/worktree_classify.py --idle-days | 取声明默认 |
| `recycle_scope` | 可选 | 见 `references/governance-standards.md` | 枚举(见标准驱动) | 不适用（无引擎消费面） | 取声明默认 |
| `reclaim_trigger` | 可选 | 本次输入 > 项目声明 > 兜底 6h | 文本（`interval_hours`） | 不适用（无引擎消费面） | 取声明默认 |

- `idle_days`：会话闲置阈值（天）
- `recycle_scope`：回收范围（会话 / 沙箱 / 分支 / 制品）

- 当前机器取机器声明面（判据 `./norms/flow/AGENTS-deploy.md` §九）`<声明面根>/machines/active`；部署环境另取（项目 `deploy/envs/`；机器与环境是不同输入）；其余参数默认来源：**本次输入 > 项目声明 > skill 兜底**。
- `idle_days` 解析链：**本次输入 > `<声明面根>/aindops.yaml` 的 `skills.aind-env-tidy.idle_days` > 兜底 `2`**；解析后 [必须] 以 `--idle-days` 传入 `./skills/_shared/`（classify / gate 均必传）。闲置时长按宿主源链换算（opencode `time_updated` / dsh 会话文件 mtime），两种宿主同一天数口径。项目未声明该键 → 用兜底并提示「未声明」。


## 安全红线（永久 · 不随档位放宽）

- 执行入口为 **master worktree**；[禁止] 合并、归档、M 链收口（归 `aind-feature-admit`）。
- 只固化**其他 / 无会话**的游离态；[禁止] 对 feature 态固化（归 `aind-feature-qualify`）；当前会话游离态归 `aind-feature-qualify`。
- 会话删除不可逆（实删归 `aind-feature-discard`）：其前置 [必须] 保证「代码工作已入 git + 闲置 ≥ `idle_days`」（纯会话回收豁免固化前提）；本 skill 只出候选批清单并交接。
- [禁止] 本 skill 发起任何 git 写动作（`branch -d` / `-D` / `worktree remove` / `--force`）或入口回收动词；代码对象删除归 `aind-feature-admit`（主回收）与 `aind-feature-discard`（兜底）。
- 应用制品清理 [必须] 经入口且以治理报告人工确认为前提；本 skill **不承担预热**。
- 共享安全地板（目标机写操作分属 / 只读条款 / 不可逆动作）见 `./skills/_shared/references/safety-redlines.md`（正文唯一权威，本文件不复述）。

（共享块见 `./skills/_shared/references/safety-redlines.md`；运行时基础定义见 `./skills/_shared/references/base-definition.md`。）

## 需要做的事（义务）

- **[门禁]** 执行入口与对象门槛按 `./skills/_shared/references/closeout-orchestration.md` §一 执行（三件套 / 迭代绑定项不适用本 skill：环境审计不判定交付完整性）。
- **[义务]** 盘点读取 [必须] 委托 `aind-worktree-audit`（环境盘点唯一能力，in-flight + 残留 + ns/镜像）：**复用优先、缺失自跑并记因**——按目录名排序取最近一份 `dev-notes/analysis/<YYYYMMDD>-worktree-audit-*/report.md`（头部标识校验，[禁止] 用 mtime）→ 命中记 `inventory_source=reuse:<路径>`；未命中则自跑 `./skills/_shared/worktree_inventory.py` 并记 `inventory_source=self-run:<原因>`。**自跑可收窄**（点名 / 过滤盘点）时 [必须] 同段记 `inventory_scope`（值 = 索引摘要的 `filter` 面），收窄结论 [禁止] 冒充全量口径（契约见 `./skills/_shared/references/inventory-contract.md`「范围过滤与分片输出」§消费侧分工；复用历史报告仍为全量口径）。本 skill 只做处置，不另立盘点语义；三类对象的审计义务与取数口径见 `references/governance-standards.md` §四 / §八。
- **[义务]** 动手前：报告**总览节**先落盘（保证会话删除前总览已在盘）。
- **[义务]** **治理轮 C 实例表先落盘**：报告「生命周期对象清单」节的数据源 = 本轮 `dev-notes/governance/<YYYYmmdd-HHMMSS>/lifecycle.json`（`scope=governance`）——[必须] 先写该文件（无对象也落盘 `objects: []`，未观测 ≠ 空集），再据其渲染报告 C 表（报告是只读投影，[禁止] 手写第二份）；对象面含会话与 stash（`object_type=stash`，与盘点 `stashes` 面一一对应）；表形态判据 `./skills/_shared/references/lifecycle-object-contract.md` §4.5。
- **[义务]** **回收触发注册 / 复查**：按声明周期（`reclaim_trigger.interval_hours`，兜底 6h）确认宿主定时任务已注册（`scheduled_trigger` 槽位）；首轮报告 [必须] 记「已注册 / 未注册」与实际间隔；未注册 [必须] 记因并保留 follow-up，[禁止] 静默当已触发。
- **[义务]** **会话面增量轮**：触发轮 [必须] 只取 `sessions` 面（`inventory_scope=sessions`）、只跑会话回收与 C 行推进；非会话小节记「不适用（会话面增量：本轮未扫描 / 未观测）」；[禁止] 冒充全量结论、[禁止] 扩删除权（过保删除仍归 `aind-feature-discard`）。
- **[义务]** 游离态（非当前会话）固化：落分支 + 提交 + 合入 master + 推送。
- **[义务]** 清理**审计（只读）**：核查 `aind-feature-admit` 合并后应删的**本地工作树 / 分支**、目标机工作树、`ns` / 镜像 tag 是否真收敛（判据与四态账的唯一权威 = `./skills/_shared/references/reclaim-contract.md` §二）；发现残留 → [必须] 落报告稳定小节 `## 已合并载体残留（无主）`（逐条带尖端 SHA）或 `## 派生残留（无主）`，交 `aind-feature-discard` 乙 / 丙档。本 skill [禁止] 执行任何代码对象删除。
- **[义务]** **孤儿记录对账**：处置盘点产出的 `orphan_records`（宿主注册表记录在、git 无）——空且非活跃 / 当前会话落点 → 清空壳（删除空目录并核验目录消失；判据与终态见 `./skills/_shared/references/safety-redlines.md` §三，细则见 `references/governance-standards.md` §四）；被引用 / 非空 → 保留标注。**宿主无注册表时**（`worktree_source=git`，如 dsh）→ E3 对账记 `N/A`（[禁止] 以空表当「全量未登记」；判据见 `./skills/_shared/references/inventory-contract.md` 能力登记表）。
- **[义务]** 闲置超 `idle_days` 会话回收 = **三件可恢复动作**（本 skill **不执行实删**）。闲置取源按宿主源链：opencode 取 `time_updated`；dsh 取会话文件 `session.v4.jsonl.zstd` 的 mtime（`idle_source=file-mtime`，[禁止] 用目录 mtime），subagent 归档态沿父会话继承、父不可解析记 `unknown`（[禁止] 默认活跃）。**① 归档**：闲置 **top-level** 会话经宿主 `archive_session` 工具批量归档（可恢复；工具不可用 → 回退宿主 UI 交人并复核 `archivedSessionIds`，记「通道不可用」）；宿主拒绝（仍有运行中工作）记 `blocked-host`（原因 + 会话 id）并保留，下一轮复查一次。**子会话 [禁止] 单独调用归档工具**——按父态投影：父 archived → 已归档（继承）、父活跃 → 随父保留、父不可解析 → `blocked-host` 记因（父行缺席例外见 `./skills/_shared/references/lifecycle-object-contract.md` §4.1）；子会话删除只能随父（`delete-session` + `cascade`）。**② 出候选批清单**：按 `idle_days` 过滤，逐条带 `idle` 值与「代码工作已入 git」判定，落治理报告稳定小节（形态见 `./skills/_shared/references/reclaim-contract.md` §一）。**③ 显式交接**：清单交 `aind-feature-discard`（实删 owner、闲置复核门与前置见 `./skills/_shared/references/lifecycle-object-contract.md` §三 与 `./skills/aind-feature-discard/references/discard-standards.md` §四）；[禁止] 本 skill 执行实删、[禁止] 直接删 `~/.dsh/sessions` 文件。**对象类型 / 动作 / 阶段 owner 的唯一权威 = `./skills/_shared/references/lifecycle-object-contract.md`（A/B/C）**；本 skill 在生命周期中承担 `tidy` 阶段的 `audit` / `archive-session` 动作，当轮对象未收口记「admit 未收口」，[禁止] 接管 owner。
- **[义务]** **幽灵会话候选**：消费盘点 `ghost_sessions`（宿主投影仍记录、工作树不在磁盘 / 未注册的 top-level 会话），入报告稳定小节 `## 幽灵会话（工作树已不在磁盘）`；归档仅当 `session_dir_present=true`，否则记 `blocked-host` 交 `aind-feature-discard`；[禁止] 本 skill 实删、[禁止] 以会话目录不存在自证会话不存在。
- **[义务]** **集群侧派生残留对账**：环境层适用时（`env` 非 `skip`），[必须] 只读枚举目标机集群 ns（归属标注 × 分支台账判主；只读直连依据 `./skills/_shared/references/safety-redlines.md` §二 只读条款），残留入报告稳定小节 `## 派生残留（无主）`（交 `aind-feature-discard` 经入口回收）；观测不可达 → 记「未观测（原因）」进「要点」（细则见 `references/governance-standards.md` §四 / §八）。[禁止] 直连集群执行变更。
- **[义务]** **应用制品 / 缓存占用分析**：合并**机器岗提供的 registry 占用画像（线下）**与本 skill 的**分支台账**，产出「应用制品 / 缓存占用（建议清理 · 人工确认）」报告节；人工从报告确认后 [必须] 经**标准入口**清理，调用形态 = `deploy/deploy.sh prune --scope images|ns|tmp [--dry-run]`（形态示例；判据与四态指针 = `./norms/flow/governance-standards.md` §四，[禁止] 在本文件复述）；**入口不可用**（目标机不可达 / 入口未部署）→ 记原因后继续（不阻断治理链），[禁止] 直连集群 / registry 改；本 skill **不承担预热**。
- **[义务]** 结果节补落同一报告。
- **[义务]** 运行末以**显式路径**提交并推送本轮治理报告（见 `references/governance-standards.md` §八）。

## 停止（目标塌）

非 master（门禁）→ 停；单对象 git 拒绝 → 该对象停、继续其他对象；标准未覆盖某对象 → 停、不臆断；调用者显式中断。触发不可用（master 会话被占 / 定时任务未注册）→ 记因保留、不阻断下一轮（非停）。其余记账 + 继续。

## 标准驱动

- 引用基准：AINDops 仓库根（`norms/...` 按仓库根解析）。

- 本 skill 专属（双信号模型、游离态固化、清理审计与兜底、回收、change 分支门控、报告要求）[必须] 运行时引用 `references/governance-standards.md`（skill 内部唯一权威）。
- 文档层分工见 `./skills/_shared/references/closeout-orchestration.md` §四。
- 双信号模型机制（会话活跃计算、处置分类）指针引用 `./skills/_shared/references/classify-contract.md`。
- 生命周期契约 [必须] 运行时引用 `./skills/_shared/references/lifecycle-object-contract.md`（A/B/C 唯一权威）：本 skill 只承担 `tidy` 阶段 `audit` / `archive-session` 动作——只读代码对象与历史 / 孤儿 / 超期，历史轮 C 表只读，本轮治理 C 表（`scope=governance`）由本 skill 写盘并按 `audit` 结果推进 `state` / `last_action`；当轮未收口记「admit 未收口」，[禁止] 接管 owner。

## 反触发

- feature 侧准出、feature 态固化、**当前会话游离态固化** → `aind-feature-qualify`，不在本 skill 范围。
- 只读盘点 / 回收候选勘察（不动手）→ `aind-env-inspect`，不在本 skill 范围。
- feature→master 合并 / master 收口提交 / 变更归档 → `aind-feature-admit`，不在本 skill 范围。
- 本地工作树创建（`git worktree add`）→ opencode 内置，不处理。
- 普通 git 操作（改文件、rebase 等）不涉及环境收敛 → 不触发本 skill。
- 非当前项目（其他 projectID）的对象 → 不处理。

## 与共享模块的协作边界

- 与共享模块的分工矩阵见 `./skills/_shared/references/closeout-orchestration.md` §五；本 skill 的盘点 / 门禁 / 处置判定全部经 `./skills/_shared/` 模块执行（只读判定），本 skill 负责编排、项目总览与写操作执行。
- 契约文档：`./skills/_shared/references/`（inventory / gate / classify-contract）；宿主能力判据（sessions / worktrees / app-state × opencode / dsh）[必须] 指针引用 `./skills/_shared/references/inventory-contract.md` 的能力登记表。
