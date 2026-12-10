# 设计文档体系审计报告（准入时刻 · design 面）

## 0. 入口指纹与审计范围

| 项 | 值 |
|---|---|
| 时间 | 2026-12-10 09:29 +08:00（Asia/Shanghai） |
| entry_fingerprint | worktree=`D:\code\andops\.agents\worktrees\naming-term-convergence` / branch=`feature/naming-term-convergence` / host=`LAPTOP-54A5IK37` / session=`N/A（子代理会话，宿主未暴露）` |
| 审计对象 | 本 worktree 的设计文档体系（项目根 = 当前工作目录）；范围 = 顶层规划层 `docs/` 的设计文档面 + 根 `AGENTS.md` 入口 |
| 本轮改动命中 | `git diff --name-status master...HEAD -- docs` → `M docs/architecture/system-model.md`、`M docs/reference/objects.md` |
| 适用性结论 | **命中**：本轮 `docs` 面被触碰（2 篇设计文档有内容改动），design 面按 `closeout-orchestration.md` 内容面路由适用；非「不适用」 |
| 范围边界 | `articles/` 为对外层宣传文章、非设计面，不在三关对象；`dev-notes/` 为迭代层、`openspec/` 为落地层，均非设计文档体系对象（后者由 `aind-upstream-audit` 负责） |
| 审计方式 | `aind-design-audit`：运行时从规范文本抽取文档模型 → 位置 / 结构 / 内容三关 AI 语义判定；只读，不自动修 |
| 只读声明 | 未执行任何 git 写动作；未修改任何被审文件；唯一落盘 = 本报告（`temp/` 已在 `.gitignore` 中） |

与本次准入的衔接：迭代 `dev-notes/feature/2026.12.09-naming-term-convergence/README.md` 页脚 `**内容面**：mixed`；其 `test-reports/qualify-report.md` 已诚实标注准出侧内容面语义审计（norm / design / implementation）未跑，本报告补跑 design 面。

## 1. 一行结论

**结论：不通过（三关非全绿；门禁未触发）**。位置关通过；结构关不合规（技术方案 5 篇缺「决策摘要」）；内容关不合规（6 类：技术方案 5 篇缺章节级上游架构引用、6 篇页脚版本越界、2 篇示例含个人绝对路径、system-model 术语同词异义、3 篇术语面残留、skill-map/system-model 计数与占位滞后）。本轮 2 篇改动方向自洽：`objects.md` 完成；`system-model.md` 的「载体」收敛未闭合（§7 改「承载形态」与 §2/§3/§56 的旧定义冲突）。不合规项含存量在册（F-154 / F-111 同族 / F-88 残留 / F-106 与 F-148 同族），不发明规范未给出的豁免。

## 2. 三关判定板

| 关 | 判定 | 依据 | 说明 |
|---|---|---|---|
| 位置关 | **通过** | `norms/core/AGENTS-docs.md` §1.2 / §1.7 / §1.8 层 2；`norms/core/AGENTS-project.md` §6.3；`norms/agents-defaults.yaml` `layout.docs` | 规范定义的设计类全部在位：charter、architecture（业务 / 应用 / 部署 / 数据 / 技术）、technical（5 主题）、reference（含 contracts）、concepts、getting-started（无条件必建）、user-guide；`api-reference/` / `developer-guide/` / `assets/` 按「有无」条件不满足，不判缺失 |
| 结构关 | **不合规** | `norms/core/AGENTS-docs.md` §1.7 | 技术方案 5 篇 README 均无「决策摘要」组成；其余类型结构通过或规范未给结构条款；根 AGENTS.md 指针角色待确认（见 §6） |
| 内容关 | **不合规** | `norms/core/AGENTS-docs.md` §1.4 / §1.7；`norms/core/AGENTS-project.md` §6.3；`norms/core/AGENTS-glossary.md` §四；`norms/core/AGENTS-skill.md` §7.2 | 6 类不合规：上游章节引用 / 页脚版本 / 示例绝对路径 / system-model 术语 / 3 篇术语面残留 / 计数与占位滞后；另有 4 项待确认见 §6（M/T 归属 / 根 AGENTS.md 角色 / docs 地图类型投影 / 导航页未定义类型） |
| 门禁 | **未触发** | `aind-design-audit/references/audit-standards.md`「门禁判定标准」 | 文档模型抽取完备；同一文档类型落点在规范间说法一致、均有明确落点；无冲突 / 空缺，进入三关 |

## 3. Step 1 文档模型抽取（门禁自检）

| doc_type | location（模态） | structure | content | 规范依据 |
|---|---|---|---|---|
| 愿景 / 章程 | `docs/charter.md`（细化链强制落点） | 回答为什么做 / 是什么 / 做到哪 / 还差什么 | 参照系与现状；不承载规则 | `AGENTS-project.md` §6.3；`AGENTS-docs.md` §1.8 层 2；`agents-defaults.yaml` `layout.docs` |
| 架构 | `docs/architecture/`（链强制落点） | 枚举类型：业务 / 应用 / 部署 / 数据 / 技术必备，安全 / 集成与开放可选 | 各篇按枚举含相应组成；枚举外不属架构 | `AGENTS-docs.md` §1.2 + §1.8 层 2；`AGENTS-project.md` §6.3 |
| 技术方案 | `docs/technical/<topic>/README.md`（升级类 change 必须层）+ 按需 `<detail>.md` | README = 方案总览（含决策摘要）；复杂方案按需拆篇、单一主题 | 每篇 [必须] 引用其上游架构文档章节；不得以 change design 充当 | `AGENTS-docs.md` §1.7；`AGENTS-project.md` §6.3 |
| 契约类投影 | `docs/reference/contracts/`（有契约文档则必须；[禁止] 计入 architecture） | 导航 + 每族权威 / 消费者 / 边界 | 指针引用权威（skills references / norms），不复述正文 | `AGENTS-docs.md` §1.2（契约类文档落点） |
| 参考文档 | `docs/reference/`（按有无决定） | 查表型（环 / 对象 / 矩阵 / schema / skill 清单） | 详尽参数与 API，只查表不叙事 | `AGENTS-docs.md` §1.2 + §1.3 + §1.8 层 2 |
| 概念文档 | `docs/concepts/<topic>/`（按有无决定） | 三型骨架按主题选；头部声明行 `真值锚：不朽端 / 精确端` | 出处闸门三类；不朽端禁状态断言 / 精确端版本戳 + 衰减率条款 | `AGENTS-docs.md` §1.3 |
| 教程 / 入门 | `docs/user-guide/`、`docs/getting-started/`（后者无条件必建） | 步骤说明、代码示例、预期结果 | 入门文档 5 分钟上手 | `AGENTS-docs.md` §1.2 / §1.3 / §1.8 层 2 |
| 根入口 | `AGENTS.md` / `README.md` / `LICENSE` / `.gitignore`（无条件必须） | 根 `AGENTS.md` 指针式、精简；README 简介 / 特性 / 快速开始 | 指向权威源，不复制权威源内容 | `AGENTS-docs.md` §1.1；根 `AGENTS.md` §三 |

交叉比对结论：同一落点在 `AGENTS-docs.md` §1.2 / §1.7 / §1.8 / `AGENTS-project.md` §6.3 / `agents-defaults.yaml` `layout.docs` 五处说法一致；各规范定义类型均有明确落点。文档地图 / 架构族导航 / 契约族导航三类导航页在规范中无独立类型定义，按「未定义类型」标注待人工确认（见 §6），不构成落点空缺门禁。

## 4. 文档审计报告（模型完备时）

| 关 | 文档 | 判断 | 规范依据 | 现状 | 修改方向 |
|---|---|---|---|---|---|
| 位置 | 架构族：`system-model.md` / `deployment.md` / `data-model.md` / `technology.md` / `compatibility.md` | 通过 | `AGENTS-docs.md` §1.2 枚举 + §1.8 层 2；`AGENTS-project.md` §6.3 | 业务 / 应用由 system-model 承载（五环 = 业务流程、§3/§9 = 组件与编排）；部署 / 数据 / 技术分篇在位；集成与开放由 compatibility（可选）在位；安全（可选）未建 | 无 |
| 位置 | 技术方案 5 主题（assessment / mode-system / norm-ownership / report-renderer / shared-engine） | 通过 | `AGENTS-docs.md` §1.7 | 5 个 `<topic>/README.md`；`docs/technical/` 无平铺旧形态 | 无 |
| 位置 | `docs/charter.md`、`docs/getting-started/`、`docs/reference/`、`docs/reference/contracts/`、`docs/concepts/`、`docs/user-guide/` | 通过 | `AGENTS-docs.md` §1.2 / §1.8 / §6.3；`agents-defaults.yaml` `layout.docs` | charter 在位；getting-started 无条件必建在位；reference 与 contracts（9 文件）在位且不属 architecture；concepts 1 篇在 `<topic>/`；user-guide 3 篇；条件目录按有无不判缺失 | 无 |
| 结构 | 技术方案 5 篇 README | **不合规** | `AGENTS-docs.md` §1.7（README = 方案总览（含决策摘要）） | 5 篇均无「决策摘要」组成；`docs/technical` 全域检索「决策」= 0；关键决策散在正文（如 mode-system §2 / §4） | 按 §1.7 必须：README 为含决策摘要的方案总览，补集中「决策摘要」组成 |
| 结构 | 架构族 5 篇 | 通过 | `AGENTS-docs.md` §1.2 | system-model 含五环 / 对象 / 权限 / 接口 / 扩展缝；deployment 含拓扑 / 环境 / 运行时依赖；data-model 含模型 / 存储 / 流转；technology 含技术栈 / 检查器；compatibility 含 Port / Adapter / 矩阵 / 版本 | 无 |
| 结构 | 概念文档 / 契约族 / reference / charter / guides | 通过（规范未给结构条款的按格式与体例） | `AGENTS-docs.md` §1.3 / §1.4 / §1.8 | 概念文档机制型骨架四段（结构性矛盾 → 必要形态 → 代价 → 边界）+ `真值锚：精确端`；契约族导航 + 权威分层；docs 页脚齐；无 `---`、标题层级递增、代码块均标语言 | 无 |
| 内容 | 技术方案 5 篇 | **不合规** | `AGENTS-docs.md` §1.7（每篇 [必须] 引用上游架构文档**章节**）+ `AGENTS-project.md` §6.3 | `norm-ownership` / `report-renderer` 全文零 architecture 引用；`assessment` / `shared-engine` / `mode-system` 仅页脚或「不覆盖」处文件级引用 `system-model.md`，均无 § 锚 | 按 §1.7 必须：每篇引用其上游架构文档章节（带 § 锚；对照契约 `loop.md` → system-model §3 的既有章节锚惯例） |
| 内容 | 页脚版本 6 篇 | **不合规** | `AGENTS-docs.md` §1.4（`docs/**` 页脚 `版本` = 该文档生效的产品版本 `<主>.<次>.<补>`） | `getting-started/installation.md` 1.1.0、`reference/norm-map.md` 1.0.0、`reference/contracts/norm-ownership.md` 1.4.0、`reference/contracts/README.md` 2.0.0、`technical/norm-ownership/README.md` 2.0.0、`user-guide/project-owner.md` 2.2.0；与当前产品版本 1.3.0 / 末次内容变更所属发布不一致；其中 contracts/README、technical/norm-ownership、reference/norm-map 的「最后更新」也落后于末次改动提交（见 §8 证据） | 按 §1.4 必须：版本改写为该文档最后一次内容变更所属发布的产品版本（当前 1.3.0）；2.x 旧名按 `compatibility.md` §7 历史 tag 映射解析，不复用为页脚；按根 `AGENTS.md` §六.2 同步「最后更新」 |
| 内容 | `getting-started/installation.md`、`getting-started/quick-start.md` | **不合规** | `AGENTS-docs.md` §1.4（文档环境无关；[禁止] 个人目录绝对路径；示例中的同类取值 [必须] 使用占位符） | 示例含 `D:/code/andops` 个人目录绝对路径（installation L14 / L17；quick-start L9），未用占位符 | 按 §1.4 必须：改占位符（如 `<本地路径>`）；同页已用 `<团队 AINDops 仓库地址>` 的占位惯例 |
| 内容 | `docs/architecture/system-model.md` | **不合规** | `AGENTS-glossary.md` §四（[必须] 一术语一概念；同词多义 [必须] 以承载对象限定区分；[禁止] 裸用同词）；`AGENTS-skill.md` §7.1 | 本轮 §7 将 skill / entry / CLI 命名为「承载形态」（L104 / L115 / L122）；但 §3 L48 的「承载形态」列指三部分落点（含入口动词 / 引擎脚本 / 声明面），§56 仍称「载体」是 §2 的正式术语（skill / entry / CLI）；同篇出现「承载形态」两外延与 skill / entry / CLI 两名，另有 L13 / L29 / L30 / L46 / L54 / L128 / L147 的「载体」用法 | 按 §四 必须：一术语一概念、同词多义以承载对象限定区分；§7 的 skill / entry / CLI 与 §3 / §56 的三部分落点需分名。规范未给第二个名，具体分配由人裁（本报告不发明）；本轮不得记为已收敛 |
| 内容 | `docs/reference/skill-map.md`、`docs/user-guide/operator.md`、`docs/reference/contracts/reclaim.md` | **不合规** | `AGENTS-glossary.md` §四 | `skill-map` L72「已合并载体 / 载体回收」、L113-114「交付载体」；`operator` L35「已合并载体」；`reclaim` L28「所有载体」——裸称或仅状态限定，缺承载对象限定；`reclaim` L16「已合并载体残留」为交接面冻结节名（§11.2 / 测试硬绑），不在本条 | 按 §四 必须：以承载对象限定（迭代载体 / 交付对象 / 所有对象类等既有词，不造新词）；冻结面保留原样 |
| 内容 | `docs/reference/skill-map.md`、`docs/architecture/system-model.md` | **不合规** | `AGENTS-skill.md` §7.2（skill × mode 清单唯一投影为 `mode-matrix.md`；[禁止] 维护第二份计数）；`AGENTS-docs.md` §1.3（参考文档 = 详尽参数） | 目录实况与 `mode-matrix.md` L5 均为 29；system-model L58 / L150 仍写 28；skill-map L96 写「不计入 28」而 L98 / L132 为 29，自相矛盾；skill-map §4 L140 / §6 L174 / L189 仍称迭代 abandon / D-22「待立项」，而 §3 L107 与 `skills/aind-feature-abandon/` 已建 | 按 §7.2 以 `mode-matrix.md` 为唯一投影：28 → 29（或去计数只留指针）；skill-map 的 abandon 占位行按目录实况移出 / 更新；同族 F-106 / F-148 在册 |
| 内容 | 概念文档 / 契约投影 / reference 其余 / docs 地图 / charter / guides / 链接 / 语言 | 通过 | `AGENTS-docs.md` §1.3 / §1.4 / §1.5 / §1.8 | 概念文档出处闸门 ①/②/③、精确端版本戳、as-of 台账与衰减率条款齐；契约页只做指针不复述；全部相对链接可达（含 34 篇 docs）；无主机名 / 内网地址 / 会话 id（§4「示例路径」条的 `D:/` 除外）；中文撰写、无 SHALL / MUST、无 `---`、代码块语言齐、页脚「最后更新 / 版本」34/34 齐；`docs/README.md` §4 树与磁盘一致、§5 状态「已建」与文件存在一致（类型投影另列待确认） | 无 |

## 5. 本轮改动复核（design 面命中的 2 篇）

### 5.1 `docs/architecture/system-model.md`

- **本轮改动**：§7 标题 `mode / contract / carrier` → `mode / contract / 承载形态`；图示 `Carrier` → `承载形态`；bullet `carrier` → `承载形态`；页脚「最后更新」2026-11-24 → 2026-12-09（版本 1.3.0 未变）。
- **与规范 / 上层设计**：`AGENTS-skill.md` §7.1 的 `承载形态` 确为 skill 包 / entry / CLI；移除英文 `carrier` 与 `AGENTS-glossary.md` §四「本体系 `carrier` 只指测试执行载体」的收敛方向一致；**但** §7 新增的「承载形态」与 §3 L48 的「承载形态」列（三部分落点，含引擎脚本 / 声明面）同词不同外延（本轮新增的同词异义）；且 §56 仍以「载体」为 §2 的正式术语（skill / entry / CLI），同一概念在中文上仍两名（F-88 旧名未闭合），本轮只收回英文 `carrier`，未完成中文术语收敛。
- **判断：不合规（本轮新增同词异义 + 英文义收回后的中文旧名未同步）**。依据：`AGENTS-glossary.md` §四（[必须] 一术语一概念 / 同词多义以承载对象限定区分）。修改方向：按 §四 必须分名；规范未给第二个名，改法属上层设计裁决（报告不发明）。本轮不能以「承载形态」单点改名记为术语收敛完成。

### 5.2 `docs/reference/objects.md`

- **本轮改动**：§7 L81 `owner：aind CLI（carrier）` → `owner：aind CLI（承载形态）`；页脚「最后更新」2026-11-29 → 2026-12-09（版本 1.3.0 未变）。
- **与规范 / 上层设计**：`aind` CLI 是 `AGENTS-skill.md` §7.1 的承载形态（CLI）；与 system-model §7 改动后的命名一致；全文无 `carrier` 残留；对象登记 / 生命周期仍指回 `lifecycle-object-contract.md`（A / B / C 三表）。
- **判断：通过**。但它的「承载形态」依赖 system-model §7 的消歧；system-model 未闭合前，该词的体系含义仍有歧义（见 5.1）。非本条文档不合规。

### 5.3 综合

- 2 篇改动方向一致：英文 `carrier` 退场、中文 `承载形态` 入位；`objects.md` 完成，`system-model.md` 只改 §7、未处理 §2 / §3 / §56 的旧命名，形成同文档双名与同词双义。
- 与「载体五义收敛」的迭代目标对照：本轮 docs 面只命中这 2 篇，未覆盖 docs 面其余术语面残留（§4「skill-map / operator / reclaim」术语条）；因此 docs 面不能记为「术语面 100% 覆盖」。
- 与准入的关系：本轮 2 篇改动本身不改变设计事实（只改命名与页脚），但 system-model 的同词异义属本轮新增、英文义收回后的中文旧名未同步为存量；其余为存量。

## 6. 待确认项

| 关 | 文档 | 判断 | 规范依据 | 现状 | 待确认点 / 修改方向 |
|---|---|---|---|---|---|
| 内容 | `docs/architecture/system-model.md` §5；`docs/reference/objects.md` §2 / §6；`norms/core/lifecycle-object-contract.md` §二 / §四 | 待确认 | `lifecycle-object-contract.md` §二 A 表（`ledger-entry` 只列 `F-xx` / `D-xx`，`requirement` 只列 `D-xx`）+ §四（C 行 `object_type` [必须] 在 A 表） | system-model §5 治理对象 = 问题 F / 需求 D / 优先级；objects.md §2 / §6 增列里程 M / 任务 T；A 表未收 M / T。三处不对齐，规范未定义 M / T 的 lifecycle object_type | 需人工裁决：M / T 是该补入 A 表成为生命周期对象，还是仅属台账行类型、objects.md 的治理对象不应混入 A 表外的类型；规范未规定，报告不发明 |
| 结构 | 根 `AGENTS.md` | 待确认 | 根 `AGENTS.md` §三（程序项目根 AGENTS.md 须为指针式、[禁止] 复制权威源内容、保持精简）+ §2.2（核心层 `./AGENTS.md` = 路由表 + 体系宪法） | 根 `AGENTS.md` 164 行，含完整路由表与体系宪法，非指针式；但本仓是规范源仓，该文件同时是 core 层路由正文，规范未明确源仓是否受 §三 约束 | 需人工裁决：源仓根 `AGENTS.md` 是否适用 §三；若适用，按 §三 改指针式并把路由 / 宪法留在 core 文件；若源仓豁免，应在 §三 写明例外。报告不发明豁免 |
| 内容 | `docs/README.md` §2 / §5 | 待确认 | `AGENTS-docs.md` §1.3 六类型表（charter 未列）；§1.7（technical 为独立产物类型） | docs 地图 §2 把 technical 投影为「参考 / 教程」；§5 把 charter 标「§1.3 未列，待裁决」；规范未给 technical 的 §1.3 归属与 charter 的类型身体 | 需人工裁决投影口径（新增类型 / 归入既有类型）；docs 地图只做投影、不发明类型 |
| 位置 | `docs/README.md`、`docs/architecture/README.md`、`docs/reference/contracts/README.md` | 待确认 | `AGENTS-docs.md` §1.2「枚举外类型不属架构」+「未定义文档类型规则」；§1.3 类型表；§1.8 层 2 | 三者为文档地图 / 架构族导航 / 契约族导航，规范未定义「导航页」类型与落点；其内容与链接本身可达 | 按未定义类型规则标注「需人工确认归属（归档 / 迁移 / 新增类型）」；不自行判定归属，不判存在性缺失 |

## 7. 关联在册项（只记录，不改台账）

- `F-154`（技术方案五篇缺决策摘要与章节级上游引用）：本报告 §4 结构 / 内容两条与之同对象；在册，未在本轮修复。
- `F-111`（页脚版本错标）：本报告 §4 页脚 6 处为同判据扩散面；同族 `align-product-tag-naming` 已派发，未在本轮修复。
- `F-88`（`carrier` 同名两义）：本迭代承接；docs 面仅完成 system-model §7 / objects §7 的英文退场，system-model 的中文术语冲突（§4「system-model 术语」条）仍开放。
- `F-106` / `F-148`（计数与示例 / 时点失真）：本报告 §4 skill-map / system-model 计数与占位滞后属同族；F-148 暂缓状态不变。
- `F-42`（内容面适用性先例误用）：本报告以「docs 面被触碰 = design 面命中」实跑，不以「docs 为参照系」判 N/A。

## 8. 证据附录

- **改动面**：`git merge-base master HEAD` = `cb527d790547fa7fbbd0b3a730198c73e3eeb9e5`；`git diff --name-status master...HEAD -- docs` = `M docs/architecture/system-model.md`、`M docs/reference/objects.md`；无新增 / 删除 docs。
- **本轮 diff**：system-model 4 hunk（§7 标题 / 图示 / bullet / 页脚日期）；objects 2 hunk（§7 owner 行 / 页脚日期）；无其他 docs 改动。
- **英文 `carrier` 残留**：`docs` 全域仅 `docs/reference/contracts/evidence.md:33` 的机器读面字段 `carrier`（测试执行载体，冻结面）；被审 2 篇零命中。
- **技术方案义务**：`docs/technical` 全域「决策」检索 = 0；`norm-ownership` / `report-renderer` 全文无 `architecture/` 引用；`assessment` / `shared-engine` / `mode-system` 仅 `system-model.md` 文件级链接（无 `§` 锚）。
- **页脚版本**：`docs/**` 34 篇页脚「最后更新 / 版本」均存在；6 篇版本越界见 §4；`contracts/README` L35、`technical/norm-ownership` L36、`reference/norm-map` L100 的「最后更新」落后于末次改动提交（2026-11-26 vs 2026-11-30 / 2026-12-01）。
- **示例路径**：`getting-started/installation.md` L14 / L17、`getting-started/quick-start.md` L9 含 `D:/code/andops`；docs 全域其余环境敏感取值（主机名 / 内网地址 / 真实会话 id / 个人路径）零命中。
- **计数**：`skills/aind-*/` 目录数 = 29；`docs/reference/mode-matrix.md` L5 = 29；`docs/reference/skill-map.md` L98 / L132 = 29、L96 = 28；`docs/architecture/system-model.md` L58 / L150 = 28。
- **术语面**：system-model L13 / L29 / L30 / L46 / L48 / L54 / L56 / L104 / L115 / L122 / L128 / L147；skill-map L72 / L113 / L114；operator L35；reclaim L28（L16 为冻结节名）。
- **格式 / 链接**：docs 全域相对链接逐条解析，全部可达（含 `docs/README.md` §4 树 34 篇）；无 `---` 水平分割线；标题层级无跳级；代码块均有语言标注；`docs/README.md` §5 状态与文件存在一致。
- **只读复核**：审计全程无 `git add / commit / push / merge / archive / rm`；被审树 `git status --porcelain` 保持审计前状态（本报告在 gitignore 的 `temp/` 内）。

## 规范中断报告（门禁命中时）

**无行——门禁未触发**。本次抽取的文档模型中，各规范定义类型的落点在 `AGENTS-docs.md`、`AGENTS-project.md`、`agents-defaults.yaml` 之间说法一致；无「同一类型落点在两个及以上规范中说法不一」的冲突，也无「某定义类型在规范中无明确落点」的空缺。文档地图 / 架构族导航 / 契约族导航的未定义类型属「需人工确认归属」项（见 §6），不构成本报告的规范中断。

**最后更新**：2026-12-10
**版本**：0.1
