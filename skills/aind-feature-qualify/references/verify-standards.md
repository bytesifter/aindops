# aind-feature-qualify 验证标准（skill 内部权威）

本文档是 `aind-feature-qualify` skill 的**行为标准唯一权威**，但只写**编排**：执行入口、前置门禁的顺序、验证闭环 11 步、每步三态结局、停止与记账、报告角色、档位映射。**判据正文不在本文件**——三件套齐备、迭代↔change 绑定、G3 证据兑现、计划表态语义、部署接口、证据体例、回收四态账、安全地板全部以指针消费（清单见「指针索引」）。本文件随 skill 分发（位于 `skills/aind-feature-qualify/references/`）。

> 引用基准：AINDops 仓库根（`norms/...` 按仓库根解析）。

**边界**：本 skill 在**当前会话所在 worktree（非 master；`feature/<change>` 或游离态）**内执行；**其他会话 / 无会话的游离态**固化与环境看管归 `aind-env-tidy`，feature→master 合并、master 收口提交、变更归档归 `aind-feature-admit`。

## 一、定位与加载

- 归属：skill 内部参考文件（随 `aind-feature-qualify` skill 分发）
- 执行入口：**当前会话所在 worktree（非 master）**（`feature/<change>` 或游离态；master 会话拒绝）
- 操作对象：**当前 worktree**（游离态先落 `feature/<change>` 分支；隐含前提：有代码修改）
- 加载条件：执行 `aind-feature-qualify` 时加载
- 边界：本文件只收验证编排

## 二、执行入口与操作对象

[必须] 执行入口为当前会话所在 worktree（非 master）；当前会话位于 master worktree 时 [必须] 拒绝并报告「验证须在非 master worktree 执行」。操作对象为当前 worktree。入口归属与「不符即停」的唯一权威见 `../../_shared/references/safety-redlines.md` §一。[必须] 全部 git 命令显式 `git -C <目录>` 锁定。

## 三、前置门禁（按序执行，逐项 fail-closed）

[必须] 按以下**顺序**判定，前项未通过 [禁止] 进入后项（判据正文由指针承担，本节只写「判什么 + 未过怎么办」）：

| # | 门 | 本 skill 的编排动作 | 判据指针 |
|---|----|--------------------|----------|
| 1 | 执行入口 | 入口不符 → 停，[禁止] 换入口重试 | `../../_shared/references/safety-redlines.md` §一 |
| 2 | 改动门槛 | 相对 master 无 diff 且无未提交改动（含文档 / 配置）→ 停下报告，[禁止] 空跑 | 本文件 §四 步骤 1 |
| 3 | change 完整性 | 取携带集 → `worktree_branch_changes.py` 判三态：`complete` 放行；`incomplete` 列出未完成任务 **交人判**（apply 未完=停 / archive 阶段任务=放行）；`undecidable` **交人判**，[禁止] 以空集当「全 complete」；输出 `phantom`（分支名 / 页脚清单点到未建 change）**只记不阻断**，[禁止] 据此判 undecidable | 携带集口径 `../../_shared/worktree_branch_changes.py`；判据 `../../../norms/flow/AGENTS-workbench.md` §六 |
| 4 | 迭代↔change 双向一致 | 引擎 `iteration_binding` 判定块；违规即阻断 | `../../../norms/flow/AGENTS-workbench.md` §六；引擎 `../../_shared/worktree_merge_check.py` |
| 5 | 迭代三件套齐备 | 引擎 `docs_triad` 输出；任一非 `ok` / `exempt` → [必须] 先按 `reasons` 的起草指引跑 `/aind-iteration-draft`（草案不覆盖既有文件）→ 人确认分层表态 → 重跑（fail-closed）；[禁止] 以手写补齐当默认路径（手写仅在无 change / 无法派生时经人判） | `../../../norms/core/AGENTS-docs.md` §1.8；编排事实 `../../_shared/references/closeout-orchestration.md` §一.3 |
| 6 | 计划表态装配 | 读迭代 `test-plan.md` 的 `` ```test-stances `` 段，按三态装配本轮层 | `../../../norms/core/AGENTS-test.md` §1.3 |
| 7 | 本地镜像同步 | 本轮改动命中 `skills/` → 运行 `python skills/_shared/local_copy_sync.py` 并留痕；未命中记「不适用（本轮未改 skills/）」 | 本 skill 私有编排列；同步脚本 `../../_shared/local_copy_sync.py` |
| 8 | 机器取值自查 | 取引擎 `machine_pinning` 字段（advisory，非阻断）；`dated` 条目与 `exempted_changes` 不提示；同刻落 `machines/active` 环境快照 | `../../../norms/flow/AGENTS-deploy.md` §九 |
| 9 | C 表闭集 | **只校本轮迭代**：`python skills/_shared/tests/check_lifecycle_object_list.py <仓库根> --iteration <迭代>`（参数 = 仓库根 + 当前迭代名；缺省全仓形态仅供审计 / 治理面），红即停（[禁止] 以「admit 会手改」放行）。历史实例不合规由审计 / 治理面**统一记录与修复**，[禁止] 拖入本轮门禁 | `../../_shared/references/lifecycle-object-contract.md` §四；检查器 `../../_shared/tests/check_lifecycle_object_list.py` |
| 10 | 报告体例 | `python skills/_shared/tests/check_report_schema.py --type qualify --report <报告路径> --evidence-root <test-reports>/latest`，红即停（只对**本轮产出**报告；历史冻结报告不回改）。`--evidence-root` 不设隐式默认——不传则只校证据行语法、不做计数对拍 | `../../_shared/references/report-contract.md` §四 / §七；检查器 `../../_shared/tests/check_report_schema.py` |
| 11 | 收证集合相等 | 迭代 `test-reports/runs/` 与目标机本轮 `runs/` 文件名集合相等（逐件 blob 比对）→ 不等记「回传失败（项名）」；无法比对记 `not_executed` + 原因，[禁止] 伪造绿 | 本文件 §7.1；`../../../norms/flow/AGENTS-test-flow.md` §1.2 |
| 12 | C 实例存在 | 本轮迭代 `dev-notes/feature/<迭代>/lifecycle.json` [必须] 存在且含 `iteration` / `branch` / `objects[]`（引擎 `worktree_merge_check.py` 的 `lifecycle_instance` 判定，按 `iteration_binding` 迭代集定位）；缺件 / 解析失败 / 结构非法红即停，[禁止] 以「admit 会补」放行（修复路径 = F-161；审计面「无实例=通过」语义不变，见 `../../_shared/tests/check_lifecycle_object_list.py`） | `../../_shared/references/lifecycle-object-contract.md` §四；引擎 `../../_shared/worktree_merge_check.py` |
| 13 | 副本同步结果 | 本轮改动触及 `skills/` → 末次内容提交后跑 `python skills/_shared/tests/check_skill_copy_sync.py`（源面执行），红即停；未触及记「不适用（本轮未改 skills/）」 | 本文件 §二「本地镜像同步」；脚本 `../../_shared/tests/check_skill_copy_sync.py` |
| 14 | BOM 守卫 | 跑 `python skills/_shared/tests/check_bom_free.py <仓库根>`，红即停，[禁止] 以「本轮未触及受管面」记不适用（该门是全局面，恒适用）；受管面 = `norms/` `skills/` `cli/` `deploy/` `docs/` `articles/` `scripts/`，`dev-notes/` 与 `openspec/` 的冻结面不在白名单故不扫 | 脚本 `../../_shared/tests/check_bom_free.py`（判据见其 docstring：受管面首 3 字节不得为 `EF BB BF`） |

- **第 5 门的纯文档豁免**（本 skill 的消费方式）：迭代 README 页脚声明 `**形态**：纯文档` 且引擎机械复核本轮 diff ⊆ 白名单通过 → `docs_triad` 全 `exempt`，三件套与测试计划义务整体豁免（第 6 门随之整体不适用，G3 记 `not_applicable`）；声明与复核结论 `pure_doc` 留痕。判据指针 `../../../norms/core/AGENTS-docs.md` §1.8「纯文档迭代豁免」——豁免的**成立条件**由该节定义，本文件只写「豁免成立后本 skill 怎么消费」。
- **第 6 门的三态消费方式**（语义由 `../../../norms/core/AGENTS-test.md` §1.3 定义）：`needed` → 有证据义务；`not_needed` + 非空 `reason` → 显式豁免、不产生证据义务；`not_needed` 而 `reason` 空 / 段或层缺失 / 畸形 → 视同 `needed`（从严）。[禁止] 由任务文本关键词推断激活立场。
- [必须] 任一判定与理由 **留痕**（写入验证报告）。[禁止] 未经人判即对未完成 / 不可判定 change 继续验证或推送。
- [必须] 前置门禁阻断时，把引擎 `reverify` 重验指引块**原样透传**进验证报告作为补课事实基座（指纹 / 义务面 / 机器指针 / 主干落后数直接取块内值，[禁止] 手工转录或重算）。块不是豁免通道；字段语义的唯一权威是 `../../_shared/worktree_merge_check.py` docstring「输出」段。

## 四、验证闭环（11 步）

[必须] 步骤**身份、偏序、前置闭包、失败即停**按 `../../_shared/references/verification-pipeline.md` 执行；下表只给本 skill 的编排顺序与驱动动词。

```
1. 固化      游离态先 switch -c feature/<change>；再 git -C <worktree> add -A -- <本次改动路径…> && commit（message 主题化）；路径集来自 change 工件的「触碰路径」与迭代产物落点，[禁止] 裸 `git add -A`（会把未跟踪件带进分支，判据见 `../../../norms/core/AGENTS-project.md` §5.2）
2. 同步主干  git -C <worktree> merge master --no-edit
3. 冲突解决  见 §五
4. 一致性核对 见本节末「change↔代码一致性核对」
5. 推送      git -C <worktree> push -u origin <当前分支>（先推后拉，使目标机可 fetch）
6. 检出      skill 直驱目标机 git：base clone 缺则建、否则 fetch → git worktree add ~/.aindops/worktrees/<project>/<分支> <分支>
7. 单元测试  ensure-ready → 入口 test --layer unit（先于构建；失败即停，[禁止] 继续构建生产镜像）
8. 构建/部署 入口暴露 warm 时先预热 → build / up
9. 系统内/端到端 入口 test --layer systest / test --layer e2e（偏序见流水线契约）
10. 证据     产出分层证据 + 一致性核对报告（见 §七）
11. 提交推送 提交验证产物 → 再次 push
```

**为何先合并再验证**：master 是已验证基线，先合入让冲突尽早暴露在验证之前，保证「测试通过的内容 = 最终要合并的内容」。

[必须] 本轮实际执行的层按**优先级链**装配：**显式输入 > 计划表态 > skill 默认**。显式输入偏离计划表态时 [必须] 在验证报告标注偏离及理由（使 admit G3 对账可解释偏离）。链尾「skill 默认」仅在计划表态整体不可用时适用（第 5 门通过后计划必在，故常态不可达，作文档化兜底序）。

[必须] 每一步行动前先判**三态结局**（步骤身份权威见流水线契约；不是新增固定步骤），判定与理由留痕：

| 结局 | 条件 | 动作 |
|------|------|------|
| 执行 | 该步骤对本次变更有内容可做 | 执行并记录结果 |
| 不适用 | 该步骤对本次变更无内容（如无运行时产物 → 环境层无对象），或该层已在计划表态段显式豁免 | 无内容 → 证据记 `not_executed` + 原因；表态豁免 → 不产生证据义务。**继续**下一步 |
| 阻塞 | 目标依赖该步骤且做不成（无它则「可合并分支 + 证据」不成立） | 停下报告 |

[必须] 「不适用」[禁止] 当作「阻塞」——不得因某步无内容而中断整个闭环（含报告与推送）。

[必须] **人工代执行通道**：某步的验证动作被安全地板禁止且入口无对应动词承载时 → AI 提供精确命令与判定口径，由人执行并回传；AI 核对回传结果后证据照常入库，报告标注「人工代执行」（执行人 + 时间 + 依据指针）。门槛与禁令的唯一权威见 `../../_shared/references/safety-redlines.md` §二。

[必须] 固化只提交**当前 worktree** 的代码修改；**当前会话游离态**由本 skill 先落分支再提交；**其他 / 无会话游离态**固化归 `aind-env-tidy`。

[必须] 验证产物（冲突解决结果 + 分层证据 + 一致性核对报告）[必须] 在推送前提交进当前分支，使 `dev-notes/feature/<迭代>/test-reports/` 成为分支的一部分，[禁止] 未提交即推送。证据**体例与落点**指针见 §七。

[必须] **长动作异步**：`build` / `up` / `warm` 与分钟级 `test` 的三件顺序（取句柄 → 轮询 → 收证）按 `../../_shared/references/closeout-orchestration.md` §二 执行。

[必须] 步骤 10 取证后、步骤 11 推送前 [必须] 调 `aind-feature-assess`（输入当前 worktree / `HEAD` / `profile`），读 `findings + recommended_disposition`：block / needs_human → 停下交人；allow → 继续。本 skill 自行计算 `allowed` 并留痕；评估器不做 gate（判据 `../../_shared/references/gate-rubric.md` §五 / §六）。

**change↔代码一致性核对（步骤 4，本 skill 私有编排）**：

[必须] 核对对象 = **第 3/4 门口径的 change 列表**，且于**本步重取**（[禁止] 复用前置门禁时刻快照——步骤 1 会落 `feature/<change>` 分支，复用快照会静默跳过）；[必须] 由宿主逐个喂入，[禁止] 核内交互式选择。列表为空 → 记「不适用（无关联 change）」并继续（[禁止] 以空列表阻断）。

[必须] 依赖 openspec 自带的 change 一致性核对能力（skill 名与命令以 `openspec --help` 与自带 skills 为准，本文件不固化）；核对**只读**，[禁止] 修改代码或 change 产物。

[必须] 按 **finding 的证据强度**判定，[禁止] 按 CRITICAL 分级一律停下：仅**引用了具体 `<file>:<lines>` 证据的 CRITICAL** 判停下（典型：change 已声明删除的需求其行为仍在代码中）；其余 finding（含无位置证据的 CRITICAL、WARNING、SUGGESTION）[必须] 记账进核对报告并**继续**闭环。判据锚定「该 finding 是否引用了可直接复核的位置」。

## 五、冲突解决判定（业务逻辑锚定）

[必须] 同步主干产生冲突时以**业务逻辑**为判据：

- 经判定**无业务冲突**的机械冲突（重命名 / 格式 / 无重叠改动）→ [必须] 尝试自动解决，继续闭环。
- 经判定**有业务冲突**的语义冲突（同一逻辑区域双方修改）→ [必须] 停下、给出解决建议并交人，[禁止] 自动决定语义冲突解法。

## 六、部署驱动（git 归 skill · runtime 归入口）

[必须] **环境层适用性先读声明**：`<声明面根>/aindops.yaml` 的 `env`——`skip` → 记「**不适用（已声明 skip）**」，不部署、不跑环境层测试（unit 仍必跑——经入口按声明面 `test_units` 的 `carrier` 装配，见 `../../../norms/flow/AGENTS-deploy.md` §10.1）；`auto`（缺省）→ 按下文执行。

[必须] 目标机写入按**操作类型**分属：**git 归 skill**（base clone / fetch / worktree 建删）、**runtime 归入口 `deploy/deploy.sh`**（`build` / `up` / `check` / `test` / `smoke` / `recycle` / 可选 `warm`）。分工、接口与就绪三态的单一权威见 `../../../norms/flow/AGENTS-deploy.md` §二 / §三 / §七；本文件不复述。

[必须] **供给归 skill**：确保 base clone（`~/.aindops/repos/<project>.git`）→ `git worktree add ~/.aindops/worktrees/<project>/<分支> <分支>` → 在该 worktree 内驱动入口。目标机工作树路径为 `分支` 的纯函数（`../../../norms/flow/AGENTS-deploy.md` §五）；[禁止] 直连目标机**非 git 文件 / 容器 / 集群**。

[必须] **一次性工作产物落点与用后即清**：运行日志 / 临时脚本 / 临时 env 文件 [必须] 落 `~/.aindops/tmp/<project>/`（`../../../norms/flow/AGENTS-deploy.md` §五）；验证结束 [必须] **先归档、后清理**（先把需留存的证据写进分层证据，再清一次性域）。

[必须] 验证用的**工作副本** [必须] 复用迭代分支工作树；[禁止] 另建「验证装置 / 沙箱」副本，[禁止] 在目标机直接 clone 一份仓库替代工作树。工作树移除按 `../../../norms/flow/AGENTS-deploy.md` §八，[禁止] `--force`。

[必须] **ensure-ready**：驱动入口前先探就绪读面（`check --env <活跃环境> --json`，含凭据缺失 reason）；未就绪 → 驱动入口初始化；仍不就绪 → 记「未就绪」+ 提示（不阻断闭环，见 `../../../norms/flow/AGENTS-deploy.md` §七 ②）。无运行时（③）→ 记账 + 提示换机。标准入口缺失 / 未声明活跃环境（①）→ 有运行时产物则阻塞、无则记 `not_executed`。

[必须] 外部入口地址取值（基域名由机器面 `HOST` 派生）与机器寻址清单核对，判据与留痕要求见 `../../../norms/flow/AGENTS-deploy.md` §4.1；本文件不复述取值规则与核对项。

## 七、分层测试与证据（编排与落点）

[必须] 三个测试步一律经**入口动词 `test --layer`** 执行，[禁止] 在 skill 内自跑任何层。层定义、义务范围、证据形状、状态语义、指纹规则的唯一权威见 `../../../norms/core/AGENTS-test.md` §1.1 / §1.2。证据与执行见 `../../../norms/flow/AGENTS-test-flow.md` §1.2 / §2.3。执行顺序与前置闭包见 `../../_shared/references/verification-pipeline.md` §一–§四。本文件只给**落点**：

| 层 | 入口动词 | 证据落点（迭代内） |
|----|---------|------------------|
| 单元 | `test --layer unit --app <被测单位>` | `test-reports/latest/unit/<被测单位>/` |
| 系统内 | `test --layer systest --app <被测单位>` | `test-reports/latest/systest/<被测单位>/` |
| 端到端 | `test --layer e2e --env <活跃环境>` | `test-reports/latest/e2e/` |

- **raw 原始件外置**（change repo-volume-budget，契约 `../../_shared/references/raw-evidence-contract.md`）：raw 类原始输出件（排查线索层）[禁止] 入仓——收证后经 `../../_shared/scripts/raw_evidence.py externalize` 外置 + manifest 登记，仓内只留 manifest 指针。**协调注记**：本条只覆盖 raw 外置义务，runs/ 闭集件回传义务见 §7.1 正文不动；与 F-105（static runs 回传断言）同文件不同小节。

- 每份证据 [必须] 含 `summary.json` + `report.md`，**体例**见 `../../_shared/templates/test-report.md`；[禁止] 手写 / 手抄 `summary.json`（由收集方从 junit 与 Job 结果派生）。
- 迭代目录未命中时入口拒跑并报缺——两条合法路径（建迭代目录 / 显式 `EV_ROOT` 沙箱）见 `../../../norms/flow/AGENTS-test-flow.md` §1.2。
- **两类层语义分清**（判据同上 §1.1 / §1.3）：计划**显式豁免**的层不产生证据义务、无需记证据；计划**激活而实际未执行**的层 [必须] 记 `not_executed` + 原因（承诺未兑现的事实记录）。[禁止] 两者混用。
- 证据 [必须] 绑定代码指纹（计算与排除面语义见 `../../../norms/flow/AGENTS-test-flow.md` §1.2）；改任一字即失效须重跑，[禁止] 复用上一版。
- **非程序改动短路**（判据 `../../_shared/references/gate-rubric.md` §三 `program_surface`；取值面 = `../../../norms/agents-defaults.yaml` 的 `gate.paths`）：引擎 `judge()` 输出的 `program_surface.state == non_program`（全部改动落非程序面）时，[必须] 跳过目标机供给与 `check` / `build` / `up` 动词、并跳过三层测试执行；验证义务由**本地静态检查 + 内容面审计 + 一致性核对**承接（三项 [必须] 各自在本轮留痕）。结论 [必须] 记 `not_applicable`（一等结局），[禁止] 记 `skipped(waived)`。
- `program_surface.state` 为 `ambiguous`（仅行为面改动、语义未判）或 `undetermined`（声明面矛盾 / git 不可复核）时 [必须] 照旧全跑，[禁止] 由本节自行放宽；两态的含义与 fail-closed 口径只在 `../../_shared/references/gate-rubric.md` §三 维护，本文件不复述判据正文。
- **散落未跟踪件守卫**（判据唯一实现 `../../_shared/tests/check_stray_files.py`；义务来源 `../../../norms/core/AGENTS-project.md` §5.2；引擎字段 `stray_files`，口径见 `../../_shared/references/gate-rubric.md` §一）：**提交前** [必须] 跑一次 `python ../../_shared/tests/check_stray_files.py <仓库根>` 或消费 `judge()` 的 `stray_files` 字段；违规处置只有两条合法路径——`git add` 正式化，或迁入 `temp/` / 按 §5.2 清理；[禁止] 以「先提交后清理」绕过。本判定**不删除任何件**（删除须经 `../../_shared/references/safety-redlines.md` §三 授权通道）。
- **证据刷新轻路径**（`eligibility.state == evidence-refresh`，判据见 `../../_shared/references/gate-rubric.md` §一 `eligibility`）：同树重取证——重跑 checker 与内容面审计，**不重走全层测试、T2 不重跑**；结论 [必须] 记 `refreshed` 并留痕「原指纹 / 新指纹」。**硬边界**：本轮 diff 出现任一程序面路径（引擎 `substantive` 非空）-> 轻路径作废、转 `eligible` 走原闭环。
- **gate-changing change 的 bootstrap**（判据 `../../_shared/references/gate-rubric.md` §五、口径契约 `../../_shared/references/evidence-contract.md` §二）：本轮改动触碰门禁规则文件集时，准出 [必须] 记「双指纹留痕（分支口径 fp / master 口径 fp）」，合并后由 master 侧复核；bootstrap 只解锁口径自指，[禁止] 当作层证据豁免。
- **任务完整性窗口类**（判据 `../../_shared/references/gate-rubric.md` §三、引擎 `completeness_verdict`）：未完成项为窗口内任务记「本轮窗口内闭环」并放行；跨域交接记 `not_executed` + 交接留痕，不阻断。
- **C 表闭集产出**（契约 `../../_shared/references/lifecycle-object-contract.md` §四）：`object_type` / `last_action` / `next_action` [必须] 引用 A / B 表，`state` ∈ §4.2 闭集；[禁止] 自由词（`ready` / `collected` / `pushed` 等）与自造对象类型进入 C 表。检查器 `../../_shared/tests/check_lifecycle_object_list.py`，已挂 §三 第 9 门（红即不放行）。

### 7.1 收证回传（目标机运行期证据）

[必须] 目标机运行期原始件**收证后回传入库**：入口 `test --collect` 取到的 `runs/` 闭集件（文件名闭集见 `../../../norms/flow/AGENTS-test-flow.md` §1.2，[禁止] 日志类 `*.log`）[必须] 回传为本迭代 `dev-notes/feature/<迭代>/test-reports/runs/` 下的同名文件，[禁止] 只留目标机一份（目标机是唯一副本时，下一次回收即永久丢失）。

- **collect 因执行树漂移拒收**：`test --collect` 的收证三合一不符（判据见 `../../../norms/flow/AGENTS-deploy.md` §三）时 [必须] 先把当前树恢复到快照 `tree.meta` 的 `sha` 后重收，或按本轮入口重跑；判定仍只读 `summary.json`，[禁止] 以 `wait` 退出码作结论。

- **批次范围包含 static / checks**：`test --layer static` 的 `checks/*.json` 与 `runs/` 件同属强制回传面，[禁止] 因「件小 / 快」跳过；准出前置按 §三 第 11 门比对两侧集合。

[必须] **回传验收**（逐项可机械判）：① 文件名集合相等（目标机 `runs/` 与迭代 `runs/` 无差集）；② 逐件 blob 相等（两侧各 `git hash-object` 比对）；③ 目标机该分支工作树 `git status --porcelain -uall` 输出为空（「证据不入工作树」判据，权威见 `../../../norms/flow/AGENTS-test-flow.md` §1.2）。任一不满足 → [必须] 记 `回传失败（项名）` 并在验证报告列出未回传 / 不一致件，[禁止] 以「已收集」替代回传事实。

[必须] **runs 保留窗口外置时机**：门 11 通过后、证据提交前执行 `python skills/_shared/scripts/runs_evidence.py externalize --repo . --keep 3`；当前轮 run 目在窗口内保留，更早轮次按 `../../../norms/flow/AGENTS-test-flow.md` §1.2 外置并写 `runs/manifest.jsonl`；执行后 `git status` 复核当前轮未动，[禁止] 外置 F-137 的 `runs/archive.zip`。

[必须] **回传清单入验证报告**：报告 [必须] 记回传文件数、失败件清单、以及第 ③ 项的判据结论（工作树输出原值）；栏目与 `../../_shared/templates/qualify-report.md` 的「验证闭环步骤」表对应行一致（模板若无专列，并入步骤 10 的明细列）。
- 分层证据 `summary.json` 是 `aind-feature-admit` 合并门禁的输入；门禁 [禁止] 解析 `report.md` 正文。
- 归档前**场景覆盖核对**的判定标准与失败处理见 `../../../norms/flow/AGENTS-test-flow.md` §2.2 门禁表「场景覆盖（归档前）」行。

**change↔代码一致性核对报告**（步骤 4 产物，落 `test-reports/consistency-report.md`）：

- [必须] 含**结论字段**：`可复核 CRITICAL 数：<数字>`，供人直读。
- [必须] 分组列出 finding（CRITICAL / WARNING / SUGGESTION），每条附判定依据：有位置的给 `<file>:<lines>`；无位置证据的 [必须] 显式写「无位置证据」。
- [必须] 记录本次判定档位（`profile`），使事后可判「为何没停下」。
- 该报告 [禁止] 作为 admit 合并门禁的输入（门禁只消费 `summary.json`）。

## 八、停止纪律（少用阻断）

[必须] 仅在「**目标塌**」时停下并报告；其余失败 [必须] **记账后尽量走到报告**（[禁止] 因可记账的失败中断闭环）：

**停下（目标塌）**：
1. 门禁不过（master 会话 / 无改动）；未完成任务经人判为 apply 未完成
2. 语义冲突（停下给建议，交人）
3. 推送失败 / git 写命令失败（交付不出）
4. 调用者显式中断
5. 一致性核对报出**带 `<file>:<lines>` 证据的 CRITICAL**（停下 + 不推分支 + 交人消解）

**记账 + 继续**（落报告对应区）：
- 环境层「已声明 skip」→ 记「不适用（已声明）」，跳过部署与环境层测试（unit 照跑）
- 部署失败 / 标准入口缺失（有运行时产物）→ 记「部署失败」，环境层证据记 `not_executed`
- 未就绪（`../../../norms/flow/AGENTS-deploy.md` §七 ②）→ 记「未就绪」+ 提示，环境层 `not_executed`
- 无运行时（③）→ `not_executed` + 提示换机
- 部署「不适用」（无运行时产物）→ `not_executed`
- 某层失败 / 未执行 → 证据按实际状态记 `fail` / `not_executed`
- 一致性核对报出**无位置证据**的 finding → 记账继续
- 一致性核对「不适用（无关联 change）」→ 记账继续
- commit 无改动 → 跳过

## 九、报告要求

[必须] 产出分层证据与一致性核对报告（§七），落迭代内 `dev-notes/feature/<迭代>/test-reports/`。不产出环境治理报告（归 `aind-env-tidy`）或集成收口报告（归 `aind-feature-admit`）。[必须] **产物必达**（`../../_shared/references/base-definition.md` §二）：推送前提交进当前分支。

[必须] **三件套内容指纹留痕**：三件套（`requirements` / `design` / `test-plan` 三文件）齐备时，验证报告 [必须] 在 `triad_fingerprint` 节留痕三文件各 sha256（供准入侧复判承继对拍，判据 `../../_shared/references/gate-rubric.md` §三 `triad_chain`）；三件套豁免或缺失时，该节 [必须] 记原因。指纹口径与文件取 `HEAD` 版本，[禁止] 手填推算值。

[必须] 另产出**验证报告**（`test-reports/qualify-report.md`）：留痕前置门禁判定（三件套 `docs_triad` / change 完整性三态 / 镜像同步 / 环境快照与机器取值自查）、闭环每步三态结局、偏差记账与三件套语义对齐结论。报告**结构**（小节与表格）以 `../../_shared/templates/qualify-report.md` 为唯一权威，本文件不复述结构，只定义规则。验证报告属产物必达范围。

[必须] **实施发现必带去向；台账参与按「存在即必更」**：发现的既有缺口 [必须] 在验证报告写「实施发现 + 去向」，每条至少给去向（承接 change 名，或 `暂缓(<可判定复议触发点>)`），[禁止] 仅写「实施中发现」而不给去向。台账参与口径（不参与准出 / 准入门禁、承接行更新义务、关闭归口）唯一权威 = `../../../norms/core/AGENTS-docs.md` §1.8「常驻台账页」条，本文件不复述；本 skill 执行面 = 存在承接指向本迭代的行时在报告里写这些行的进展（完成 / 未完成 / 结转），不存在则记「无台账承接项」。台账**单写者**：qualify 在 feature 分支 [禁止] 改 `../../../dev-notes/issues.md` / `backlog.md`；登记与关闭由 master 侧（`aind-workitem-register` / `aind-feature-admit`）执行（台账 schema / 状态闭集 / 优先级记法见 `../../_shared/references/ledger-contract.md`）。实施发现行 [禁止] 自行定档。

[必须] **触发面加载清单留痕**：验证报告 [必须] 记一行「触发面加载清单（`../../_shared/tests/check_trigger_load.py`）：expected N / declared M / missing K（列出缺项路径）」，值取 checker 实跑输出；missing 非空时 [禁止] 阻断收口，但 [必须] 如实列出缺项并给理由。判据 = 根 `AGENTS.md` §2.2 的加载条件，机械信号取值见 `../../../norms/agents-defaults.yaml` 的 `triggers:` 段。

## 十、档位（profile）

| 检查项 | delivery（默认） | smoke | removal（受控废弃） |
|--------|------------------|-------|---------------------|
| 安全红线（入口 / 部署入口 / 不可逆） | 全查 | 全查（[禁止] 放宽） | 全查（[禁止] 放宽） |
| 迭代三件套齐备 | 全查 | 全查 | `exempt` |
| 分层测试装配 | 按计划表态义务面全跑 | 仅关键路径；未跑层二选一留痕（计划豁免 / 证据记 `not_executed`） | 不跑（记 `not_executed`） |
| 一致性核对 | 带 `<file>:<lines>` 的 CRITICAL 停下 | 全 finding 记账继续 | 记账继续 |
| 报告 | 摘要 + 明细 | 仅摘要 | 摘要 + 移除清单 |

- `removal` [必须] 仅用于「本次交付就是删除」（`aind-feature-discard` 的受控废弃），[禁止] 用于新增功能或修缺陷；档位取值进报告留痕。
- `layers` 映射到流水线步骤：unit → `unit`；systest → `systest`；e2e → `e2e`。选中子集 [必须] 对 `../../_shared/references/verification-pipeline.md` 的偏序封闭；某层不适用记 `not_applicable`（含理由），[禁止] 删节点、[禁止] 以缺省表达。
- `smoke` 只放宽「证据强度」，[禁止] 放宽安全红线（共享块见 `../../_shared/references/safety-redlines.md`）；[禁止] 以档位为由**跳过**核对步——「不跑」只由三态的「不适用（无关联 change）」承载。

## 指针索引（判据正文的唯一落点）

| 主题 | 权威 |
|------|------|
| 安全地板（入口 / 目标机写权 / 不可逆 / 删除判据） | `../../_shared/references/safety-redlines.md` |
| 门禁三件套 / 长动作异步 / 内容面路由 / 标准分工 / 引擎边界 | `../../_shared/references/closeout-orchestration.md` §一–§五 |
| 验证步骤身份 / 偏序 / 前置闭包 / 失败即停 / 证据产出点 | `../../_shared/references/verification-pipeline.md` |
| 语义判据 / findings schema / 建议处置 | `../../_shared/references/gate-rubric.md` |
| 层定义 / 义务 / 证据形状 / 指纹 | `../../../norms/core/AGENTS-test.md` §1.1 / §1.2 / §1.3。证据与执行见 `../../../norms/flow/AGENTS-test-flow.md` §1.2 / §2.2 / §2.3 |
| 三件套齐备与对齐 / 纯文档豁免 / 报告落点 | `../../../norms/core/AGENTS-docs.md` §1.8 |
| 迭代↔change 绑定 | `../../../norms/flow/AGENTS-workbench.md` §六 |
| 部署接口 / 目标机目录 / 就绪三态 / 机器取值口径 | `../../../norms/flow/AGENTS-deploy.md` §二 / §三 / §五 / §七 / §八 / §九 / §10.1 |
| 回收判据与四态账（含会话交接 5+1） | `../../_shared/references/reclaim-contract.md` §一 / §二 / §三 |
| 对象类型 / 动作 / 阶段 owner | `../../_shared/references/lifecycle-object-contract.md` |
| 运行时裁决基础 / 产物必达 | `../../_shared/references/base-definition.md` §二 |
| 报告结构 | `../../_shared/templates/qualify-report.md`、`../../_shared/templates/test-report.md` |
| 台账 schema / 记法 | `../../../dev-notes/issues.md`、`../../_shared/references/ledger-contract.md` |

**最后更新**：2026-12-09
**版本**：2.12
**相关文件**：../SKILL.md（执行步骤）、`../../_shared/references/closeout-orchestration.md`（编排事实）、`../../_shared/references/verification-pipeline.md`（执行偏序）、`../../../norms/flow/AGENTS-deploy.md`（部署接口）、`../../../norms/core/AGENTS-test.md`（§三 计划 / 证据）、`../../../norms/core/AGENTS-docs.md`（§1.8 分层）
