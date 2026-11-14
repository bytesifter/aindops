# and-feature-qualify 验证标准（skill 内部权威）

本文档是 `and-feature-qualify` skill 的**行为标准唯一权威**：定义 feature 侧开发后验证的判定规则——固化、同步主干、冲突解决、change↔代码一致性核对、部署、分层测试、证据、推送。本文件随 skill 分发（位于 `skills/and-feature-qualify/references/`）；规范语义依赖 AndOps 规范体系（根相对引用），本文件只写编排。

> 引用基准：AndOps 仓库根（`norms/...` 按仓库根解析）。

**边界**：本 skill 在**当前会话所在 worktree（非 master；`feature/<change>` 或游离态）**内执行；**其他会话 / 无会话的游离态**固化与环境看管归 `and-env-tidy`，feature→master 合并、master 收口提交（M 链）、变更归档归 `and-feature-admit`。

## 一、定位与加载

- 归属：skill 内部参考文件（随 `and-feature-qualify` skill 分发）
- 执行入口：**当前会话所在 worktree（非 master）**（`feature/<change>` 或游离态；master 会话拒绝）
- 操作对象：**当前 worktree**（游离态先落 `feature/<change>` 分支；隐含前提：有代码修改）
- 加载条件：执行 `and-feature-qualify` 时加载
- 边界：本文件只收验证约定

## 二、执行入口与操作对象

[必须] 执行入口为当前会话所在 worktree（非 master；`feature/<change>` 或游离态）；当前会话位于 master worktree 时 [必须] 拒绝并报告「验证须在非 master worktree 执行」。操作对象为当前 worktree（游离态先落 `feature/<change>` 分支）。[必须] 全部 git 命令显式 `git -C <目录>` 锁定。

[必须] 执行入口放行后、进入验证闭环前，[必须] 先判 **change 完整性前置门禁**：先取当前 worktree **携带的 changes**（命名匹配 `feature/<change>` ∪ 分支相对 master 的 diff 命中 ∪ **工作树未提交 / 未跟踪** 的 `openspec/changes/<name>/`，由 `_shared/worktree_branch_changes.py` 取），再由 `_shared/worktree_merge_check.py --completeness-only` 判**三态**：

- `complete` → 放行；
- `incomplete` → [必须] **列出未完成任务 + 交人判**：判为 apply 未完成 → 停下报告「change <名> 未完成（n/m 任务待办）」；判为 archive 阶段任务（如「归档后确认主 spec 已合并」）→ 放行；
- `undecidable`（口径解析为空集，或某 change 任务数不可信 / 不可得，如 `tasks.md` 缺失，`total == 0`）→ [必须] **交人判**，[禁止] 以空集表达「全部 complete」而放行。

[必须] 将判定与理由留痕（写入验证报告）。[禁止] 未经人判即对未完成 / 不可判定 change 继续验证或推送。

[必须] change 完整性前置门禁通过后，[必须] 核对**迭代三件套齐备**：门禁输入键 = 迭代声明（页脚 `**批次**` + `**change 清单**`，见 `./norms/AGENTS-docs.md` §1.8；worktree / 分支与迭代不绑定）；机械面直接取 `../_shared/worktree_merge_check.py` 的 `docs_triad` 输出（三固定文件存在、结构 ⊇ 执行引擎旁模板骨架、每节去占位后非空、互引可检），任一 `missing` / `unfilled` / `structure` / `template-broken` / `cross_refs=broken` → 按 `reasons` 的补课路径补齐后再进入验证（fail-closed，无过渡期）。**豁免分支**：迭代 README 页脚声明 `**形态**：纯文档` 且引擎机械复核本轮 diff ⊆ 白名单（`docs/` `articles/` `dev-notes/`）通过 → `docs_triad` 全 `exempt`，三件套义务整体豁免（判据 `./norms/AGENTS-docs.md` §1.8「纯文档迭代豁免」；声明与复核结论 `pure_doc` 留痕写入验证报告）；未声明 / 取值未知 / 复核未通过从严照旧。本步机械值留痕（写入验证报告），语义面由 `and-feature-assess` 判定并留痕；admit 合并门禁将在准入时刻用同一评估器复判。

[必须] 迭代三件套齐备核对通过后，[必须] 读取**测试计划表态段**作为本轮验证层装配判据：查迭代 `test-plan.md`（`dev-notes/feature/<迭代>/test-plan.md`，迭代由分支解析）内嵌的 ` ```test-stances ` 机器读表态段（格式唯一权威 `./norms/AGENTS-test.md` §1.3），按**三态**解析各层激活立场：`needed` 激活（有证据义务，按计划声明的义务单位逐一执行）；`not_needed` 且 `reason` 非空 → 显式豁免（不产生证据义务）；`not_needed` 而 `reason` 为空、段或层缺失、段格式畸形 → 视同 `needed`（未表态 = 未豁免，从严）。[禁止] 由任务文本关键词推断激活立场，表态段为唯一判据；解析结果留痕（写入验证报告）。迭代解析失败即阻断，计划文件存在性与已填性由上一行三件套 `docs_triad` 判据保证，本步无缺失分支；纯文档豁免成立（上条 exempt）时本步整体不适用——无计划可读，G3 结局 `not_applicable`（一等结局，非 missing），留痕后直接进入验证闭环。

[必须] 前置门禁任一判定阻断时，[必须] 将 `_shared/worktree_merge_check.py` 判定输出的 `reverify` 重验指引块**透传**进验证报告（门禁判定小节原样留痕），作为本轮补课与重验编排的事实基座——指纹、义务面、机器指针、主干落后数直接取块内值，[禁止] 手工转录或重算块内事实。块不参与判定、不是豁免通道（阻断判定唯一权威仍是 `allowed` / `reasons`）；字段清单 [禁止] 在本文件复述，字段语义与判定时刻快照边界的契约唯一权威 = `../_shared/worktree_merge_check.py` docstring「输出」段。

[必须] 前置门禁通过后、进入验证闭环（§三）前，[必须] 先判**本地镜像同步**：当前 worktree 相对 master 的改动命中 `skills/`（`git -C <当前 worktree> diff master --name-only`，并查 `git status --porcelain` 未提交）时，[必须] 运行 `python skills/_shared/local_copy_sync.py` 将当前 worktree `skills/` 镜像到本 worktree `<声明面根>/skills/` 并将结果留痕（写入验证报告）——会话运行期加载的是副本，不同步则验证的是旧契约（测试的 skill = 本轮改的 skill）；未命中记「不适用（本轮未改 skills/）」并继续。

[必须] 本地镜像同步判定后、进入验证闭环（§三）前，[必须] 完成**机器取值声明面化自查**（advisory，非阻断）：取前置门禁 `_shared/worktree_merge_check.py` 判定输出的 `machine_pinning` 字段——对命中条目按 `./norms/AGENTS-deploy.md` §九「change 工件的机器取值口径（三态）」提示改写为机制表述；`dated=true` 条目（历史事实形态）与 `exempted_changes`（指针主题 change）不提示。自查 [禁止] 阻断闭环、[禁止] 写入 reasons 类阻断通道、[禁止] 复述三态口径正文（指针消费）。自查结论（无命中 / 命中 N 条其中 M 条 dated / 豁免明细）[必须] 留痕写入验证报告；同刻 [必须] 将当轮 `machines/active` 解析值（§九 机器声明面入参口径）作为**环境快照**写入验证报告，供 admit 复判当轮测试的机器上下文。

## 三、验证闭环流程

[必须] 验证步骤的身份、偏序、前置闭包与失败即停按 `../../_shared/references/verification-pipeline.md` 执行；下表只给本 skill 的编排顺序。

[必须] 按以下顺序执行验证闭环：

```
1. 固化      游离态先 git switch -c feature/<change> 落分支；再 git -C <当前 worktree> add -A && commit（提交本次代码修改；message 主题化）
2. 同步主干  git -C <当前 worktree> merge master --no-edit
3. 冲突解决  见 §四
4. 一致性核对 change↔代码一致性核对（入参 = 前置门禁口径的 change 列表，本步重取；判定与三态见本节下文；报告体例见 §六）
5. 推送      git -C <当前 worktree> push -u origin <当前分支>（使目标机可 fetch；先推后拉）
6. 检出      skill 直驱目标机 git：确保 base clone（缺则 clone、否则 fetch）→ git worktree add ~/.andops/worktrees/<project>/<当前分支> <当前分支> → cd <worktree>/deploy
7. 单元测试  ensure-ready（探 `check --json`，见 §五）→ 经入口 `test --layer unit`（`--branch`=<当前分支>）在目标机执行（先于构建；失败即停，[禁止] 继续构建任何生产镜像；目标机 / runner 未就绪 → `not_executed`，[禁止] 本地兜底）
8. 构建/部署 驱动入口（入口暴露 `warm` 时先预热）build / up（`--branch`=<当前分支>）
9. 系统内 / 端到端  按验证流水线契约的偏序执行；经入口动词 `test --layer systest` / `test --layer e2e`（见 §六）
10. 证据      产出分层测试证据与 change↔代码一致性核对报告（见 §六）
11. 提交并推送 提交验证产物（冲突解决结果 + 分层测试证据 + 一致性核对报告）→ 再次 git -C <当前 worktree> push
```

[必须] 步骤 10 取证后、步骤 11 推送前，[必须] 调 `and-feature-assess`（输入当前 worktree / `HEAD` / `profile`），读取 `findings + recommended_disposition`；block / needs_human → 停下交人；allow → 继续。本 skill 自行计算 allowed 并留痕；评估器不做 gate。

**为何先合并再验证**：master 是绝对验证过的可信基线，先合入让冲突尽早暴露在验证之前，保证「测试通过的内容 = 最终要合并的内容」。

[必须] 本轮实际执行的验证层按**优先级链**装配（高优先级输入存在时为其唯一装配依据）：**显式输入 > 计划表态 > skill 默认**——

- **显式输入**（调用者本轮显式指定跑哪些层）存在 → 以显式输入为准；偏离计划表态时 [必须] 在验证报告标注偏离及理由（使 admit G3 对账可解释偏离）。
- 未显式指定 → 按计划表态装配（§二 计划读面：`needed` 层按计划声明的义务单位逐一执行并取证；`not_needed`（理由非空）豁免，不产证据义务）。
- **skill 默认**（链尾兜底）：计划表态整体不可用时按声明面 `test_units` 全义务层装配（§六），受档位收窄的按档位。三件套门禁后计划必在，表态缺层 / 缺段 / 畸形按 §1.3 视同 `needed`，故本档常态不可达，仅作文档化兜底序；计划文件缺失无任何回落档——三件套齐备核对已阻断（§二）。

[必须] 每个步骤的结局按**三态**判定（步骤身份与偏序的权威见 `../../_shared/references/verification-pipeline.md`；不是新增固定步骤，而是每步行动前先判其结局），判定与理由 [必须] 留痕（写入验证报告）：

| 结局 | 条件 | 动作 |
|------|------|------|
| 执行 | 该步骤对本次变更有内容可做 | 执行并在报告记录结果 |
| 不适用 | 该步骤对本次变更无内容（如无运行时产物 → 部署 / 环境层无对象），或该层已在计划表态段显式豁免（`stance: not_needed`，见 §六） | 无内容 → 证据记 `not_executed` 并写原因（激活而未执行的事实记录）；表态豁免 → 不产生证据义务、无需记证据。**继续**下一步 |
| 阻塞 | **目标依赖该步骤**且做不成（无它则「可合并分支 + 证据」目标不成立） | 停下报告 |

[必须] 「不适用」[禁止] 被当作「阻塞」——不得因某步骤无内容而中断整个闭环（含报告与推送）。

[必须] **人工代执行通道**：某步骤内的验证动作被安全地板禁止（`../../_shared/references/safety-redlines.md` §二——直连变更动作禁令、且不满足「测试验证类受控变更动作」五门槛豁免）且入口无对应动词承载时——AI [必须] 向人提供精确命令与判定口径，由人执行并回传输出；AI 核对回传结果后证据照常入库，并在验证报告标注「人工代执行」（执行人 + 时间 + 依据指针）。两条 `[禁止]`：`[禁止]` 以该通道替代应经入口动词执行的动作；`[禁止]` 不满足豁免门槛仍自行直连执行变更动作。

[必须] 固化只提交**当前 worktree** 的代码修改；**当前会话所在的游离态**由本 skill 先落 `feature/<change>` 分支再提交；**其他会话 / 无会话的游离态**固化归 `and-env-tidy`。

[必须] 验证产物（冲突解决结果 + 分层测试证据（判据 `./norms/AGENTS-test.md` §3.2）+ 一致性核对报告）[必须] 在推送前提交进当前分支，使 `dev-notes/feature/<迭代>/test-reports/` 成为分支的一部分（证据留存 + 远端可消费），[禁止] 以未提交状态推送。

**change↔代码一致性核对（步骤 4）**：

[必须] 核对对象为**前置门禁口径判定的 change 列表**（§二 的同一口径、同一脚本 `_shared/worktree_branch_changes.py`；[必须] 于**本步重取**，[禁止] 复用前置门禁时刻的快照——固化学节（步骤 1）会落 `feature/<change>` 分支，使该列表在此之前可能为空，复用快照会导致**静默跳过**本步）；[必须] 由宿主**逐个喂入**核对，[禁止] 在核对内部交互式选择 change。核对先判其三态：列表**为空** → 记「**不适用（无关联 change）**」并**继续**下一步（[禁止] 以空列表阻断）；列表非空 → 执行核对并在报告记录结果。

[必须] 核对依赖 openspec 自带的 **change 一致性核对能力**（`opsx-verify` / `openspec-verify-change`；具体 skill 名与命令以 openspec 自带 skills 与 `openspec --help` 为准，本文件不固化）。核对为**只读**：[禁止] 修改代码或 change 产物。

[必须] 核对**按 finding 的证据强度**判定，[禁止] 按 CRITICAL 分级一律停下：仅**引用了具体 `<file>:<lines>` 证据的 CRITICAL** 判为停下（目标塌，见 §七；典型为 change 已声明删除的需求，其行为仍存在于代码中）；其余 finding——含**无位置证据**的 CRITICAL（如「关键词未命中」）、WARNING、SUGGESTION——[必须] 记账进核对报告并**继续**闭环。判据锚定「**该 finding 是否引用了可直接复核的位置**」，[禁止] 以严重度分级本身或上游措辞是否命中作为停下依据。

## 四、冲突解决判定（业务逻辑锚定，尽可能 AI-native）

[必须] 同步主干（merge master）产生冲突时，以**业务逻辑**为判定依据、尽可能 AI-native：

- 经判定**无业务冲突**的机械冲突（重命名 / 格式 / 无重叠改动）→ [必须] 尝试自动解决，继续验证流程。
- 经判定**有业务冲突**的语义冲突（同一逻辑区域双方修改）→ [必须] 停下、给出解决建议并交人工解决，[禁止] 自动决定语义冲突解法。

原则：尽可能 AI-native，但不是完全 AI-native；判定锚定业务逻辑，业务冲突由人拍板。

## 五、部署驱动（skill 直驱目标机 git + 入口 runtime 动词）

[必须] **环境层适用性先读声明**：`<声明面根>/andops.yaml` 的 `env`——`skip` → 本项目无环境层：记「**不适用（已声明 skip）**」，不部署、不跑环境层测试（unit 仍必跑——经入口按声明面 `test_units` 的 `carrier` 声明装配执行，见 `./norms/AGENTS-deploy.md` §10.1；装配未实现的原型记 `not_executed` + 理由），本节以下与 §六 环境层条目跳过；`auto`（缺省）→ 按标准入口与 §七 三态处置。

[必须] 目标机写入按**操作类型**分属两侧：**git 归 skill**（base clone / `fetch` / worktree 建删）、**runtime 归入口 `deploy/deploy.sh`**（`build` / `up` / `check` / `test` / `smoke` / `recycle` / 可选 `warm`）；测试验证类只读访问（读状态 / 探针 / 日志）可直连。分工与契约的**单一权威**见 `./norms/AGENTS-deploy.md`，本文件不复述。

[必须] **供给归 skill**：经 ssh 直驱目标机 git——确保 base clone（`~/.andops/repos/<project>.git`，缺则 `clone --bare`、否则 `fetch`）→ `git worktree add ~/.andops/worktrees/<project>/<当前分支> <当前分支>` → `cd <worktree>/deploy`。[必须] 目标机工作树路径为 `分支`（当前分支名）的纯函数（见 `./norms/AGENTS-deploy.md` §五）；[禁止] skill 直连目标机**非 git 文件 / 容器 / 集群**。

[必须] **工作面落点与用后即清**：验证 / 部署过程产生的**一次性工作产物**（运行日志、临时脚本、临时 env 文件）[必须] 落 `~/.andops/tmp/<project>/`（落点约定见 `./norms/AGENTS-deploy.md` §五）；[禁止] 落 home 根等无归属位置。验证结束 [必须] **先归档、后清理**——先把需留存的证据写进分层测试证据（`summary.json` + `report.md`），再清一次性域（[禁止] 先清后归档）。

[必须] 验证用的**工作副本** [必须] 复用**迭代分支工作树**（上条 `git worktree add` 的那一份）；[禁止] 另建「验证装置 / 沙箱」一类副本，[禁止] 在目标机上直接 clone 一份仓库替代工作树。工作树移除按 `./norms/AGENTS-deploy.md` §八（分支生命终点回收）执行，[禁止] `--force`。

[必须] **外部入口地址取值**：基域名由机器面 `HOST` 派生（`BASE_DOMAIN = <HOST>.nip.io`，规则见 `./norms/AGENTS-deploy.md` §四.1）；消费方 [禁止] 再传基域名、[禁止] 从项目声明面取值、[禁止] 自行拼接 host。**机器寻址清单的核对项与不一致处置**（清单存在 / `host` / `base_domain` / 解析映射一致；缺位或任一不一致 → 不就绪 + 原因含两个值）依 `./norms/AGENTS-deploy.md` §4.1 判定 + 留痕（核对细则本文件不复述），不就绪按 §七 不阻断闭环。

[必须] **ensure-ready**：驱动入口前先探入口就绪读面（`check --env <活跃环境> --json`，含凭据缺失 reason）；未就绪 → 驱动入口初始化；仍不就绪 / 入口不会自举 → 记「未就绪」并提示（不阻断闭环，见 §七）。

[必须] 在检出后的目标机工作树内驱动入口 `build` / `up` / `check` / `test` / `smoke`；`分支` 原样传，`ns` / 镜像 tag 变换归入口（见 `./norms/AGENTS-deploy.md` §四）。

[必须] **可选预热**：入口暴露 `warm`（基础镜像预热）抓手时，[必须] 于 `build` 前驱动该抓手使构建基础镜像就绪；未暴露 → 记「不适用」，[禁止] 臆断预热方式。基础镜像预热归**入口**（本 skill 驱动），[禁止] 依赖机器域提供（见 `./norms/AGENTS-deploy.md` §二）。

[必须] 标准入口缺失 / 未声明活跃环境（`./norms/AGENTS-deploy.md` §七 ①）→ 有运行时产物 → 阻塞（停下报告 + 提示）；无运行时产物 → 不适用（证据记 `not_executed`，继续）。无运行时（`./norms/AGENTS-deploy.md` §七 ③）→ 记账 + 提示换机。

## 六、分层测试与证据体例

[必须] 按 `./norms/AGENTS-test.md` §一 与 §4.3 执行测试，证据落迭代内 `dev-notes/feature/<迭代>/test-reports/latest/<层>/[<被测单位>/]`（未命中迭代目录时入口回落根 `dev-notes/test-reports/<feat_dir>/` 并报缺，§3.2）：

| 层 | 入口动词 | 证据落点 | 运行位置与时机 |
|----|---------|---------|---------------|
| 单元 | `test --layer unit --app <被测单位>` | `latest/unit/<被测单位>/` | 目标机 ns Job；先于构建，失败即停 |
| 系统内 | `test --layer systest --app <被测单位>` | `latest/systest/<被测单位>/` | 目标环境；跑在构建产物上 |
| 端到端 | `test --layer e2e --env <活跃环境>` | `latest/e2e/` | 目标环境；整项目一份 |

- 每份证据 [必须] 含 `summary.json`（机器读）+ `report.md`（人读，由 `summary.json` 渲染），体例见 `../_shared/templates/test-report.md`。
- [必须] 覆盖全部义务：**Σ 各被测单位层标志数 + 1 份端到端**（被测单位与其层标志由 `deploy/project.yaml` 的 `test_units` 声明，见 `./norms/AGENTS-test.md` §1.1 与 `./norms/AGENTS-deploy.md` §10.1）。**两层语义分清**：计划表态段显式豁免的层（`stance: not_needed` + `reason` 非空，格式见 `./norms/AGENTS-test.md` §1.3）**不产生证据义务**，无需记证据；计划激活（`needed`）而实际未执行的层，证据 [必须] 记 `not_executed` + 原因（**承诺未兑现的事实记录**，交门禁裁决——与前者的「事前豁免、无证据」是两条不同通道，[禁止] 混用）。
- [禁止] 手写 / 手抄 `summary.json`：由**收集方**从 junit 与 Job 结果派生；容器只报事实，`status` 不由被执行的容器写。
- 证据 [必须] 绑定代码指纹（计算与排除面语义唯一权威见 `./norms/AGENTS-test.md` §3.2）：被测代码改任一字即失效，须重跑；[禁止] 复用上一版证据。
- 这三类证据（`summary.json`）[必须] 作为 `and-feature-admit` 合并门禁（G3）的输入；门禁 [禁止] 解析 `report.md` 正文。
- **异步形态的证据终点**：`--async` 只是提交；`wait` 终态（含 `Failed`）后 [必须] `test --collect` 收证，判定读 `summary.json`；[禁止] 以 `wait` 的退出码代替证据判定。
- [必须] 归档前执行**场景覆盖核对**：判定标准与失败处理的权威见 `./norms/AGENTS-test.md` §4.2 门禁表「场景覆盖（归档前）」行。

**change↔代码一致性核对报告（步骤 4 产物）**：

| 报告 | 文件 | 运行位置 |
|------|------|---------|
| change↔代码一致性核对 | `consistency-report.md` | 当前 worktree（本地，只读） |

- 报告 [必须] 含**结论字段**：本核对的退出判定（`可复核 CRITICAL 数：<数字>`），供人与后续读者直读。
- 报告 [必须] 分组列出 finding（CRITICAL / WARNING / SUGGESTION），每条附**判定依据**：引用位置的给 `<file>:<lines>`；无位置证据的 [必须] 显式写「无位置证据」，[禁止] 让读者误以为它可直接复核。
- 报告 [必须] 记录本次判定的**档位**（`profile`），使事后可判「为何没停下」（档位见本文末「档位（profile）」节）。
- 该报告 [禁止] 作为 `and-feature-admit` 合并门禁（G3 测试完整性）的输入——G3 只消费分层证据的 `summary.json`。

## 七、停止纪律（少用阻断）

[必须] 仅在「**目标塌**」时停下并报告；其余失败 [必须] **记账后尽量走到报告**（[禁止] 因可记账的失败中断闭环）：

**停下（目标塌）**：
1. 门禁不过（master 会话 / 无代码修改）；未完成任务经人判为 apply 未完成
2. 语义冲突（停下给出建议，交人工）
3. 推送失败 / git 写命令失败（分支不可用、交付不出）
4. 调用者显式中断
5. change↔代码一致性核对报出**带 `<file>:<lines>` 证据的 CRITICAL**（停下 + 报告 + 不推分支 + 交人消解；见 §三）

**记账 + 继续（不阻断闭环，落报告对应区）**：
- 环境层「已声明 skip」（`<声明面根>/andops.yaml` 的 `env: skip`）→ 记「不适用（已声明）」，跳过部署与环境层测试（unit 照跑）
- 部署失败 / 标准入口缺失（有运行时产物）→ 记「部署失败」，后续环境层证据记 `not_executed`
- 未就绪（`./norms/AGENTS-deploy.md` §七 ②）→ 记「未就绪」+ 提示，环境层证据记 `not_executed`，不判目标塌
- 无运行时（`./norms/AGENTS-deploy.md` §七 ③）→ 证据记 `not_executed` + 提示换机
- 部署「不适用」（无运行时产物）→ 证据记 `not_executed`
- 某层测试失败 / 未执行 → 证据按实际状态记 `fail` / `not_executed`
- 一致性核对报出**无位置证据**的 finding（CRITICAL / WARNING / SUGGESTION）→ 记入核对报告，继续
- 一致性核对「不适用（无关联 change）」→ 记「不适用」，继续
- commit 无改动 → 跳过

## 八、报告要求

[必须] `and-feature-qualify` 产出分层测试证据与 change↔代码一致性核对报告（§六），落迭代内 `dev-notes/feature/<迭代>/test-reports/`。不产出环境治理报告（归 `and-env-tidy`）或集成收口报告（归 `and-feature-admit`）。[必须] 报告**产物必达**（`../../_shared/references/base-definition.md` §二）：推送前提交进当前分支（§三 步骤 10），使其成为分支的一部分。

[必须] `and-feature-qualify` 另产出**验证报告**（qualify-report），落迭代内 `dev-notes/feature/<迭代>/test-reports/qualify-report.md`：留痕门禁判定（迭代解析状态 / 形态声明与纯文档复核结果 / 迭代三件套齐备 `docs_triad` / change 完整性三态 / 本地镜像同步 / **环境快照与机器名硬编码自查**（§二 末段：当轮 `machines/active` 解析值 + `machine_pinning` 自查结论，advisory 非阻断））、验证闭环步骤三态结局、偏差记账与三件套语义对齐结论（AI 判定）。报告**结构**（小节与表格）以 `../../_shared/templates/qualify-report.md` 为**唯一权威**，本文件不复述结构，只定义规则。验证报告属上文产物必达范围，随验证产物提交入库。

[必须] **实施中发现的问题必带去向**：验证中发现的缺陷（非本次 change 交付范围内的既有缺口）[必须] 在**验证报告**写「实施发现 + 去向 / 待登记清单」——每条至少给去向（承接 change 名，或 `暂缓(<可判定复议触发点>)`），[禁止] 仅写「实施中发现」而不给去向。台账登记采用**单写者**：qualify 在 feature 分支**不改** `../../../dev-notes/issues.md`；由 `and-feature-admit` 在准入收口时汇总登记（台账列语义、状态 / 领域 / 优先级闭集与生命周期见该文件自身，本文件不复述）。实施发现行 [禁止] 自行定档——优先级由 master 侧准入收口时按 `norms/AGENTS-priority.md` §七统一评定（评分独立列记台账）。

## 档位（profile）

| 检查项 | delivery（默认） | smoke | removal（受控废弃） |
|--------|------------------|-------|---------------------|
| 安全红线（入口 / 标准部署入口 / 不可逆） | 全查 | 全查（[禁止] 放宽） | 全查（[禁止] 放宽） |
| 迭代三件套齐备 | 全查（`docs_triad`） | 全查 | `exempt`（交付物即删除，无需求/测试可写） |
| 需求→设计→测试→代码四关系 | 全查 | 全查（证据强度放宽） | `exempt`（改判「移除清单完整 + 可还原 + 显式授权 + 删前复验」） |
| 分层测试 | 全层（义务单位全跑：Σ 各被测单位层标志数 + e2e 一份，`./norms/AGENTS-test.md` §1.1） | 仅关键路径（unit + 系统内关键路径）；未跑的层 [必须] 二选一并留痕——计划表态段显式豁免（`stance: not_needed` + 理由，不产生证据义务）或证据记 `not_executed`（激活而未执行的事实记录），[禁止] 既不表态也不留证据 | 不跑（记 `not_executed`） |
| change↔代码一致性核对 | 按 §三 判定：带 `<file>:<lines>` 的 CRITICAL 停下 | 照跑核对，全部 finding 记账继续（不停下） | 记账继续（不阻断） |
| 报告 | 摘要 + 明细 | 仅摘要 | 摘要 + 移除清单 |

`removal` 的语义边界：[必须] 仅用于「本次交付就是删除」（`and-feature-discard` 的受控废弃），[禁止] 用于新增功能或修缺陷；档位取值进报告留痕。

`layers` 映射到契约步骤：unit → `unit`；systest → `systest`；e2e → `e2e`。选中子集必须对 `../../_shared/references/verification-pipeline.md` 的偏序封闭；某层不适用记 `not_applicable`（含理由），不删节点、不以缺省表达。

`smoke` 只放宽「证据强度」，[禁止] 放宽安全红线（共享块见 `../../_shared/references/safety-redlines.md`）；[禁止] 以档位为由**跳过**核对步——「不跑」只由三态的「不适用（无关联 change）」承载。
**最后更新**：2026-11-13
**版本**：2.8
**相关文件**：../SKILL.md（执行步骤）、../_shared/references/base-definition.md（运行时基础定义）、./norms/AGENTS-deploy.md（部署接口）、./norms/AGENTS-test.md（§三 测试计划/证据、§4.2 质量门禁）、./norms/AGENTS-docs.md（§1.8 四层分层）
