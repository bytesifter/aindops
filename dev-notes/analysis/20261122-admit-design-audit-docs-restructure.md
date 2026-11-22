# 设计文档体系审计报告（2026.11.22 docs-restructure 准入时刻内容面）

> 审计方式：and-design-audit skill（规范驱动 · AI 语义判定 · 只读不自动修）。判定标准全部于审计执行时从规范文本运行时抽取，每条必引规范依据。报告结构以 `skills/_shared/templates/design-audit-report.md` 为唯一权威（§2 固定列表）；§4-§7 为证据与抽取模型附录。

## 0. 审计身份（entry_fingerprint）

| 项 | 值 |
|---|---|
| branch | `feature/docs-restructure` @ `2aa18de7`（工作区干净） |
| worktree | `D:\code\andops\.agents\worktrees\docs-restructure`（feature 树，含本轮未合并变更） |
| host | `LAPTOP-54A5IK37` |
| session | `audit-design`（子代理名；宿主 session-uuid 未映射到本报告落点，按缺映射口径如实记录） |
| 审计对象 | 本轮迭代 `2026.11.22-docs-restructure` 迁移后的设计文档体系（docs 类型收敛 / contracts 迁移 / 技术方案迁 `<topic>/` / 新增 product-philosophy / 双 README 改版） |
| 只读声明 | 未修改审计对象树任何文件；本报告为本轮运行产物，落 master `dev-notes/analysis/`（调用方指定路径） |

## 1. 总判定

**黄**：本轮迁移的落点改造全部命中规范定义（契约 / 技术方案 / 概念三处迁移位置关全绿），但迁移后的技术方案五篇存在两处规范组成与义务未满足（缺「决策摘要」、未以章节引用上游架构），一处迁入 `dev-notes/host/` 的目录命名与布局不符（自标待定），另有一项必备架构篇目存量缺口（F-41 在册）；门禁未触发（规范模型完备，无冲突 / 空缺）。

## 2. 文档审计报告（模型完备时）

| 关 | 文档 | 判断 | 规范依据 | 现状 | 修改方向 |
|----|------|------|---------|------|---------|
| 位置 | `docs/reference/contracts/`（9 文件，自 `docs/architecture/contracts/` 迁入） | 通过 | `norms/AGENTS-docs.md` §1.2「契约类文档落点」（本轮 v3.9 新增条款）+ §1.8 层 2 | 9 文件全部落 `docs/reference/contracts/`；`docs/architecture/` 已无 contracts 残留；[禁止] 计入 architecture 条款合规 | 无需动作 |
| 位置 | `docs/technical/<topic>/README.md` ×5（自平铺 `docs/technical/<name>.md` 迁入） | 通过（落点） | `norms/AGENTS-docs.md` §1.7 + `norms/AGENTS-project.md` §6.3 | 5 主题（assessment / mode-system / norm-ownership / report-renderer / shared-engine）均为 `<topic>/README.md` 形态；live docs 无旧平铺形态引用 | 落点合规；结构与内容缺陷见下两行 |
| 位置 | `docs/concepts/product-philosophy/README.md`（新增） | 通过 | `norms/AGENTS-docs.md` §1.3（落点 `docs/concepts/<topic>/`）+ §1.8 层 2 | 落点正确；主题目录一层子目录形态 | 无需动作 |
| 位置 | `docs/charter.md` / `docs/architecture/` / `docs/getting-started/` / `articles/` | 通过 | `AGENTS-project.md` §6.3 + `AGENTS-docs.md` §1.1/§1.2/§1.8 层 1-2 | charter / 架构族 / getting-started（无条件必建）齐备；`articles/` 存在（8 篇）；`api-reference/`、`developer-guide/`、`assets/` 按项目现状条件不满足（零工作负载无 API 文档、无开发贡献独立篇、无静态资源） | 无需动作 |
| 位置 | `dev-notes/host/windows-frontdoor/frontdoor-nginx.md`（本轮自 `docs/user-guide/windows-nginx-frontdoor.md` 迁入） | 不合规 | `norms/AGENTS-docs.md` §1.8（`dev-notes/host/<hostname>/`，按主机一目录）+ `norms/agents-defaults.yaml` layout.dev_notes | 目录名 `windows-frontdoor` 为主题标签非主机名；同层既有 `LAPTOP-54A5IK37/` 为主机名目录；文件头自标「host 标签待定，收敛为实际 `<hostname>` 时再迁」；文件内容确为主机运行证据（落 host 层正确，且迁出 docs/ 同时消除了原 docs 页违反 §1.4 环境无关的内网地址 / 个人路径） | 按 §1.8 必须：host/ 下按主机一目录（`<hostname>`）落位；规范未规定「待定」形态的处置（文件自标收敛时再迁），处置时点由人定 |
| 位置 | `docs/architecture/`（类型覆盖） | 不合规（存量） | `norms/AGENTS-docs.md` §1.2 架构文档类型枚举（业务 / 应用 / 部署 / 数据 / 技术 标注必备） | 现有篇目可映射：应用(system-model) / 部署(deployment) / 技术(technology) / 集成与开放(compatibility，可选)；必备的**业务、数据**两类型无对应篇目；缺口 F-41③ 在册，本轮概念文档附录 A（「business / data 仍缺」）与 2026-11-17 治理报告均已声明；本轮迁移未承接、范围也未宣称承接 | 按 §1.2 架构类型枚举，业务 / 数据为必备类型；承接方式属设计决策，规范未规定改法（引枚举原文，不发明） |
| 结构 | `docs/technical/<topic>/README.md` ×5 | 不合规 | `norms/AGENTS-docs.md` §1.7（README.md = 方案总览（**含决策摘要**）） | 5 篇均为主题总览，但均无「决策摘要」组成；docs/technical 全域「决策」零命中；关键决策散布正文（如 mode-system §4「环不是 mode 类型」「mode 层长期保留」） | 按 §1.7 必须：README 为含决策摘要的方案总览——补集中「决策摘要」组成 |
| 结构 | 概念文档 / 契约族 / docs 地图 / charter / 页脚 | 通过 | `AGENTS-docs.md` §1.3/§1.4 + 根 AGENTS.md §六.2 | 概念文档机制型骨架四段（结构性矛盾→必要形态→代价→边界）+ 头部声明行「真值锚：精确端」+ 附录衰减率条款（失效顺序 符号 > 行号 > 取值）；契约族 README 导航 + 权威分层结构完整；docs 地图 §4 树与磁盘逐项一致；docs/ 32 篇页脚「最后更新 + 版本」全齐（32/32）；无 `---` 分隔线、标题层级递增、代码块均标注语言 | 无需动作 |
| 内容 | `docs/technical/<topic>/README.md` ×5 | 不合规 | `norms/AGENTS-docs.md` §1.7（每篇[必须]引用其上游架构文档**章节**）+ `AGENTS-project.md` §6.3（引用上游架构章节） | `norm-ownership`、`report-renderer` 两篇无任何上游架构文档引用；`assessment`、`shared-engine`、`mode-system` 三篇仅页脚「相关文件」或「不覆盖」处文件级引用 `system-model.md`，均无章节锚；对比同树契约投影（loop.md → system-model §3）与概念文档（system-model §3/§10、compatibility §7/§8）已建立章节锚惯例 | 按 §1.7 必须：每篇引用其上游架构文档章节（带 §锚指到具体节） |
| 内容 | 概念文档 / 契约投影 / 双 README / 链接与环境无关 | 通过 | `AGENTS-docs.md` §1.3/§1.4/§1.5 + §2.2 检查清单 | 概念文档出处闸门（正文断言 ①②③ 三类标注）+ 精确端版本戳 + as-of 台账合规；契约页权威指针（skills references / system-model §3）均为引用不复述；根 README 简介 / 特性 / 快速开始齐备（§1.1），`<本仓库>` 等占位符合环境无关；docs/ 全域内网地址 / 主机名 / 个人路径 grep 零命中；全部外链与相对链接目标经核验存在（含 articles 8 篇、skills references 10 份契约、report.py、check_skill_contracts.py、skill-map §4 锚）；`getting-started/installation.md` 页脚 1.0.0 经提交史核实语义合规（末次内容变更属 1.0.0 发布，2026-11-20 仅元数据刷写）；全文简体中文 | 无需动作 |

## 3. 计数与口径

- 不合规 **4** 条：本轮迁移直接引出 2 条（技术方案缺决策摘要、缺上游章节引用）、本轮迁入落点 1 条（host 目录命名）、存量在册 1 条（业务 / 数据必备架构缺篇目，F-41③）。
- 通过项覆盖位置 / 结构 / 内容三关（上表通过行），含本轮迁移主目标的三处落点全绿。
- 规范门禁未触发：Step 1 抽取模型完备（见 §4），未中断。
- 报告不引入严重度 / 优先级分级，不发明规范未给出的豁免；修改方向保留规范自身语气。

## 4. Step 1 文档模型抽取（门禁自检：完备，未触发冲突 / 空缺）

| doc_type | location（模态） | structure | content | 规范依据 |
|---|---|---|---|---|
| charter 愿景 | `docs/charter.md`（无条件必须） | 回答为什么做 / 是什么 / 做到哪 / 还差什么 | 逐层比上层具体；不承载规则 | `AGENTS-project.md` §6.3；`agents-defaults.yaml` layout.docs |
| 架构 | `docs/architecture/`（链强制落点） | 类型枚举：业务/应用/部署/数据/技术必备，安全/集成可选；单篇按枚举含相应组成 | 族整体覆盖系统概览/组件/数据流/部署说明；枚举外不属架构 | `AGENTS-docs.md` §1.2 + §2.3；`AGENTS-project.md` §6.3 |
| 技术方案 | `docs/technical/<topic>/README.md` + 按需 `<detail>.md`（升级迭代必须层） | README = 方案总览（含决策摘要）；复杂方案按需拆篇单一主题 | 每篇必须引用上游架构文档章节；不得以 change design 充当 | `AGENTS-docs.md` §1.7；`AGENTS-project.md` §6.3 |
| 契约类投影 | `docs/reference/contracts/`（有契约文档则必须；[禁止] 计入 architecture） | 导航 + 每族权威 / 消费者 / 边界 | 指针引用权威（skills references），不复述正文 | `AGENTS-docs.md` §1.2（本轮 v3.9 新增） |
| 参考文档 | `docs/reference/`（按有无决定） | 查表型（环 / 对象 / 矩阵 / schema / skill 清单） | 详尽参数与 API，只查表不叙事 | `AGENTS-docs.md` §1.2 + §1.3 + §1.8 层 2 |
| 概念文档 | `docs/concepts/<topic>/`（按有无决定） | 机制型 / 解释型 / 对比型骨架按主题选；头部声明行 `真值锚：不朽端/精确端`；同主题多篇声明终点 | 出处闸门三类；不朽端禁状态断言 / 精确端版本戳 + 衰减率条款；机制论证可复算 | `AGENTS-docs.md` §1.3 |
| 教程 / 入门 | `docs/user-guide/`、`docs/getting-started/`（后者无条件必建） | 步骤说明、代码示例、预期结果 | 5 分钟上手（入门） | `AGENTS-docs.md` §1.2/§1.3/§2.3 |
| API / 开发贡献 / 静态资源 | `docs/api-reference/`、`docs/developer-guide/`、`docs/assets/`（按有无决定） | — | — | `AGENTS-docs.md` §1.2；layout.docs |
| 宣传文章 | `articles/`（有宣传文章则必须） | kebab-case 命名 | 权威 `norms/AGENTS-article.md`（触发层） | `AGENTS-docs.md` §1.2 + §1.8 层 1 |
| 主机运行证据 | `dev-notes/host/<hostname>/`（有主机治理动作则必须） | 按主机一目录 | 主机治理运行证据 | `AGENTS-docs.md` §1.8；layout.dev_notes |
| 根入口 | `README.md`/`AGENTS.md`/`LICENSE`/`.gitignore`（无条件必须）；CONTRIBUTING 等推荐 | README：简介、特性、快速开始 | 指针式入口 | `AGENTS-docs.md` §1.1 + §2.3 |

交叉比对结论：同一落点在 `AGENTS-docs.md` §1.2 / §1.8 / `AGENTS-project.md` §6.3 / `agents-defaults.yaml` layout.docs 四处说法一致（charter / architecture / technical 四处齐备）；本轮规范修订（v3.8→3.9）在 §1.2 与 §1.8 同步新增 `reference/`，无「两个规范说法不一」的冲突；各文档类型均有明确落点，无空缺。**门禁未触发，进入三关。**

## 5. 规范侧与声明面观察（不触门禁的事实记录，供人工复核）

1. `norms/agents-defaults.yaml` layout.docs 未列 `reference/`：`AGENTS-docs.md` §1.2 称「完整布局见 layout.docs」，本轮 §1.2/§1.8 正文已新增 `reference/`，但 layout.docs（本轮未改）缺该行——正文已定义落点，无冲突 / 空缺，属默认值文件滞后事实。
2. `openspec/config.yaml` context「参照系」行未随迁移更新：仍只列 `charter.md / architecture/ / user-guide/`，本轮新落点 `technical/`、`concepts/`、`reference/contracts/` 未反映。该行自称「指针式，不承载规则」，规范未给其完备性义务（`AGENTS.md` §六.8 只规定项目特定信息的存放位置）——声明滞后事实，是否补齐由人定。
3. `docs/README.md` §2 类型投影表将 technical 投影为「参考 / 教程」：`AGENTS-docs.md` §1.7 中技术方案为独立产物类型（不在 §1.3 六类型表内）；charter 行已自标「待裁决」而 technical 行未标——投影口径事实，需人工确认。
4. 迭代 `README.md` 页脚含 `**分支**：feature/docs-restructure` 行：v3.9 §1.8 已删除该身份锚（读入忽略、不回改）——新迭代目录写入该行属事实记录，规范无 [禁止] 表述。
5. 本报告落盘路径为调用方指定（`dev-notes/analysis/` 顶层单文件），与 `AGENTS-docs.md` §1.8 / layout.dev_notes 的 `analysis/<YYYYMMDD>-<主题>/report.md` 形态不同——按用户明确指令执行（冲突处理最高优先级），事实记录随报告入库。

## 6. 证据指针

- 基线与迁移清单：`git -C <feature worktree> rev-parse HEAD` → `2aa18de7`；`git diff master...HEAD --name-status`（R 系迁移 15 文件、A 新增概念文档与三 change、M 规范与双 README）。
- 规范修订：`git diff master...HEAD -- norms/AGENTS-docs.md`（§1.2 加 `reference/` 与契约类落点条款、§1.8 层 2 加 `reference/`、元数据 3.8→3.9）。
- 迁移后落点：`docs/reference/contracts/`（README+8 页）；`docs/technical/{assessment,mode-system,norm-ownership,report-renderer,shared-engine}/README.md`；`docs/concepts/product-philosophy/README.md`；`docs/architecture/` 现存 4 篇 + README（无 contracts 残留）。
- live docs 无旧形态：grep `architecture/contracts` 与 `technical/[a-z-]+\.md` 在 `docs/` 与根 README 零命中（命中全在 `openspec/changes/`（含归档）与 `dev-notes/` 历史记录，属时间点快照不回改）。
- 结构 / 内容证据：`docs/technical` 全域 grep「决策」零命中；5 篇 README 上游引用形态（`norm-ownership/README.md` 全文无 architecture 引用；`mode-system/README.md:7,102` 仅文件级）；`docs/reference/contracts/loop.md:5`（system-model §3 章节锚对照样例）；`docs/architecture/system-model.md:31,151`（§3/§10 锚存在）；概念文档声明行 / 衰减率条款（`docs/concepts/product-philosophy/README.md:3,54`）；页脚 32/32（grep `^\*\*最后更新\*\*` 与 `^\*\*版本\*\*`）；docs 环境无关零命中（grep `192\.168\.|nip\.io|:\\Users|:\\Program|LAPTOP-` in docs/）；`installation.md` 页脚史（`git show 1b133742 -- docs/getting-started/installation.md` 仅元数据改动）。
- host 落点：`dev-notes/host/windows-frontdoor/frontdoor-nginx.md:3`（自标「host 标签待定」）；同层 `dev-notes/host/LAPTOP-54A5IK37/` 为主机名目录对照。
- 存量缺口在册：`dev-notes/governance/20261117-084535/report.md:168-169`（F-41 三条设计缺陷，本轮修复其中落点两条）；概念文档附录 A 1.3.0 行「business / data 仍缺」。
- 迭代层：`dev-notes/feature/2026.11.22-docs-restructure/README.md`（批次 / change 清单 / 内容面 mixed / 非纯文档从严声明，与 diff 相符）。

## 7. 结论口径说明

- 本报告为**文档审计报告**（Step 1 模型完备）；规范冲突 / 空缺门禁未命中，故无「规范中断报告」。
- 审计只报事实与基于规范的修改方向，未修改审计对象任何文件；结论供准入决策人复核，不代行修复。

**最后更新**：2026-11-22
**版本**：1.3.0
**相关文件**：`skills/and-design-audit/references/audit-standards.md`（判定权威源）、`skills/_shared/templates/design-audit-report.md`（报告结构权威）、`norms/AGENTS-docs.md`（本轮 v3.9，结构契约）
