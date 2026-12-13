# AGENTS-audit.md 项目审计规范

> 类型：**规范正文**（core 层）
> 定位：项目审计的对象模型、判定词汇、三维度检查矩阵与循环语义的唯一权威；执行器为 `skills/aind-project-audit/`（运行时抽取本规范矩阵，[禁止] 复述正文）。

## 一、对象模型

### 1.1 三类对象

| 类 | 是什么 | 落点 |
|---|---|---|
| A 架构 | 说要什么：charter、架构/技术文档、规范条款、契约 | `docs/charter.md`、`docs/architecture/`、`docs/technical/`、`norms/`、`docs/reference/contracts/` |
| B 迭代 | 做过什么：归档 change 全集、台账事件流、迭代三件套、git 历史 | `openspec/changes/`、`dev-notes/ledger/`、`dev-notes/feature/`、git 历史 |
| C 代码 | 实际是什么：skill 本体、checker、脚本、CLI | `skills/`、`cli/`、`scripts/` |

- **规范双重身份**：规范文件在 A 侧按「条款内容」读入、在 C 侧按「交付物文件」查结构与元数据；取数时按当前谓词决定读哪一面。
- **取数原则**：三类对象一律解析到 HEAD 累积态；对象被多次迭代触碰时，以最新版本状态参与对拍，[禁止] 审冻结快照。

### 1.2 审计面边界

- 本规范审计对象 = 仓内三对象（A/B/C）。
- **不在审计面**，各有其主：环境面（机器 / ns / 镜像 / 制品，归 `aind-env-*` 流程件）、文章产物（归 `aind-article-validate`）、流程内嵌判定与盘点件（`aind-env-diagnose` / `aind-env-inspect` / `aind-worktree-audit` / `aind-feature-assess`）。
- **审计面入口闭集**：`aind-project-audit`（项目域）+ `aind-article-validate`（文章域）。

### 1.3 要求面与规范基址

- **要求面**：norms 义务条款是维度②（§3.3.2）的判定来源，按指针消费（`文件 §锚`），[禁止] 在行表或判定细则复述义务正文（`AGENTS.md` §六.10）。
- **基址两形态**：
  - **自查形态**：root 含 `norms/core/AGENTS-audit.md` → 规范基址 = 本仓 `norms/`；
  - **指针形态**：root 无规范源 → 经根 `AGENTS.md` 指针声明解析 AINDops 规范源（判据 `norms/core/norm-ownership-contract.md` 基址条款）。
  - 解析失败 → 停相应维度并计入报告「未检查面」，[禁止] 假红（把取数失败当不合规）。
- **适用性**：维度①②两形态通用（对象与义务同一套）；维度③仅自查形态适用（andops 特殊），指针形态整维记「不适用」。

## 二、判定词汇

| 谓词 | 判什么 | 证据形态 |
|---|---|---|
| P1 一致 | 同一问题跨源答案是否相同（A = B？） | 两个答案各带指针（`file:line` / commit） |
| P2 顺序 | 时序与状态迁移是否正确（A→A′ 单调？区间闭环？） | 事件序列 / 提交序列 |
| P3 存在 | 对象 / 链接 / 闭环是否存在 | 存在性扫描结果 |
| P4 界 | 同域两对象关系恰一：重复（同值双写）/ 冲突（互斥）/ 模糊（并列无裁决）/ 越界 | 两份文本 / 两格对照 |

### 2.1 树结构缺陷词族

项目对象组织为主干树：根（charter / 架构）→ 枝（技术方案 / 迭代文档）→ 叶（交付物）。四谓词之外，结构完整性缺陷按以下词族判定；核心判据 = **无父必声明，声明必可指认**（树允许合法断头——占位 / 未建 / 已退役 [必须] 有显式声明承载）。

| 词族 | 判什么 | 判据 |
|---|---|---|
| 孤立 | 节点入度为零 | 活跃面节点无任何入边 且 无占位声明。占位声明闭集：`docs/charter.md` §七 式占位桩；规范正文显式「未实现 / 占位 / 未建」条款；`./norms/core/retired-names.yaml`（已退役即有归属）。白名单豁免形态见 `./norms/agents-defaults.yaml` `audit.tree_view.whitelist` 段（§六.5） |
| 重叠 | 两节点同域双占 | 候选对（共享父节点 ∪ shingle 相似达取值面阈值）经语义判定成立；语义判据锚 = `./norms/core/AGENTS-docs.md` §1.3（同主题切分）。引擎只出候选，判定属语义格 |
| 断层 | 路径断裂 | 父声明存在而子缺失：变更-文档映射行指向的文档缺 / context 声明目录缺 / 树上边断。映射行条件目标缺失为候选（合法未来态，目标可按需创建），语义格按「权威面声称存在而缺失」收紧；锚死链归 P3（link 检查），本词族报「链上缺节点」 |
| 偏离 | 边在、子在、子不符父 | 父修订后子未跟的存量复检；扫描依赖跨轮树快照 diff（快照随每轮审计报告附录落盘，作为下轮基线） |

- **扫描范围**：活跃面 = `norms/`、`docs/`、`skills/`、`cli/`、`deploy/` 与根件（`AGENTS.md` / `README.md`）。排除 `dev-notes/`（B 对象归台账 / 治理线）、`openspec/`（工作台）、`articles/`（文章域，域外排除见本文件 §1.2）与 `.dsh/`（generated-file）。阈值与排除面取值见 `./norms/agents-defaults.yaml` `audit.tree_view` 段（§六.5）。

### 2.2 符合性判定语义

维度②（§3.3.2）的判定词汇是**义务三态**，判定对象 = 项目现实 vs norms 义务：

- **满足** → 判定态 `通过`；
- **违反**（[必须] 未满足或 [禁止] 命中）→ 判定态 `不通过`，[必须] 带证据指针（`file:line` / commit）；
- **不适用**（条款适用条件未命中 / 引擎前提不满足）→ 判定态 `不适用`，记因。

- 义务来源 = 行表条款锚（指针），[禁止] 复述义务正文；语义判定细则按行表所引 face 文件执行。
- 判定态闭集与 rollup 规则的唯一权威 = `skills/aind-project-audit/references/audit-run-standards.md` §四，本节不复述词表。

## 三、检查矩阵

### 3.1 组织

- 矩阵按**三维度**组织，每维回答一个互不重叠的问题：结构健全吗（维度①）／实现满足义务吗（维度②）／规范体系自身一致吗（维度③）。
- 维度闭集：树模型 / 符合性 / 规范体系自洽
- **2.0 BREAKING 注记**：v1.2 组闭集（规范面 / 文档面 / 代码面 / change面 / 发现面）退役——对象类口径降为维度②的对象域子点名（§3.3.2 小节），点名口径从组名改为维度名；格子编号不变（台账承接 / 复审规则 / 报告引用零破坏）。
- 点名口径：维度名（§3.3.1–3.3.3）／维度②对象域子点名（文档面 / 代码面 / change面 / 历史 / 跨对象）／全量（三维度全部非 blocked 行）。
- 行 = 格子；**编号全仓稳定**；格子唯一归属：同一检查面 [禁止] 双格；新增行前 [必须] 对既有行查重，重叠行按沉淀归宿归并（P4 自指）。
- 各维度判定词汇：维度① = §2.1 树词族；维度② = §2.2 符合性三态；维度③ = §二 P1–P4 谓词。

### 3.2 行字段闭集

`编号 / 维度 / 断言 / 条款锚 / 引擎 / 适用形态 / 事实T级·判定T级 / 节奏·触发时机 / blocked_by / 沉淀归宿 / 状态`

- 条款锚 = 义务条款指针（`文件 §锚`）或判定细则文件指针，[禁止] 复述义务正文；矩阵自立法的行记 `—`。
- 适用形态 = `自查` / `两形态`（自查 + 指针，§1.3）。

### 3.3 全量行表

#### 3.3.1 维度①：树模型审计

| 编号 | 断言 | 条款锚 | 引擎 | 适用形态 | T级 | 状态 |
|---|---|---|---|---|---|---|
| C4 | 全仓活跃面无孤儿节点（入度零且无占位声明，占位闭集见 §2.1） | §2.1 | `scripts/tree_view.py`（孤立扫描） | 两形态 | T4 | 就绪 |
| BC1 | 归档 change 声称的产物在 HEAD 仍在（叶在位核对） | — | `scripts/tree_view.py`（叶在位） | 两形态 | T4 | 就绪（2026-12-12 转正；2026-12-11 两轮抽查盘点通过） |

- 对象 = §1.1 三对象主干树；扫描范围与豁免形态按 §2.1 执行，[禁止] 复述。结构缺陷词族续增行走本表（查重后加行）。

#### 3.3.2 维度②：符合 norms 定义

对象域子表即子点名口径（§3.1）；判定词汇 = §2.2 符合性三态。

**文档面**

| 编号 | 断言 | 条款锚 | 引擎 | 适用形态 | T级 | 状态 |
|---|---|---|---|---|---|---|
| D1 | 文档类型落点符合规范声明 doc model | `AGENTS-docs.md` §1.2；细则 `references/docs-face.md` | 运行时抽取 + 机械扫 | 两形态 | T4 | 迁移自 design-audit 位置关 |
| D2 | 章节结构符合声明 | `AGENTS-docs.md` §1.7；细则 `references/docs-face.md` | 机械 + AI | 两形态 | T4/T1 | 迁移自结构关 |
| D3 | 内容符合声明（变更-文档映射完整） | `./norms/flow/AGENTS-docs-flow.md` §二；细则 `references/docs-face.md` | AI | 两形态 | T1 | 迁移自内容关 |

**代码面**

| 编号 | 断言 | 条款锚 | 引擎 | 适用形态 | T级 | 状态 |
|---|---|---|---|---|---|---|
| I1 | 声明内部自洽 | 细则 `references/code-face.md` | AI | 两形态 | T1 | 迁移自 implementation-audit |
| I2 | 声明有、实现无（空头设计） | 细则 `references/code-face.md` | 机械扫 + AI | 两形态 | T4/T1 | 迁移自 |
| I3 | 实现有、声明无（无依据） | 细则 `references/code-face.md` | AI | 两形态 | T1 | 迁移自 |
| I4 | 实现方向偏离声明 | 细则 `references/code-face.md` | AI | 两形态 | T1 | 迁移自 |

**change面**

| 编号 | 断言 | 条款锚 | 引擎 | 适用形态 | T级 | 状态 |
|---|---|---|---|---|---|---|
| U1 | 上游引用逐层完整 | 细则 `references/change-face.md` | 机械脚本 | 两形态 | T4 | 迁移自 upstream-audit L1 |
| U2 | 工件存在 / 清晰 / 粒度合格 | 细则 `references/change-face.md` | AI | 两形态 | T1 | 迁移自 L2 |
| U3 | 不偏离上游、不越既有边界 | 细则 `references/change-face.md` | AI | 两形态 | T1 | 迁移自 L3 |

**历史**

| 编号 | 断言 | 条款锚 | 引擎 | 适用形态 | T级 | 状态 |
|---|---|---|---|---|---|---|
| C1 | 页脚「最后更新」≥ 最后实质修订日 | `AGENTS.md` §六.2；`AGENTS-docs.md` §1.4 | `scripts/footer_freshness.py` | 两形态 | T4 | 已验证（issues F-205） |
| C2 | 已拒绝决策被交付须留可追溯反转链接 | `ledger-contract.md`（改判与反转链条款） | `git log -S` + `git show` 命令面 | 两形态 | T4/T1 | 已验证（issues F-206） |
| C6 | 每个已发布 tag 区间的合并有归档与台账闭环 | 判据形态见引擎 | `scripts/tag_closeout.py` | 两形态 | T4 | 就绪 |
| C9 | 拒绝→改判→交付链完整、状态迁移单调 | `ledger-contract.md` | 台账事件流重放 | 两形态 | T4/T1 | blocked_by=F-206 |
| C10 | 行动面分布可由声明面判据解释（产出 = 草案） | — | 统计 + 对拍 | 两形态 | T3 陈述 | 就绪 |

**跨对象**

| 编号 | 断言 | 条款锚 | 引擎 | 适用形态 | T级 | 状态 |
|---|---|---|---|---|---|---|
| X1 | `openspec/` 仅作工作台不设 specs；`openspec/config.yaml` [必须]含 context 且含目录结构描述 | `AGENTS.md` §六.9；`./norms/flow/AGENTS-workbench.md` §4.1 | AI（细则 `references/conformance-face.md`） | 两形态 | T1 | 就绪 |
| X2 | 常驻台账页（issues / backlog）在位且各册 checker 绿 | `AGENTS-docs.md` §1.8；`ledger-contract.md` | `check_issue_ledger.py` + `check_demand_backlog.py` | 两形态 | T4 | 就绪 |
| X3 | 被测单位声明在位且分层证据目录结构符合声明（未声明按退化规则取整项目一单位） | `AGENTS-test.md` §1.1；`./norms/flow/AGENTS-deploy.md` §10.1；`./norms/flow/AGENTS-test-flow.md` §1.2 | AI（细则 `references/conformance-face.md`） | 两形态 | T1 | 就绪 |
| X4 | triggers 信号可判；declared / expected 无缺项 | `AGENTS.md` §2.2；`agents-defaults.yaml` triggers 段 | `check_trigger_load.py` | 两形态 | T4 | 就绪 |
| X5 | 声明面（`aindops.yaml` / `machines/active` / `deploy/project.yaml`）可受限解析且相互一致 | `declaration-contract.md`；`./norms/flow/AGENTS-deploy.md` §10.1 | `check_declaration_keys.py` + `check_declaration_uniqueness.py`（root 判定由 `declaration_root.detect()` 承载） | 两形态 | T4 | 就绪 |
| X6 | 根 `AGENTS.md` 指针式三条件（指向权威源 / 不复制权威源内容 / 保持精简） | `AGENTS.md` §三 | AI（细则 `references/conformance-face.md`） | 两形态 | T1 | 就绪 |
| X7 | 项目类型判定与构建配置 / 标志文件一致 | `AGENTS-project.md` §1.1 | AI（细则 `references/conformance-face.md`） | 两形态 | T1 | 就绪 |

#### 3.3.3 维度③：规范体系自洽（andops 特殊）

适用形态全列 = **自查**（§1.3 基址判定；指针形态整维记「不适用（andops 特殊）」）。

| 编号 | 断言 | 条款锚 | 引擎 | T级 | 状态 |
|---|---|---|---|---|---|
| N1 | §二路由表与仓现实一致（成员存在、层归属对、触发可判） | 细则 `references/norm-face.md` | 机械扫 + AI | T4/T1 | 已沉淀（机械面→check_norms；语义面保留） |
| N2 | 引用格式合规、无死链 | 细则 `references/norm-face.md` | 机械 link scan | T4 | 已沉淀（机械面→check_norms；语义面保留） |
| N3 | 全树同题唯一权威（规则正文 + 产物文档；重叠语义判据锚 `AGENTS-docs.md` §1.3） | 细则 `references/norm-face.md` | AI 语义（候选对由 `scripts/tree_view.py` 供给） | T1 | 迁移自维3 |
| N4 | 规范间无矛盾 | 细则 `references/norm-face.md` | AI 语义 | T1 | 迁移自维4 |
| N5 | 条款可判定可执行 | 细则 `references/norm-face.md` | AI | T1 | 迁移自维5 |
| N6 | 「最后更新/版本」存在且格式合规 | 细则 `references/norm-face.md` | 机械 | T4 | 已沉淀（→check_norms） |
| N7 | 中文纪律、模态标记、禁用词 | 细则 `references/norm-face.md` | 机械 + AI | T4/T1 | 已沉淀（机械面→check_norms；语义面保留） |
| N8 | 引用目标在、版本声明不过时 | 细则 `references/norm-face.md` | 机械 + AI | T4/T1 | 迁移自维8 |
| C3 | check_norms `CHECKS` 表每条依据锚可达且依据条款在场（前向）；反向覆盖矩阵由语义格按清单复核 | `AGENTS.md` §六（检查器声明） | `scripts/tree_view.py`（checker_map） | T4 | 就绪 |
| C5 | 成员多源互检同值（路由表 / norm-map / norms 目录 / mode-matrix / skill-map 两两一致即通过，无基准索引） | `AGENTS.md` §2.2 | `scripts/tree_view.py`（多源互检） | T4 | 就绪 |
| C7 | 条款无高相似双写（白名单外） | — | shingle 指纹 | T4 | blocked_by=白名单；沉淀归宿=N3 机械层 |
| C11 | 映射表每格恰一权威答案（恰一 = 边表父唯一） | — | `scripts/tree_view.py`（覆盖扫描） | T4 | 就绪 |

### 3.4 域外排除

- 业界基线对拍：不设检查项。理由：偏离业界惯例为本项目立身之本，裁决依赖个人判断，产出为意见非 finding；唯一一次外部锚点对拍归入升级模型 design 环节（2026-12-11 裁决）。

## 四、循环语义

- 审计是循环节点（发现 → 登记 → 派发 → 修复 → 收口 → 复审 → 沉淀），[禁止] 视为一次性动作。
- **五态对账**：每轮报告 [必须] 为循环对账表——新发现 / 在途（挂台账行号）/ 待复审（关闭行所属格子本轮必跑）/ 已沉淀 / 未检查面（blocked 格清单）。
- **状态复用**：循环状态 = 台账开放行 + 上轮报告，[禁止] 新建循环账本。
- **复审规则**：台账关闭行所属格子，下一轮审计 [必须] 复跑，验证关闭真实。

## 五、产出与边界

- **只发现不修**：审计产出 [禁止] 含修复动作；处置一律走台账，问题 / 需求登记由 `skills/aind-workitem-register/`（单写者）承担，[禁止] 审计直接写台账。
- **待登记清单**：报告 [必须] 带「待登记清单」稳定小节（对齐 `skills/_shared/scripts/ledger/ledger.py accept` 输入的报告节格式），登记由人触发。
- **finding 门槛**：无复现命令的意见不算 finding；T4 事实与 T1 判断 [必须] 分列。
- **沉淀规则**：格子处置完毕且规则钉死后可毕业——机械部分进 `skills/_shared/tests/`（全局 checker）或本维度机械层，格子标记已沉淀并退役。沉淀标记语法 = 状态字段 `已沉淀（机械面→<引擎名>；语义面保留）`；半沉淀格的语义面复审义务不豁免。**已沉淀 checker 是审计机械层的常态引擎池**：维度行按指针消费之（§3.2 引擎列），沉淀是把检查搬进审计的引擎池而非搬出审计，[禁止] 因沉淀放弃该行的审计时点复核义务。
- **报告**：双口径（结论页 + 证据附录），落 `dev-notes/analysis/<日期>-project-audit/`。
- **语义格纪律**：AI 判定 [必须] 落证据指针（`file:line` / commit），[禁止] 无指针结论。

**最后更新**：2026-12-13
**版本**：2.0
