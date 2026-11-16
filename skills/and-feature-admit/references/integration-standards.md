# and-feature-admit 集成收口标准（skill 内部权威）

本文档是 `and-feature-admit` skill 的**行为标准唯一权威**：定义 master 侧集成收口的判定规则——合并门禁、feature→master 合并、master 收口提交与发布、变更归档。本文件随 skill 分发（位于 `skills/and-feature-admit/references/`）；规范语义依赖 AndOps 规范体系（根相对引用），本文件只写编排。

> 引用基准：AndOps 仓库根（`norms/...` 按仓库根解析）。

**边界**：本 skill 是唯一**合并 / 归档 / 收口主干结构**的 skill（**证据类产物**由各产出 skill 各自提交推送，见 `../_shared/references/base-definition.md` §二）；环境看管与游离态固化归 `and-env-tidy`，feature 侧验证与固化归 `and-feature-qualify`。

## 一、定位与加载

- 归属：skill 内部参考文件（随 `and-feature-admit` skill 分发）
- 执行入口：**master worktree**（非 master 会话拒绝）
- 操作对象：feature 分支（合并）、master（收口提交）、change（归档）、目标机三派生对象（合并后回收）
- 加载条件：执行 `and-feature-admit` 时加载
- 边界：本文件只收集成收口约定

## 二、执行入口与操作对象

[必须] 执行入口为 master worktree；非 master 会话 [必须] 拒绝并报告。[必须] 全部 git 命令显式 `git -C <目录>` 锁定。

## 三、合并门禁判据（G1-G3，计划表态为唯一通道）

[必须] feature→master 合并前执行合并门禁判定，判定由 `_shared/worktree_merge_check.py` 确定性输出。**无档位**：是否测、测哪几层只由**迭代测试计划**（`dev-notes/feature/<迭代>/test-plan.md`，门禁按分支解析迭代目录）的机器读表态段决定（判据唯一权威：`./norms/AGENTS-test.md` §3.1 无计划即阻断 / §1.3 义务与激活分离；任务文本关键词推断禁令见 `./norms/AGENTS-openspec.md` §二）。**唯一例外**：纯文档迭代豁免成立（迭代 README 页脚声明 `**形态**：纯文档` 且引擎机械复核本轮 diff ⊆ 白名单通过，判据 `./norms/AGENTS-docs.md` §1.8「纯文档迭代豁免」）→ G3 整体判 `not_applicable`（一等结局，非 missing），计划与三件套义务整体豁免，复核结论 `pure_doc` 留痕收口报告；未声明 / 取值未知 / 复核未通过从严照旧。判据全集：

[必须] 合并门禁的语义面由 `and-feature-assess` 产出 `findings + recommended_disposition`；本 skill 读取后结合安全红线计算 `allowed`，[禁止] 在本文件另做一套语义判定。

- **判据全集**：迭代三件套齐备（`docs_triad`）+ 任务完整性（`task_completeness`，只报数、交人判，见下）+ **迭代 ↔ change 双向一致（`iteration_binding`，见下）** + 文档差异或豁免 + config 目录结构一致 + config 协议技术栈一致 + **G3 测试完整性**。
- **门禁输入键** = 迭代 / 分支（`--branch` / `--iteration`）；`--change` 可选，只附带 `task_completeness` 报数，不参与证据寻址与三件套判定。
- **无计划即阻断**（判据 `./norms/AGENTS-test.md` §3.1）：计划缺失 = 未表态 = 未豁免，[禁止] 以「任务文本里没有『实现』二字」为由跳过 G3。
- **等价捷径**：计划三层全 `not_needed`（各带非空理由）→ G3 无需证据即通过（其余判据照旧）。

[必须] 任务完整性由 `worktree_merge_check.py` **只报数**（`task_completeness`，仅在给 `--change` 时输出，缺省为空），**不据此自动阻断**：存在未完成任务 → [必须] 列出 + 交人判（apply 没做完=停 / archive 阶段=放行），并将判定与理由留痕（写入收口报告）。

[必须] **迭代 ↔ change 双向一致**由 `worktree_merge_check.py` 的 `iteration_binding` 判定块确定性输出（判据 `./norms/AGENTS-openspec.md` §六「迭代与 change 的关系」）：携带集（口径：三点 diff ∪ 工作树未提交 / 未跟踪，`_shared/worktree_branch_changes.py` 单一权威）与迭代清单做双向核对——携带项未被任一被触碰迭代的 `**change 清单**` 声明 = 「孤儿 change」阻断；清单成员不在携带集 = 「声明了没做」阻断；旧格式迭代（无清单）记「清单缺失（旧格式）」不阻断。一条分支可合法承载多个 change（无基数限制）。验收档 `delivery` / `smoke` / `removal` 的差异见 `skills/and-feature-qualify/references/verify-standards.md` §三；`removal` 档同样要求清单完整。

### G3 测试完整性判据（计划承诺 → 证据兑现）

[必须] 按「测试计划承诺 → 测试证据兑现」逐层判定（unit / systest / e2e），数据源为 `dev-notes/feature/<迭代>/test-plan.md`（事前声明）与**迭代内证据面**「`dev-notes/feature/<迭代>/test-reports/latest/**`」（事后证据；按 `code_fingerprint` 逐「层 × 被测单位」寻址，目录名只是组织标签，见 `./norms/AGENTS-test.md` §3.2）：

| 层状态 | `stance: needed`（激活，逐义务单位对账） | `stance: not_needed`（显式豁免，`reason` 非空） |
|--------|------------------------------------------|-----------------------------------------------|
| 证据齐备且 `status=pass`、carrier 与声明一致、代码指纹一致 | 通过 | 通过（超承诺，不拦） |
| 证据 `status=fail`（含 `invalid_skips>0`） | 阻断：有失败 | 放行（显式豁免） |
| 证据 `status=not_executed` / 证据缺失 / 指纹过期 / carrier 与声明不符（过期） | 阻断：承诺未兑现 | 放行（显式豁免） |

[必须] 门禁只读 `summary.json` 的 `status` / `code_fingerprint` / `carrier` / `counts.invalid_skips`，[禁止] 解析 `report.md` 正文推断结论。异步形态下 `wait` 终态不是判定：终态（含 `Failed`）后 [必须] 经 `test --collect` 收证，门禁仍只读 `summary.json`；[禁止] 以 `wait` 的退出码代替证据判定。表态依据为迭代 `test-plan.md` 的 ` ```test-stances ` 机器读表态段（格式与三态语义见 `./norms/AGENTS-test.md` §1.3），计划散文不参与激活判定；`stance: not_needed` 且 `reason` 为空或缺失的层视同 `needed`（未给理由的豁免无效），段或层缺失视同 `needed`（沉默从严，未表态 = 未豁免）。

[必须] 同层多被测单位：任一单位的证据非 `pass` 即该层阻断。单位齐全性按声明面 `test_units` **逐义务单位对账**——缺席的义务单位即缺证据（份数对账 fail-closed，[禁止] 只核对已存在证据的份数）；激活层无任何单位负该层义务 = 声明面与计划矛盾，阻断。

[必须] 代码指纹与待合并代码不一致 → 该证据视同未执行（过期），[禁止] 以「之前跑过」放行。

[必须] 测试计划缺失（迭代解析失败，或 `dev-notes/feature/<迭代>/test-plan.md` 无声明）→ 无表态段即未表态，全部层视同 `needed`（沉默从严，见 `./norms/AGENTS-test.md` §1.3），缺失即阻断；表态段格式畸形 → fail-closed 全层阻断。**例外**：纯文档豁免成立（§三 无档位的唯一例外）→ 计划缺失不阻断（G3 `not_applicable`）。迭代解析失败（`missing` / `ambiguous` / `mismatch`）本身即阻断（fail-closed，不静默复用同名迭代目录，见 `./norms/AGENTS-docs.md` §1.8）。

[必须] e2e 豁免由 change 测试计划声明决定（判据 `./norms/AGENTS-test.md` §3.1），[禁止] 门禁硬编码「e2e 不阻断」。

[必须] 门禁未过 → [禁止] 合并，[必须] 将未合并原因（`reasons`）记入报告「未合并（原因）」区，不阻断其他对象。

[必须] 门禁未过的每个对象，[必须] 将 `_shared/worktree_merge_check.py` 判定输出的 `reverify` 重验指引块**透传**进「未合并（原因）」区（随该对象原因行原样留痕），作为该分支回 `and-feature-qualify` 重验的交接事实基座——指纹、义务面、机器指针、主干落后数直接取块内值，[禁止] 手工转录或重算块内事实。块不参与判定、不是豁免通道（阻断判定唯一权威仍是 `allowed` / `reasons`）；字段清单 [禁止] 在本文件复述，字段语义与判定时刻快照边界的契约唯一权威 = `../_shared/worktree_merge_check.py` docstring「输出」段。

[必须] 门禁判定的每个对象，[必须] 将引擎输出的 `machine_pinning` 字段摘要（`items` 条目数与 `dated` 分布 / `exempted_changes`）**转录**进收口报告的门禁判定材料区（advisory：条目 ≠ 违规、[禁止] 进「未合并（原因）」区、[禁止] 据此阻断；语义判定交 `and-feature-assess` §四 `machine_pinning_judgment`，判据 `./norms/AGENTS-deploy.md` §九 三态口径），供准入复判当轮证据的机器上下文。

## 四、feature→master 合并

[必须] 对合并门禁通过的对象，在 master worktree 执行 `git -C <master> merge feature/<分支> --no-ff --no-edit`（**合并只本地，发布统一在 §六 收口末步**）。

[必须] 合并前记录两个 SHA：`before = git -C <master> rev-parse HEAD`、`feature = git -C <master> rev-parse feature/<分支>`；并先跑 `python ../_shared/worktree_merge_form.py --dir <master> --feature "$feature"`。取值处理：`pending`（退出 `0`）-> 可合并；`already_merged`（退出 `0`）-> [禁止] 重复合并，按「已合并(形态 ok)」进入 §五 并在报告记 `merge_sha`；`bypassed`（退出 `1`）-> 停（[禁止] 合并 / 归档 / 收口 / 发布），报告「已入主干但无合并提交」；`undecidable`（退出 `2`）-> 停（不可判 [禁止] 当通过）。

[必须] 合并后在**任何副作用**（回收派生对象 / 归档 / 收口 / 发布）之前跑 `python ../_shared/worktree_merge_form.py --dir <master> --feature "$feature" --before "$before"`：`ok` -> 记 `merge_sha`；`invalid` / 退出 `2` -> 停，报告 HEAD、两父与 reason，[禁止] 继续归档与发布。恢复（回到 `before` 重做 `--no-ff`）是破坏性动作，[必须] 经人确认；冲突解决后重新合并的，[必须] 重新记录 `before` 再跑上述两步。

[必须] 合并后回收获分支 **生命周期临时对象**（对象类型 / 动作 / 阶段 owner 唯一权威 = `../../_shared/references/lifecycle-object-contract.md` §二 / §三 / §五；判据与四态账投影 = `../../_shared/references/reclaim-contract.md` §一 / §三），按操作类型分属：

- **目标机工作树**：归本 skill——经 ssh 直驱目标机 git `git worktree remove ~/.andops/worktrees/<project>/<分支>`（[禁止] `--force`，git 拒绝即停）。
- **ns + 镜像 tag**：归**标准入口** `recycle --env <活跃环境> --branch <分支>`（**幂等**，主回收后可安全重入）。
- **测试过程产物（Job / pod / 一次性域）**：归**入口**——Job 持有期由 `ttlSecondsAfterFinished`（`deploy.job_ttl`）兜底，收证成功即由 `test --collect` 删除（连带 pod）；一次性域随 `ns` 删除连带 GC。终态残留 Job 由 collect 的对象侧对账记账。
- **会话（session，host 对象）**：归本 skill 端到端收口——`archive_session` 直驱（传 `wait_cleanup_ms`，有界等待宿主 checkout 清理）→ 复核 `archivedSessionIds` → 结果写入收口报告；归档返回的 `cleanup` 取 `scheduled` / `removed` / `retained` / `failed` / `unknown`，**只陈述状态，不当作工作树已删的证据**。工具拒绝（会话仍有运行中回合 / 子代理 / 后台任务 / 定时提醒）记「宿主拒绝」；当前会话无该工具记「通道不可用」并回退宿主 UI 交人（保留 `blocked-host`），[禁止] 交给只读的 `and-env-tidy`。

[必须] 回收的**对象归属 / 可删性判据 / 四态账**的唯一权威见 `../../_shared/references/lifecycle-object-contract.md` 与 `../../_shared/references/reclaim-contract.md`；本文件只写本 skill 的编排与操作分属，[禁止] 复述其正文或维护第二份对象清单。

[必须] 另删除该 feature 的**本地工作树与本地分支**。删除前置判据与删除终态核查的**唯一权威**见 `../../_shared/references/safety-redlines.md` §三（内容可由 git 还原的三条判据 + 删除终态四项核查），本文件不复述。**会话前置**：本地工作树所属会话已归档或不存在才可删——归档在删工作树之前执行（`archive_session` 直驱），归档失败即停该对象；仍未归档则记 `不应删（会话未归档）`，保留并写交接项（判据见 `../../_shared/references/lifecycle-object-contract.md` §二 session 行）。编排：[必须] 先按 §三 判据证明工作树内容可由 git 还原（不满足 → 保留 + 记原因，交 `and-feature-discard`）；再按**载体无关**删除本地工作树（`git worktree remove` 或宿主受控入口如 `DELETE /api/worktree` 皆可，选定一个后 [禁止] 混用；宿主记录面见 `../../_shared/references/inventory-contract.md`），并按 §三 处置终态（空壳 → 清空目录 + 核验记录；未生效 → 保留 + 交 `and-feature-discard`）。**本地分支**删除 [必须] 先去除 upstream 误拒：探上游（`git for-each-ref --format='%(upstream)' refs/heads/<分支>`）→ 有则 `git branch --unset-upstream <分支>` → `git branch -d <分支>`（`-d` 仍把关：未并入 master 即拒、拒绝即停；全程 [禁止] `-D` / `--force`）。分支删除的**前提是它已不被 checkout**：git 注册已随工作树删除移除 → 正常删除；工作树删除未生效（分支仍被 checkout）→ 跳过并记原因。删除结果（目标机工作树 / ns / 镜像 tag / **OpenCode 记录是否已消失** / 目录 / 分支 / **Job 与 pod 是否已清**）记入收口报告；未收敛项记原因并入报告「异常」，[必须] 交 `and-feature-discard` **兜底**（乙档 / 丙档）——[禁止] 交 `and-env-tidy`（后者只读）。对象归属与术语（本地工作树 / 目标机工作树）见 `./norms/AGENTS-deploy.md` §五、§八。

[必须] 合并冲突（`git merge` 冲突）→ 停下报告冲突文件清单（`git -C <master> diff --name-only --diff-filter=U`），经确认后按其方案解决并重新合并，[禁止] 自动决定冲突解法。

## 五、变更归档

[必须] 归档资格 [必须] 在 feature→master 合并**之后重新求值**——关联分支「当前」已合并 master（含本轮刚合并的分支）或无关联分支；change 存在未完成任务时经人判放行（见 §三）。[禁止] 沿用合并前 `classify.archives` 快照的 `archive_ready`。执行 **openspec 归档流程**（`openspec archive <change>`：change 移入 archive/ + spec delta 合并进主 spec）；openspec 工具原生 validate 作第二道防线。

[必须] 对任何以「已合并」身份进入归档的对象（本轮合并或运行前已合并），归档前以 `feature` 尖端 SHA 跑一次 `python ../_shared/worktree_merge_form.py --dir <master> --feature <SHA>` 历史形态判定：`bypassed` / 退出 `2` -> [禁止] 归档，记「形态异常（有祖先关系、无合并提交）」；`already_merged` -> 把 `merge_sha` 记入报告后再归档。

[必须] 归档触发门控：关联分支未合并 master [禁止] 归档（先走门禁合并）。change 存在未完成任务 → [必须] 列出 + 交人判（apply 没做完=停 / archive 阶段=放行），判定与理由留痕（写入收口报告）。**归档组任务 = `openspec archive` 通过即达成**（不要求逐条勾选；`-y` 下 openspec 对未完成任务仅警告）。

[必须] **delta 目标 capability 已退役时的归档裁定**（三态；裁定与理由留痕，写入收口报告）：

- **被取代**：delta 内容已被后续（已归档）change 覆盖 → 以 `openspec archive <change> --skip-specs` 归档（不应用 delta；该参数跳过整个 spec 更新分支，不再校验目标 spec 是否存在），并在该 change 内记「归档裁定：已被 `<change>` 取代，delta 不应用」。
- **未覆盖**：delta 描述的行为仍未落地 → [必须] 停下交人，[禁止] 自动 `--skip-specs`。
- **其他报错** → 记「异常」，不阻断收口（见 §七）。

[禁止] 为归档而把旧 delta 改写指向新 capability（会把更旧的正文写回现行 spec，造成降级）；[禁止] 在保留 `specs/` delta 的同时置 `skip_specs: true`（`openspec validate` 判 `CHANGE_SKIP_SPECS_CONFLICT`，须先移除 delta 目录）。`openspec archive` 报错 → 按上述三态裁定处置；无裁定路径的报错记「异常」、不阻断收口（见 §七），[禁止] 跳过检查强行归档。

## 六、master 收口提交与发布

[必须] 收口按「提交」与「发布」两件独立的事判定，并按「**结构先、证据后**」两段提交（见下）：合并只本地，发布统一在收口末步。

[必须] master 收口的**动作**（提交范围 / 超范围停下 / 发布）在本文件**唯一定义**；共享引擎（`worktree_classify`）只出状态与归属（`owner="and-feature-admit"`），[禁止] 复述动作。

**提交（仅本次运行产物）**：[必须] 收口提交范围限定**本次运行产物**；[禁止] 用裸 `git add -A` 扫全工作区。[必须] 收口前校验工作区改动仅限本次产物；出现**非证据类**的超出改动（他人代码改动 / 历史滞留实现）→ 停下报告，不擅自纳入；**证据类**产物（各 skill 产出的报告）由产出 skill 各自提交推送（`../_shared/references/base-definition.md` §二 产物必达），不构成「超出本次产物」、[禁止] 因此停下问人。[禁止] 以 change 的 in-progress 状态门控收口——master 上的 in-progress change [禁止] 阻断收口。

**两段提交（结构先、证据后）**：[必须] 收口提交分两段——**T1 结构**：合并 + 归档 + 收口结构提交 + **集成收口报告骨架提交** + 推送（使目标机可 `fetch`）。骨架 [必须] 已含门禁计划表态（各层 `needed` / `not_needed`）、`reasons` 与 `evidence_source`、每分支合并结果、归档结果、收口提交与发布判定；§九 集成验证四行记 `未执行(待 T2)` 并留原因位；无合并对象时同样产出骨架（只含「未合并（原因）」与「异常」）。**T2 证据**：§九 集成验证后，**只允许填空与追加**报告，并由后续证据提交入库并推送；[禁止] 改写 T1 已记录的判定，确需修正时追加「更正」行并写明原因；报告文件名沿用 T1 时刻的时间戳。两段各自「提交 → 领先 `origin/master` 时 push」，均限本次运行产物、[禁止] `git add -A`。

**发布（由「领先」决定）**：[必须] 当 `git -C <master worktree> rev-list --count origin/master..master` > 0 时，`git -C <master worktree> push origin master`。[必须] 与提交解耦：`merge --no-ff` 本身是提交、合并后工作区可能干净，故发布 [禁止] 挂靠在「提交」条件上（否则合并推不出去）。

[必须] 锚点是**提交信息锚点**，[禁止] 作硬门控：来源 = 本轮 Step 2 / Step 3 处理的对象（本轮已知）。[禁止] 以 post-archive 的 `openspec list` 作锚点或门控——`openspec archive` 把 complete change 移出 `changes/`（进 `archive/`，不再被 list），据此判定会自毁锚点、导致收口永不收敛。

[必须] 提交链任一 git 命令失败（add / commit / push）→ 停下报告进入「异常」，[禁止] 使用 `--force` 重推。master worktree 目录自身保持自保护（执行入口，永不清理），提交仅针对工作区代码。

## 七、停止纪律（少用阻断）

[必须] 仅在「目标塌」时停下；其余失败 [必须] 记账后尽量走到报告：

**停下（目标塌）**：
1. 合并冲突（停下报告冲突文件清单，经确认后解决，[禁止] 自动决定解法）
2. git 命令失败（merge / push / commit 报错）
3. 调用者显式中断

**记账 + 继续（不阻断收口，落报告对应区）**：
- 合并门禁未过 → 不合并该对象，记原因
- 清理核查残留 / 删除被拒 → 记原因，交 `and-feature-discard` 兜底（不 `--force` / `-D`）
- `openspec archive` 报错 → 记「异常」，继续收口（不跳过检查强行归档）
- 集成验证未就绪（`./norms/AGENTS-deploy.md` §七 ②）→ 记「未就绪」+ 提示，环境层证据记 `not_executed`，不阻断收口
- 集成验证失败 → 出报告，不阻断收口
- 集成标准未覆盖某对象 → 记原因、跳过该对象

## 八、报告要求

[必须] `and-feature-admit` 产出**集成收口报告**，落盘至项目根 `dev-notes/governance/<YYYYmmdd-HHMMSS>/report.md`（每次收口一个时间戳子目录，判据 `./norms/AGENTS-docs.md` §1.8；「最新报告」按**最新目录名**定位，[禁止] 依赖文件 mtime）。报告作为证据留存，[必须] 独立于被删除的会话存在。

[必须] 报告**结构**（小节与表格）以 `../../_shared/templates/integration-report.md` 为**唯一权威**；本文件不复述结构，只定义内容规则（§九 的 master 集成验证结果并入本报告）。[必须] 报告按**受众三面**落点（`norms/AGENTS-writing.md` §11.1）：**人读面**（要点 + 各动作小节）可自由排布；**交接面**（各表格固定列语义）稳定、[禁止] 改动；机器读面 = 无。

[必须] **实施中发现的问题必带去向 + 委托台账**：收口过程中发现的缺陷（不在本批分支交付范围内的既有缺口）[必须] 交 `and-workitem-ledger` 登记 / 定级 / 关闭；本 skill 只保证每条带去向，[禁止] 仅在收口报告内记录而不给去向。归档该 change 时 [必须] 复核其派发的台账项已关闭（移入索引、写依据与日期）。台账 schema / 记法 / 状态闭集见台账文件与 `../_shared/references/ledger-contract.md`，本文件不复述。

**未合并（原因）区**只列门禁拦下的质量类原因（测试计划/证据缺失（判据 `./norms/AGENTS-test.md` §3.1）、证据过期、任务未勾完、文档豁免失效、config 不一致、**分支绑定违规**（堆叠分支，判据 `./norms/AGENTS-openspec.md` §六「幂等键与绑定判定」，§三定义段）、迭代三件套缺失 / 未填 / 结构不符 / 互引断裂（判据 `./norms/AGENTS-docs.md` §1.8）），每分支可多项；原因来源 `worktree_merge_check.py` 判定结果 + AI 层语义判定。git 状态类（未推送 / 未提交工作 / 游离）由各 skill 的固化链自愈，[禁止] 列为未合并原因。

**AI 门禁层语义检查项**（叠加于机械判定之上，[禁止] 替代机械判定）：

- 证据 [必须] 由**收集方**从 junit 与 Job 结果派生，[禁止] 手写 / 手抄 `summary.json`（容器只报事实，`status` 不由被执行的容器写；同源原则见 `../../and-feature-qualify/references/verify-standards.md` 证据规则）。
- AI 复核证据的形状与声明面的矛盾（如 `carrier` 与声明不符却自称 pass、计数桶缺项、`timestamp` 与 Job 时间线明显冲突）→ 嫌疑即按 G3 阻断并将理由记入本区，[禁止] 以「机械判定已放行」豁免复核。
- **声称对树核对**（审计种子 S3）：收口报告与裁定书中「承载 / 落地 / 已入 / 已合并」类声称在**写入时点**对树核对——`git cat-file -e <对象>` / 路径存在性 / `git log` 核对提交存在与指向，失真即当轮更正后入库；报告与裁定书随归档冻结属**历史快照语义**，[禁止] 回改，更正走 T2 证据提交**追加「更正」行**并写明原因（复用 §六 T2 追加语义，零新机制）。

## 九、master 集成验证（收口末步，接 §六 收口提交与发布之后）

[必须] **环境层适用性先读声明**：`<声明面根>/andops.yaml` 的 `env`——`skip` → 无环境层：master 集成验证记「**不适用（已声明 skip）**」，不部署、不跑环境层测试（unit 仍跑——经入口按声明面 `test_units` 的 `carrier` 声明装配执行，见 `./norms/AGENTS-deploy.md` §10.1）；`auto`（缺省）→ 按下条执行。

[必须] 在 feature→master 合并、归档、收口提交与发布**之后**，[必须] 对 master 执行**集成验证**：按 `../_shared/references/verification-pipeline.md` 的偏序执行（skill 先直驱目标机 git 供给 master worktree：确保 base clone → `git worktree add ~/.andops/worktrees/<project>/master master` → `cd <worktree>/deploy` → **ensure-ready** → 经入口 `test --layer unit`（先于构建）→ 驱动入口（入口暴露 `warm` 时先驱动预热）`build` / `up` / `test --layer systest` / `e2e`）。三层全跑，产出 `summary.json` 证据。入口契约 / 就绪三态见 `./norms/AGENTS-deploy.md`；未就绪 → 记「未就绪」+ 提示，环境层证据记 `not_executed`（不阻断收口）。

[必须] **一轮验证一个证据目录**：上条全部入口调用（unit / systest / e2e / static）[必须] 经**同一显式 `EV_ROOT` / `EV_LATEST`** 驱动——`EV_ROOT` = 本轮 admit 档案袋 `evidence/` 目录（与 §八 报告目录同名时间戳）、`EV_LATEST` = `.`；[禁止] 逐层各自解析证据根（缺省时入口按调用时刻现造 `governance/<时刻>` 目录，一轮多层即分裂多目录，F-27 实测）。环境变量经跨缝执行传至目标机入口调用；双段显式时入口跳过迭代解析、完全采用环境值。

[必须] **可选预热**：入口暴露 `warm`（基础镜像预热）抓手时，[必须] 于 `build` 前驱动该抓手；未暴露 → 记「不适用」，[禁止] 臆断预热方式。基础镜像预热归**入口**（本 skill 驱动），[禁止] 依赖机器域提供（见 `./norms/AGENTS-deploy.md` §二）。

[必须] **三层全跑、不因单分支轮次收窄**——集成测试是发现「多变更集成问题」的唯一手段；与 `and-feature-qualify` 的重复部署 / 测试代价接受。

[必须] 集成验证置于收口**末步**；因镜像**从推送的代码构建**，部署必在推送之后。

[禁止] 集成验证失败阻断收口或自动回滚；失败**仅产出集成验证报告**，由报告驱动**新迭代**。

[必须] 集成验证证据随 admit 档案袋落 `dev-notes/governance/<YYYYmmdd-HHMMSS>/evidence/`（master 非迭代执行单元；入口对 `--branch master` 平铺输出，无 `latest/` 指针层；**一轮 admit 一个档案袋目录**——T2 全层经显式 `EV_ROOT` 固定，见 §九）——分层证据：`evidence/<层>/<被测单位>/` + `evidence/e2e/`，每份 `summary.json` + `report.md`——计量锚是声明面 `test_units` 的**被测单位**（`./norms/AGENTS-test.md` §1.1 [禁止] 借「应用」作计量锚）；目录结构按 `./norms/AGENTS-test.md` §3.2 组织，[禁止] 臆造声明面不存在的**幻影目录名**）。
其结论摘要并入本文 §八（集成收口报告）。
[必须] 目标机产出的测试执行留档（`evidence/runs/<时间戳>-<指纹前 7 位>/` 原始件）[必须] **回传入库**，[禁止] 只留目标机。
[必须] 以上证据经 **T2 证据提交**（本文件 §六）入库并推送（`../_shared/references/base-definition.md` §二 产物必达）。

## 档位（profile）

| 检查项 | delivery（默认） | unit-only |
|--------|------------------|-----------|
| 安全红线（入口 / 部署入口 / 不可逆） | 全查 | 全查（[禁止] 放宽） |
| 合并门禁 G3（证据兑现） | 全查 | 全查（[禁止] 放宽；激活哪些层由测试计划声明决定，判据 `./norms/AGENTS-test.md` §3.1） |
| master 集成验证 | 三层全跑 | 仅 unit |
| 报告 | 摘要 + 明细 | 仅摘要 |

| 档位 | 步骤状态 |
|------|----------|
| delivery | `unit` / `build` / `up` / `systest` / `e2e` 全选；三层全跑 |
| unit-only | 仅选 `unit`；未跑层的证据按激活未执行记 `not_executed`（原因：profile unit-only；证据 `status` 三态见 `./norms/AGENTS-test.md` §3.2——档位不是表态通道，change 计划表态仍按 §1.3 全层有效） |

`unit-only` 只放宽「证据强度」，[禁止] 放宽安全红线（共享块见 `../../_shared/references/safety-redlines.md`）。
**最后更新**：2026-11-13
**版本**：3.0
**相关文件**：../SKILL.md（执行步骤）、../_shared/worktree_merge_check.py（门禁判定）、../_shared/references/base-definition.md（运行时基础定义）、./norms/AGENTS-deploy.md（部署接口 / 对象归属）、./norms/AGENTS-openspec.md（归档钩子）、./norms/AGENTS-test.md（§三 测试计划/证据）
