# aind-feature-admit 集成收口标准（skill 内部权威）

本文档是 `aind-feature-admit` skill 的**行为标准唯一权威**，但只写**编排**：执行入口、合并门禁的编排顺序、feature→master 合并动作、合并后回收分属、变更归档编排、收口提交与发布、master 集成验证（T2）序列、停止与记账、报告角色、档位映射。**判据正文不在本文件**——G3 证据兑现、迭代↔change 绑定、三件套齐备、计划表态语义、回收四态账、安全地板全部以指针消费（清单见「指针索引」）。本文件随 skill 分发（位于 `skills/aind-feature-admit/references/`）。

> 引用基准：AINDops 仓库根（`norms/...` 按仓库根解析）。

**边界**：本 skill 是唯一**合并 / 归档 / 收口主干结构**的 skill（**证据类产物**由各产出 skill 各自提交推送，见 `../../_shared/references/base-definition.md` §二）；环境看管与游离态固化归 `aind-env-tidy`，feature 侧验证与固化归 `aind-feature-qualify`。

## 一、定位与加载

- 归属：skill 内部参考文件（随 `aind-feature-admit` skill 分发）
- 执行入口：**master worktree**（非 master 会话拒绝）
- 操作对象：feature 分支（合并）、master（收口提交）、change（归档）、分支派生对象（合并后回收；形态判据 `../../../norms/flow/AGENTS-deploy.md` §四）
- 加载条件：执行 `aind-feature-admit` 时加载
- 边界：本文件只收集成收口编排

## 二、执行入口与操作对象

[必须] 执行入口为 master worktree；非 master 会话 [必须] 拒绝并报告。入口归属的唯一权威见 `../../_shared/references/safety-redlines.md` §一。[必须] 全部 git 命令显式 `git -C <目录>` 锁定。

## 三、合并门禁（编排；判据由指针承担）

[必须] feature→master 合并前执行门禁判定，机械结论由 `../../_shared/worktree_merge_check.py` 确定性输出，语义面由 `aind-feature-assess` 产出 `findings + recommended_disposition`；本 skill 读取后结合安全红线计算 `allowed`，[禁止] 在本文件另做一套语义判定（单一评估器 / 单 rubric 的分工见 `../../_shared/references/gate-rubric.md` §五 / §六）。

[必须] **门禁读面**：引擎 `--dir` [必须] 显式指向**待判的 feature worktree**，并显式给 `--branch` / `--iteration`。[禁止] 以 `--dir master` 读未合并分支的计划与证据——引擎的迭代解析、计划读取与证据寻址绑定该目录，master 侧没有待判分支的计划与证据，会静默判「无计划、无证据」。master 侧只做合并 / 归档 / 收口。

- **门禁输入键** = 迭代 / 分支；`--change` 可选，只附带 `task_completeness` 报数，不参与证据寻址与三件套判定。
- **判据全集**（顺序与逐项处置）：`docs_triad`（三件套齐备）→ `iteration_binding`（迭代↔change 双向一致）→ `task_completeness`（只报数，见下）→ 文档差异或豁免 → config 目录结构 / 协议技术栈一致 → **G3 测试完整性**。判据正文指针见「指针索引」。
- **无计划即阻断**：计划缺失 = 未表态 = 未豁免，[禁止] 以「任务文本里没有『实现』二字」为由跳过 G3（判据 `../../../norms/flow/AGENTS-test-flow.md` §1.1）。**等价捷径**：计划三层全 `not_needed`（各带非空理由）→ G3 无需证据即通过（其余判据照旧）。
- **纯文档豁免**（唯一例外）：迭代 README 页脚声明 `**形态**：纯文档` 且引擎机械复核本轮 diff ⊆ 白名单通过 → G3 整体判 `not_applicable`，计划与三件套义务整体豁免，复核结论 `pure_doc` 留痕（判据 `../../../norms/core/AGENTS-docs.md` §1.8「纯文档迭代豁免」）。

[必须] **任务完整性只报数、不自动阻断**：引擎 `task_completeness`（仅在给 `--change` 时输出）存在未完成任务 → 列出 + **交人判**（apply 没做完=停 / archive 阶段=放行），判定与理由留痕。

[必须] **迭代↔change 双向一致**由引擎 `iteration_binding` 判定块输出：携带集与迭代 `**change 清单**` 双向核对，孤儿 change / 声明了没做均阻断；一条分支可合法承载多个 change。判据指针 `../../../norms/flow/AGENTS-workbench.md` §六；携带集口径的单一权威是 `../../_shared/worktree_branch_changes.py`。

[必须] **门禁未过** → [禁止] 合并，把未合并原因（`reasons`）记入报告「未合并（原因）」区，并把引擎 `reverify` 重验指引块**原样透传**进该区作为回 `aind-feature-qualify` 重验的交接基座（指纹 / 义务面 / 机器指针 / 主干落后数直接取块内值，[禁止] 手工转录或重算）。块不是豁免通道；字段语义的唯一权威是 `../../_shared/worktree_merge_check.py` docstring「输出」段。不阻断其他对象。

[必须] 门禁判定的每个对象，把引擎 `machine_pinning` 字段摘要（条目数与 `dated` 分布 / `exempted_changes`）转录进报告门禁判定材料区（advisory：条目 ≠ 违规、[禁止] 进「未合并（原因）」区、[禁止] 据此阻断；语义判定交 `aind-feature-assess`，判据 `../../../norms/flow/AGENTS-deploy.md` §九）。

### 3.1 豁免语义分离（BREAKING：计划表态只豁免证据义务）

[必须] 两条语义显式分开、[禁止] 混用：

- **T1 / G3（证据义务）**：只由迭代测试计划的 ` ```test-stances `` 表态段决定（`needed` 有证据义务；`not_needed` + 非空 `reason` 豁免；缺失 / 空 reason / 段畸形 → 从严按 `needed`）。判据 `../../../norms/core/AGENTS-test.md` §1.3；表态段结构见 `../../../norms/flow/AGENTS-test-flow.md` §1.1。T1 无独立 profile waiver。
- **T2（集成覆盖）**：master 集成验证按 **profile** 走（`delivery` 全层 / `unit-only` 仅 unit），**不继承** feature 计划的 `not_needed`。T2 若要跳层，[必须] 有**独立人工确认记录**（收口报告「T2 豁免」行：层 / 理由 / 确认人 / 时间），且不得与计划 waiver 混用。
- 同一轮 T1 跳层、T2 跑层（或反之）**不构成矛盾**：前者是证据义务、后者是集成覆盖，报告分栏记。

## 四、feature→master 合并（本文件唯一定义的动作）

[必须] 对门禁通过的对象，在 master worktree 执行 `git -C <master> merge feature/<分支> --no-ff --no-edit`（**合并只本地**，发布统一在 §六 收口末步）。

[必须] 合并前记录两个 SHA（`before = rev-parse HEAD`、`feature = rev-parse feature/<分支>`），并先跑 `python ../_shared/worktree_merge_form.py --dir <master> --feature "$feature"`；取值处置：`pending`（退出 0）→ 可合并；`already_merged`（0）→ [禁止] 重复合并，按「已合并(形态 ok)」进入 §五 并记 `merge_sha`；`bypassed`（1）→ 停（[禁止] 合并 / 归档 / 收口 / 发布）；`undecidable`（2）→ 停（[禁止] 当通过）。

[必须] 合并后在**任何副作用**（回收 / 归档 / 收口 / 发布）之前跑同一脚本的 `--before` 形态复核：`ok` → 记 `merge_sha`；`invalid` / 退出 2 → 停，报告 HEAD、两父与 reason，[禁止] 继续归档与发布。恢复是破坏性动作，[必须] 经人确认；冲突解决后重新合并的，[必须] 重记 `before` 再跑上述两步。

[必须] 合并冲突 → 停下报告冲突文件清单（`git -C <master> diff --name-only --diff-filter=U`），经确认后按其方案解决并重新合并，[禁止] 自动决定冲突解法。

## 五、合并后回收（编排与分属）

[必须] 合并后回收获分支**生命周期临时对象**。对象类型 / 动作 / 阶段 owner 的唯一权威 = `../../_shared/references/lifecycle-object-contract.md` §二 / §三 / §五；可删性判据与四态账投影 = `../../_shared/references/reclaim-contract.md` §二 / §三；删除前置判据与终态核查 = `../../_shared/references/safety-redlines.md` §三。本文件只写**分属与顺序**：

| 对象 | 归谁 | 编排要点 |
|------|------|---------|
| 目标机工作树 | 本 skill | 先按 §五.1「基线对齐」推进目标机基线；ssh 直驱目标机 git `worktree remove`；[禁止] `--force`，git 拒绝即停 |
| 目标机 bare 仓分支 ref（无树承载） | 本 skill | 基线对齐后由 `git -C ~/.aindops/repos/<project>.git branch -d <分支>` 把关；拒绝时按假拒两态归因（`baseline-stale` → 重试对齐；`unmerged` → 保留记因）；[禁止] 就地 `-D` / `update-ref -d` |
| ns + 镜像 tag | **标准入口** | `recycle --env <活跃环境> --branch <分支>`（幂等，可安全重入） |
| Job / pod / 一次性域 | **入口** | 持有期由 `ttlSecondsAfterFinished` 兜底，`test --collect` 收证即清；域随 ns 连带 GC |
| 远端 `feature` 分支 | 本 skill | 合并后 [必须] 删除**本次**的远端分支，尖端 SHA 记入报告（远端删除不可回滚，SHA 是唯一还原线索）；存量远端分支走 `aind-feature-discard` 授权回收 |
| 会话（`host` 对象） | 本 skill | `archive_session` 直驱（传 `wait_cleanup_ms` 有界等待）→ 复核 `archivedSessionIds` → 结果入报告；`cleanup` 只陈述状态，**不当作工作树已删的证据**。宿主拒绝记「宿主拒绝」；无该工具记「通道不可用」并回退宿主 UI 交人（保留 `blocked-host`），[禁止] 交给只读的 `aind-env-tidy` |
| 本地工作树 / 本地分支 | 本 skill | 先按 `../../_shared/references/safety-redlines.md` §三 判据证明内容可由 git 还原（不满足 → 保留 + 记原因）；删除**与承载对象无关**（`git worktree remove` 或宿主受控入口，选定一个后 [禁止] 混用）；本地分支删除前 [必须] 摘除 upstream 误拒（`--unset-upstream` → `branch -d`，`-d` 仍把关，全程 [禁止] `-D` / `--force`） |

[必须] **会话前置（工作树删除前）**：删除工作树前 [必须] 同时满足——① 盘点 `data_plane.attribution` 为 `ok`（`partial` / `degraded` 即停删）；② DSH 宿主另要求 `ghost_sessions_source` 为 `observed`（`partial` / `unobserved:project-*` 即停删；`unobserved:not-dsh-host` 按 OpenCode 既有 `session_source` 口径判）；③ 该工作树的归属会话已归档（`archivedSessionIds` 命中 / `sessions[].archived=true`），或归属面确无活跃会话（`worktree_to_session` 无该工作树行且 `ghost_sessions` 无该工作树行、宿主投影无该工作树关联）；④ 报告并列工作树路径 / 宿主会话 id / 归属记因。归属面或幽灵面降级 → 保留承载对象，C 行记 `blocked-host` 并交 `aind-feature-discard`；[禁止] 以 `~/.dsh/sessions` 无目录或 `worktree_to_session` 空表自证「会话不存在」——[禁止] 以无目录 / 无映射自证不存在。

### 五.1 目标机基线对齐（目标机侧回收前置）

[必须] 目标机 git 侧动作（工作树移除 / 分支 ref 删除）之前执行基线对齐；判据与归因的唯一正文在 `../../_shared/references/reclaim-contract.md` §二（分支可删性 = 对**本地** master 的 ancestor 成立），本节只写编排：

1. 读 bare `master` 与 `origin/master` 尖端，落后即快进——**经基准工作树**推进（绕开「checked out at worktree」拒绝）：`git -C ~/.aindops/worktrees/<project>/master fetch origin master && git -C ~/.aindops/worktrees/<project>/master merge --ff-only FETCH_HEAD`；只快进、不改写提交，前后 SHA 双留痕入报告。
   - **何时需要对齐（git 语义）**：`branch -d` 的「已合并」检查**先看 upstream、再看 HEAD**。ref 配了 upstream 且 upstream 已合并 → 与基线无关，直接可删；**无 upstream** 的 ref 才按 bare `master` 判，基线陈旧即假拒。故 [必须] 先探 `%(upstream)`，仅对**无 upstream** 的 ref 做基线对齐。
2. 对齐后再执行 `branch -d`；仍被拒则按两态归因：`baseline-stale`（本地 `merge-base --is-ancestor <tip> origin/master` 通过 → 基线问题）记因并重试对齐；`unmerged`（判据不通过）保留 + 记因，[禁止] 就地升级 `-D`。
3. 对齐失败（`--ff-only` 不可达 / 工作树不可用）→ 该对象停、记 `baseline-stale:unrefreshed`；其余对象照常处置（单对象记因不连坐）。
4. 去误因失败且已获**逐对象授权**时，才可走 `../../_shared/references/reclaim-contract.md` §三 既有 `authorized` 通道（前置四件：本地 ancestor 复核 + 尖端未变 + 逐对象授权 + SHA 留痕）；报告记 `path=authorized`，因由另栏写 `baseline-stale:unrefreshed`（[禁止] 新增 `path` 取值）。

- **授权单元（F-87）**：回收对象按**单元**立目——「工作树（如有）+ 其 checkout 的分支 ref」为一个单元，一次授权覆盖单元全部成员（ref [禁止] 另起一轮授权）；执行先树后 ref，逐成员记四态。上表各行为单元成员，不各自独立成批。
- **会话前置**：本地工作树所属会话已归档或不存在才可删——归档在删工作树之前执行。未归档时按两支记因：
  - `不应删（会话未归档）`：可归档而未归档 → 保留 + 写交接项，下一轮可收敛；
  - `不应删（会话为执行入口）`：工作树创建会话 = 本轮 admit 的 `entry_fingerprint.session`（宿主无自归档通道）→ **预期态**：保留承载对象、C 行记 `blocked-host`、交接 `aind-feature-discard`，[禁止] 计入「异常」或记缺陷。报告 [必须] 并列三值（工作树路径 / 创建会话 id / 本轮入口会话 id），使「预期」可复核而非自证。
- **会话编排口径**：每迭代 [推荐] 两会话（`aind-feature-qualify` 会话在树内 → `aind-feature-admit` 会话在 master），使树归属会话可在合并后归档、删除前置可满足；单会话模式（同一会话切 cwd 走完两段）在收口报告记「单会话降级」，并接受一个 `不应删（会话为执行入口）` 的预期残留。
- 删除结果（目标机工作树 / ns / 镜像 tag / 宿主记录是否消失 / 目录 / 分支 / Job 与 pod 是否已清）记入收口报告；未收敛项记原因并入「异常」，[必须] 交 `aind-feature-discard` **兜底**（乙档 / 丙档）——[禁止] 交 `aind-env-tidy`（只读）。对象归属与术语见 `../../../norms/flow/AGENTS-deploy.md` §五 / §八。**已合并迭代载体带不可还原未跟踪 / 忽略件**（判据① 未全满足）→ [必须] 记 `blocked-human` + 在 `## 已合并载体残留（无主）` 的「未收敛项」栏标注「不可还原（N 件）」，交 discard **逐对象授权**；[禁止] 以「已合并」假定乙档无损。

## 六、变更归档（编排）

[必须] 归档资格 [必须] 在合并**之后重新求值**（关联分支「当前」已合并 master 或无关联分支；change 存在未完成任务时经人判放行）；[禁止] 沿用合并前 `classify.archives` 快照的 `archive_ready`。执行 `openspec archive <change>`（change 移入 `archive/` + spec delta 合并进主 spec）；openspec 原生 validate 作第二道防线。归档触发门控与 delta 退役三态裁定（被取代 / 未覆盖停下 / 其他报错记账）的判据指针见「指针索引」。

[必须] 对任何以「已合并」身份进入归档的对象，归档前以 `feature` 尖端 SHA 跑一次 `worktree_merge_form.py` 历史形态判定：`bypassed` / 退出 2 → [禁止] 归档，记「形态异常（有祖先关系、无合并提交）」；`already_merged` → 记 `merge_sha` 后再归档。

[必须] **归档组任务 = `openspec archive` 通过即达成**（不要求逐条勾选）。

## 七、master 收口提交与发布（本文件唯一定义的动作）

[必须] 收口按「提交」与「发布」两件独立的事判定，并按「**结构先、证据后**」两段提交。

**提交（仅本次运行产物）**：[必须] 范围限定**本次运行产物**；[禁止] 裸 `git add -A`。收口前校验工作区改动仅限本次产物；出现**非证据类**超出改动（他人代码 / 历史滞留实现）→ 停下报告，不擅自纳入；**证据类**产物由产出 skill 各自提交推送（`../../_shared/references/base-definition.md` §二 产物必达），不构成「超出本次产物」、[禁止] 因此停下问人。[禁止] 以 change 的 in-progress 状态门控收口。

**两段提交**：
- **T1 结构**：合并 + 归档 + 收口结构提交 + **集成收口报告骨架提交** + 推送（使目标机可 `fetch`）。骨架 [必须] 已含门禁计划表态、`reasons` 与 `evidence_source`、每分支合并结果、归档结果、收口提交与发布判定；§八 集成验证四行记 `未执行(待 T2)` 并留原因位；无合并对象时同样产出骨架。
- **T2 证据**：§八 集成验证后，**只允许填空与追加**报告，由后续证据提交入库并推送；[禁止] 改写 T1 已记录的判定，确需修正时追加「更正」行并写明原因；报告文件名沿用 T1 时刻的时间戳。

两段各自「提交 → 领先 `origin/master` 时 push」，均限本次运行产物、[禁止] `git add -A`。

**发布（由「领先」决定）**：[必须] 当 `rev-list --count origin/master..master` > 0 时 `push origin master`。[必须] 与提交解耦——`merge --no-ff` 本身就是提交、合并后工作区可能干净，故发布 [禁止] 挂靠在「提交」条件上。

[必须] 锚点是**提交信息锚点**，[禁止] 作硬门控：来源 = 本轮处理的对象。[禁止] 以 post-archive 的 `openspec list` 作锚点或门控（归档会把 complete change 移出 `changes/`，据此判定自毁锚点）。

[必须] 提交链任一 git 命令失败（add / commit / push）→ 停下报告进入「异常」，[禁止] `--force` 重推。

## 八、master 集成验证（T2，收口末步）

[必须] **环境层适用性先读声明**：`<声明面根>/aindops.yaml` 的 `env`——`skip` → 记「**不适用（已声明 skip）**」，不跑环境层测试（unit 仍跑）；`auto`（缺省）→ 按下文执行。

### 8.1 隔离工作树（每轮一树，不复用共享 master worktree）

[必须] 每轮 admit 在目标机建**独立 detached 工作树** `~/.aindops/worktrees/<project>/master-t2-<YYYYmmdd-HHMMSS>`，checkout 于 `origin/master`（即本轮已推送的 master）。[禁止] 复用共享的 master worktree 做集成验证——并行 admit / 快进会污染证据指纹（判据见台账 F-43 的历史实测）。

[必须] 该工作树在 T2 结束、证据收齐后按 `../../_shared/references/safety-redlines.md` §三 判据移除（判据与终态核查的唯一权威在该节）；不可删即记原因，[禁止] `--force`。

### 8.2 收证回传（与 qualify 同强度，[禁止] 两处强度不一）

[必须] T2 的 `runs/` 原始件同样 [必须] 回传入本轮档案袋 `evidence/runs/`：闭集指针 `../../../norms/flow/AGENTS-test-flow.md` §1.2；副本唯一性、逐件 blob 相等、目标机隔离树 `git status --porcelain -uall` 为空三项验收，与 `../../aind-feature-qualify/references/verify-standards.md` 的「收证回传」条**逐项同强度**（闭集 / 副本唯一性 / 验收 / 失败处置四栏口径一致）。

[必须] 失败处置：任一项不满足 → 收口报告「异常」列明未回传 / 不一致件，[禁止] 以「已收集」替代回传事实，[禁止] 因回传失败阻断收口（记账 + 继续）。

[必须] **runs 外置时机（T2）**：T2 证据提交前执行 `python skills/_shared/scripts/runs_evidence.py externalize --repo . --keep 3`；当前 T2 run 目在窗口内保留，历史治理档案袋按同一窗口外置并写 `runs/manifest.jsonl`；[禁止] 外置 F-137 的 `runs/archive.zip`，[禁止] 与 `dev-notes/raw/manifest.jsonl` 混账。

### 8.3 序列

[必须] 在隔离树内按 `../../_shared/references/verification-pipeline.md` 的偏序执行：**ensure-ready** → **环境隔离**（unit 之前经入口 `down` 拆掉目标 ns 上的上一轮部署：只拆服务、不删 ns；`down` 不可用（入口未暴露或目标机不可达）→ 记「竞争环境」并在报告标注「该轮耗时不可作基线」）→ 入口 `test --layer unit`（先于构建）→ 入口暴露 `warm` 时先预热 → `build` / `up` → `test --layer systest` / `e2e`。层定义见 `../../../norms/core/AGENTS-test.md` §1.1。证据体例见 `../../../norms/flow/AGENTS-test-flow.md` §1.2。就绪三态见 `../../../norms/flow/AGENTS-deploy.md` §七（未就绪 → 环境层证据记 `not_executed`，不阻断收口）。

[必须] **一轮一个证据目录**：全部入口调用（unit / systest / e2e / static）[必须] 经**同一显式 `EV_ROOT` / `EV_LATEST`** 驱动——`EV_ROOT` = 本轮档案袋 `evidence/` 目录（与报告目录同名时间戳）、`EV_LATEST` = `.`；[禁止] 逐层各自解析证据根（缺省时入口按调用时刻现造目录，轮内多层即分裂多目录）。

[必须] **长动作异步**的三件顺序按 `../../_shared/references/closeout-orchestration.md` §二 执行；判定只读 `summary.json`，[禁止] 以 wait 退出码作结论。`test --collect` 因执行树漂移拒收时（判据见 `../../../norms/flow/AGENTS-deploy.md` §三）[必须] 先恢复树到快照 `tree.meta` 的 `sha` 后重收或重跑，判定仍只读 `summary.json`。

- **非程序改动短路（与准出同源）**：T2 [必须] 消费 `judge()` 输出的 `program_surface` 字段（与 qualify 侧**同一字段**，[禁止] 两处各算一遍）；`state == non_program` 时 T2 记 `not_applicable`（一等结局），跳过目标机供给与三层重测，验证义务由本地静态检查 / 内容面审计 / 一致性核对承接。`ambiguous` / `undetermined` [必须] 照旧全跑。判据正文只在 `../../_shared/references/gate-rubric.md` §三 维护，本节不复述。

- **散落未跟踪件复跑（与准出同一判据）**：收口提交前 [必须] 复跑 `stray_files` 判定（消费 `judge()` 的**同一字段**，判据唯一实现 `../../_shared/tests/check_stray_files.py`）；违规 -> 停，处置 = `git add` / 迁入 `temp/` / 清理，[禁止] 检测面自行删除。

[必须] **覆盖强度按 profile**（`delivery` 全层 / `unit-only` 仅 unit）；[禁止] 继承 feature 计划的 `not_needed`（见 §3.1）；T2 跳层 [必须] 有独立人工确认记录。

[必须] 集成验证置于收口**末步**（镜像从推送的代码构建，部署必在推送之后）。[禁止] 集成验证失败阻断收口或自动回滚；失败仅产出报告，由报告驱动新迭代。

### 8.4 证据入库前复跑门禁（F-44）

[必须] **T2 证据提交之前**，[必须] 在 master worktree 复跑下列 checker：`python skills/_shared/tests/check_issue_ledger.py`、`python skills/_shared/tests/check_norms.py .`、`python skills/_shared/tests/check_core_snapshot.py`。`check_norms.py` 参数 = 仓库根（含根 `AGENTS.md` 的那一级），**不是** `norms/` 子目录（传子目录会被判成「规范文件缺失」的误红）；`check_core_snapshot.py` 对拍核心层快照与 `norms/core/` 权威，红即重跑 `skills/_shared/sync_core_snapshot.py`。任一非零 → **先修正**再提交，[禁止] 把红树证据入库。复跑命令与结果 [必须] 写进收口报告「T2 证据门禁」行（checker / 结果 / 时刻）。

[必须] 证据落本轮档案袋 `dev-notes/governance/<YYYYmmdd-HHMMSS>/evidence/`：`evidence/<层>/<被测单位>/` + `evidence/e2e/`，每份 `summary.json` + `report.md`；目录结构按 `../../../norms/flow/AGENTS-test-flow.md` §1.2，[禁止] 臆造声明面不存在的目录名。目标机产出的 `evidence/runs/<时间戳>-<指纹前 7 位>/` 原始件 [必须] **回传入库**，[禁止] 只留目标机。证据经 T2 证据提交入库并推送（`../../_shared/references/base-definition.md` §二）。

## 九、停止纪律（少用阻断）

[必须] 仅在「目标塌」时停下；其余失败 [必须] 记账后尽量走到报告：

**停下（目标塌）**：合并冲突（停下报告清单，经确认后解决，[禁止] 自动决定解法）；git 命令失败（merge / push / commit）；合并形态异常（`bypassed` / `invalid` / 退出 2）；调用者显式中断。

**记账 + 继续**：门禁未过 → 不合并该对象，记原因；回收核查残留 / 删除被拒 → 记原因，交 `aind-feature-discard` 兜底（[禁止] `--force` / `-D`）；`openspec archive` 报错 → 记「异常」，继续收口（[禁止] 跳过检查强行归档）；集成验证未就绪 → 记「未就绪」+ 环境层 `not_executed`；集成验证失败 → 出报告，不阻断收口；集成标准未覆盖某对象 → 记原因、跳过该对象。

## 十、报告要求

[必须] 产出**集成收口报告**，落项目根 `dev-notes/governance/<YYYYmmdd-HHMMSS>/report.md`（每次收口一个时间戳子目录，判据 `../../../norms/core/AGENTS-docs.md` §1.8；「最新报告」按**最新目录名**定位，[禁止] 依赖 mtime）。报告作为证据留存，[必须] 独立于被删除的会话存在。

[必须] 报告**结构**（小节与表格）以 `../../_shared/templates/integration-report.md` 为唯一权威，本文件不复述结构，只定义内容规则（§八 的集成验证结果并入本报告）。[必须] 按**受众三面**落点（`../../../norms/core/AGENTS-writing.md` §11.1）：人读面可自由排布；交接面（表格固定列语义）稳定、[禁止] 改动；机器读面 = 无。

[必须] **实施发现必带去向；台账关闭归口本 skill**：收口中发现的本批之外的既有缺口 [必须] 交 `aind-workitem-register` 登记 / `aind-workitem-grade` 定级；本 skill 只保证每条带去向，[禁止] 仅在报告内记录而不给去向。台账参与口径（不参与准出 / 准入门禁、承接行更新义务、关闭归口）唯一权威 = `../../../norms/core/AGENTS-docs.md` §1.8「常驻台账页」条，本文件不复述；本 skill 执行面 = 归档时按承接反查本迭代的台账项（`承接:` 迭代段 = 本迭代），命中行 [必须] 执行关闭并移入索引段（依据 = change + merge SHA + 归档路径 + 关闭日），幂等、独立提交 `docs(ledger): close <编号…>` 并推送；无承接行则跳过。台账 schema / 记法 / 状态闭集见 `../../../dev-notes/issues.md` 与 `../../_shared/references/ledger-contract.md`。

[必须] **触发面加载清单留痕**：报告 [必须] 记一行「触发面加载清单（`../../_shared/tests/check_trigger_load.py`）：expected N / declared M / missing K（缺项路径）」，值取 checker 实跑输出；missing 非空 [禁止] 阻断合并，但 [必须] 列出缺项与理由。判据 = 根 `AGENTS.md` §2.2 的加载条件，机械信号取值见 `../../../norms/agents-defaults.yaml` 的 `triggers:` 段。

**未合并（原因）区**只列门禁拦下的质量类原因（计划 / 证据缺失、证据过期、任务未勾完、文档豁免失效、config 不一致、分支绑定违规、三件套缺失 / 未填 / 结构不符 / 互引断裂）；git 状态类（未推送 / 未提交工作 / 游离）由各 skill 的固化链自愈，[禁止] 列为未合并原因。原因来源 = 引擎判定结果 + AI 语义判定。

**AI 门禁层语义检查项**（叠加于机械判定之上，[禁止] 替代机械判定）：证据 [必须] 由收集方派生，[禁止] 手写 / 手抄 `summary.json`；AI 复核证据形状与声明面的矛盾（carrier 与声明不符却自称 pass、计数桶缺项、时间戳与 Job 时间线冲突）→ 嫌疑即按 G3 阻断并记入本区，[禁止] 以「机械判定已放行」豁免复核；**声称对树核对**（审计种子 S3）：报告中「承载 / 落地 / 已入 / 已合并」类声称在**写入时点**对树核对（`git cat-file -e` / 路径存在性 / `git log`），失真即当轮更正后入库；报告随归档冻结属**历史快照**，[禁止] 回改，更正走 T2 证据提交**追加「更正」行**。

**内容面审计**：按迭代页脚 `**内容面**` 在**准入时刻**调对应审计能力并把结论写入本报告「内容面审计」小节（路由与「调而不记」禁令见 `../../_shared/references/closeout-orchestration.md` §三）。

## 十一、档位（profile）

| 检查项 | delivery（默认） | unit-only |
|--------|------------------|-----------|
| 安全红线（入口 / 部署入口 / 不可逆） | 全查 | 全查（[禁止] 放宽） |
| 合并门禁 G3（证据兑现） | 全查 | 全查（[禁止] 放宽；激活哪些层由 `../../../norms/flow/AGENTS-test-flow.md` §1.1 的计划表态决定） |
| master 集成验证（T2） | 三层全跑 | 仅 unit |
| 报告 | 摘要 + 明细 | 仅摘要 |

| 档位 | 步骤状态 |
|------|----------|
| delivery | `unit` / `build` / `up` / `systest` / `e2e` 全选 |
| unit-only | 仅选 `unit`；未跑层的证据按激活未执行记 `not_executed`（原因：profile unit-only；档位不是表态通道，change 计划表态仍全层有效） |

`unit-only` 只放宽「证据强度」，[禁止] 放宽安全红线（共享块见 `../../_shared/references/safety-redlines.md`）。

## 指针索引（判据正文的唯一落点）

| 主题 | 权威 |
|------|------|
| 安全地板（入口 / 目标机写权 / 不可逆 / 删除判据与终态核查） | `../../_shared/references/safety-redlines.md` §一 / §二 / §三 |
| 门禁三件套 / 长动作异步 / 内容面路由 / 标准分工 / 引擎边界 | `../../_shared/references/closeout-orchestration.md` §一–§五 |
| 语义判据 / findings schema / 建议处置 | `../../_shared/references/gate-rubric.md` §二–§六 |
| 验证步骤身份 / 偏序 / 前置闭包 / 失败即停 / 证据产出点 | `../../_shared/references/verification-pipeline.md` |
| G3 证据兑现 / 计划表态 / 无计划即阻断 / 证据形状与指纹 | `../../../norms/core/AGENTS-test.md` §1.1 / §1.3。证据与过程见 `../../../norms/flow/AGENTS-test-flow.md` §1.1 / §1.2 / §2.3 |
| 三件套齐备与对齐 / 纯文档豁免 / 报告落点 | `../../../norms/core/AGENTS-docs.md` §1.8 |
| 迭代↔change 绑定 / 归档钩子 / delta 退役裁定 | `../../../norms/flow/AGENTS-workbench.md` §三 / §六 |
| 部署接口 / 就绪三态 / 目标机目录 / 对象归属 / 机器取值口径 | `../../../norms/flow/AGENTS-deploy.md` §二 / §三 / §五 / §七 / §八 / §九 / §10.1 |
| 回收判据 / 四态账 / 会话交接 5+1 | `../../_shared/references/reclaim-contract.md` §一 / §二 / §三 |
| 对象类型 / 动作 / 阶段 owner | `../../_shared/references/lifecycle-object-contract.md` §二 / §三 / §五 |
| 运行时裁决基础 / 产物必达 | `../../_shared/references/base-definition.md` §二 |
| 判据引擎 | `../../_shared/worktree_merge_check.py`（门禁）/ `../../_shared/worktree_merge_form.py`（合并形态）/ `../../_shared/worktree_branch_changes.py`（携带集） |
| 报告结构 | `../../_shared/templates/integration-report.md` |
| 台账 schema / 记法 | `../../../dev-notes/issues.md`、`../../_shared/references/ledger-contract.md` |

**最后更新**：2026-11-26
**版本**：3.3
**相关文件**：../SKILL.md（执行步骤）、`../../_shared/references/closeout-orchestration.md`（编排事实）、`../../_shared/worktree_merge_check.py`（门禁判定）、`../../../norms/flow/AGENTS-deploy.md`（部署接口 / 对象归属）、`../../../norms/flow/AGENTS-workbench.md`（归档钩子）、`../../../norms/core/AGENTS-test.md`（§三 计划 / 证据）
