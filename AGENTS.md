# AGENTS.md 团队统一开发规范索引

> 类型：**规范正文**（路由表 + 体系宪法）

本文档为 AGENTS 规范体系的路由表，**所有开发者（含 AI 辅助开发）进入项目后优先阅读本文档**，根据以下步骤加载对应专项规范。

本文档由三部分组成：

- **路由表**（§二）：各规范文件的层归属与加载条件（唯一权威源）
- **使用入口**（§一/§三/§四/§五）：进入项目后的操作步骤、冲突处理、项目入口部署
- **体系宪法**（§六）：规范体系自身的元规则（怎么制定、怎么写规范）

## 一、语言规则（最高优先级）

> 本节是 §六「表述规范族」（§六.2-§六.4）在语言主题上的横切摘要；因违反代价高需硬保证（§六.8 Q2），单独前置。规则正文权威源为 `./norms/core/AGENTS-writing.md`，本节仅摘要 + 指针（§六.7 主题单一权威）。

> 此规则优先于所有其他规范。当任何规范与本规范冲突时，以本规范为准。

对话和所有产物（文档、代码注释、提交信息、OpenSpec 产物）必须使用简体中文，禁止中英文夹杂。日志诊断场景不跟随输入语言。技术术语保留英文。完整规则、翻译对照参考、保留清单详见 `./norms/core/AGENTS-writing.md`。

## 二、规范体系（层归属与加载的唯一权威源）

> 本节是各规范文件**归属层**（主体与偏离权）与**加载条件**（何时加载）的唯一权威源；其他文件仅以指针引用，[禁止] 复制本清单。
> 四层是四个域：`core`（AINDops 核心原则能力）、`flow`（AINDops 内置流程）、`team`（团队约定）、`project`（项目特例）。**偏离权**取代覆盖公式：core 无偏离；flow 可调整与扩充；team 由团队整份改、项目可声明特例；project 即特例。
> 送达：`core` / `flow` / `team` 住 AINDops 仓，经项目根 `AGENTS.md` 单源指针送达（[禁止] 复制进项目）；`project` 随项目走。core 契约在 skill 侧为同名生成快照（`skills/_shared/references/`，[禁止] 手改）。

### 2.1 归属层

| 层 | 主体 | 定义与判据 | 偏离权 | 基址 |
|---|---|---|---|---|
| 核心层 `core` | AINDops | AINDops 核心原则能力：语言政策、路由、skill 产物形态、跨 skill 契约、安全地板 | 无 | `norms/core/`；契约在 skill 侧同名快照 |
| 流程层 `flow` | AINDops | AINDops 内置流程：工作台、部署、定级、收口 / 准入 / 看管 / 废弃 | 可调整与扩充（机制另立） | `norms/flow/` + `skills/*/references/` |
| 团队层 `team` | 团队 | 团队约定：飞书使用、开发语言规范、写作与文档文风、测试栈约定 | 团队整份改；项目可声明特例 | `norms/team/` |
| 项目层 `project` | 项目 | 项目特例：本项目对团队约定的偏离与自定 | 项目自定 | `<项目>/norms/project/` |

### 2.2 成员与加载条件

| 层 | 文件 | 用途 | 加载条件 |
|---|---|---|---|
| 核心层 | `./AGENTS.md` | 规范体系路由表 + 冲突处理 + 体系元规则（本文件） | 无条件（横切） |
| 核心层 | `./norms/core/AGENTS-writing.md` | 语言政策（对话、文档、注释、提交信息、产物 + 词汇与语气纪律；文风见团队层） | 无条件（横切） |
| 核心层 | `./norms/core/AGENTS-project.md` | 项目类型判定（配置 / 文档 / 程序）+ 通用开发规范 + 加载规则 | 无条件（横切） |
| 核心层 | `./norms/core/AGENTS-glossary.md` | 体系名词索引（指针式：术语 → 权威文件 + §锚，不复述定义） | 无条件（横切） |
| 核心层 | `./norms/core/AGENTS-test.md` | 测试对象与范围 + 分层 + 目录定义；计划 / 过程 / 报告流程见 `./norms/flow/` | 程序项目 |
| 核心层 | `./norms/core/AGENTS-docs.md` | 文档类型与落点 + 变更-文档映射；三件套与报告路径见 `./norms/flow/` | 程序项目 |
| 核心层 | `./norms/core/AGENTS-skill.md` | Skill 产物规范（分层边界 / 声明面 / 准入 / 校验 / 落地纪律） | 触发：开发 / 修改 `skills/` 下 skill |
| 流程层 | `./norms/flow/AGENTS-workbench.md` | 变更工作台规范（工作树 / tasks 政策 / 阶段钩子 / 调用纪律） | 触发：变更工作台作业（propose / apply / 准出 / 准入 / 归档 / worktree 操作） |
| 流程层 | `./norms/flow/AGENTS-deploy.md` | 开发/测试机部署域规范（入口目标机本地执行 · 分支派生 / 目录约定 / 就绪三态） | 触发：开发 / 修改项目 `deploy/`，或运行收口 / 看管 / 废弃 skill |
| 流程层 | `./norms/flow/AGENTS-priority.md` | 工作项优先级打分判据（五维标签制 + 总分 / 保底 / 分带 + 记法与取数协议） | 触发：登记问题、定级需求、排批次 |
| 流程层 | `./norms/flow/AGENTS-test-flow.md` | 测试计划 / 证据 / 过程流程 | 触发：迭代准出、测试计划与证据环节 |
| 流程层 | `./norms/flow/AGENTS-docs-flow.md` | 文档 LLM 工作流 + 变更-文档映射 | 触发：文档编写 / 变更映射判定 |
| 团队层 | `./norms/team/AGENTS-code.md` | 开发语言规范：跨语言通用规则 + 注释原则；语言 / 框架默认见同目录 `AGENTS-code-<lang>.md` | 程序项目 |
| 团队层 | `./norms/team/AGENTS-code-<lang>.md`（go / java / python / spring-cloud / ts / vue） | 语言 / 框架默认规范（项目可覆盖） | 命中语言栈 |
| 团队层 | `./norms/team/AGENTS-test-conventions.md` | 测试栈约定（框架 / 命名 / 覆盖率） | 程序项目 |
| 团队层 | `./norms/team/AGENTS-docs-style.md` | 文档文风（README / 文档风格） | 程序项目 |
| 团队层 | `./norms/team/AGENTS-writing-style.md` | 文风（语气 / 句式 / 术语偏好；语言政策仍归核心层） | 无条件（横切） |
| 团队层 | `./norms/team/AGENTS-article.md` | 技术文章写作规范（写作规划 + 文章规范，标题内容化） | 触发：存在 `articles/` 产物，或撰写 / 校验 articles 类文章 |
| 团队层 | `./norms/team/AGENTS-notebook.md` | 文档项目结构、临时文件管理、加载规范 | 文档项目 |
| 团队层 | `./norms/team/AGENTS-feishu.md` | 飞书使用约定（路由 + 安全；外部系统经登记通道访问） | 触发：遇到飞书链接 |
| 项目层 | `<项目>/norms/project/AGENTS-*.md` | 项目特例（对团队约定的偏离与自定） | 项目启动；缺目录按「未声明」处理 |
| 项目层 | 项目根 `AGENTS.md` / `openspec/config.yaml` / `<宿主>/aindops.yaml` | 项目自己的约定与声明 | 项目启动 |

### 2.3 契约、标准与取值面

| 层 | 文件 | 用途 | 消费方式 |
|---|---|---|---|
| 核心层 | `./norms/core/base-definition.md` | skill 基础定义：价值序 / 不变量 / 委托边界 / 声明面根 / 降级记法 | skill 指针 + 快照 |
| 核心层 | `./norms/core/classify-contract.md` | 处置判定引擎契约（`worktree_classify.py`） | 引擎契约 |
| 核心层 | `./norms/core/closeout-orchestration.md` | 收口链编排事实（四收口 skill 共用） | skill 指针 + 快照 |
| 核心层 | `./norms/core/declaration-contract.md` | 声明面 / 归属 / 优先级 / 缺省 | skill 指针 + 快照 |
| 核心层 | `./norms/core/evidence-contract.md` | 证据单元 / 字段 / 状态 / 路径 / 消费 | skill 指针 + 快照 |
| 核心层 | `./norms/core/gate-contract.md` | 门禁模块契约（`worktree_gate.py`） | 引擎契约 |
| 核心层 | `./norms/core/gate-rubric.md` | 准入准出判定 rubric（`aind-feature-assess` 语义判据） | skill 指针 + 快照 |
| 核心层 | `./norms/core/host-boundary.md` | 宿主边界（对象 × 动作 × 机械执行归属） | skill 指针 + 快照 |
| 核心层 | `./norms/core/inventory-contract.md` | 盘点模块契约（`worktree_inventory.py`） | 引擎契约 |
| 核心层 | `./norms/core/ledger-contract.md` | 台账（问题 / 需求）登记、定级、派发、关闭交接面 | skill 指针 + 快照 |
| 核心层 | `./norms/core/lifecycle-object-contract.md` | A 对象生命周期 / B 动作 / C 运行实例三表 | skill 指针 + 快照 |
| 核心层 | `./norms/core/mode-schema.md` | skill mode 声明 schema 与 checker 规则 | skill 指针 + 快照 |
| 核心层 | `./norms/core/norm-ownership-contract.md` | 规范归属 / 分发 / 基址契约（层归属指 §二） | skill 指针 + 快照 |
| 核心层 | `./norms/core/raw-evidence-contract.md` | raw 原始件外置形态与消费 | skill 指针 + 快照 |
| 核心层 | `./norms/core/reclaim-contract.md` | 残留物回收判据 / 授权 / 账目 | skill 指针 + 快照 |
| 核心层 | `./norms/core/report-contract.md` | 报告 envelope / 生命周期 / 校验 | skill 指针 + 快照 |
| 核心层 | `./norms/core/safety-redlines.md` | 安全地板（执行入口 / 目标机写 / 不可逆 / 废弃红线） | skill 指针 + 快照 |
| 核心层 | `./norms/core/skill-input-contract.md` | skill 入参章操作面（示例 / 陷阱 / 迁移） | skill 指针 + 快照 |
| 核心层 | `./norms/core/retired-names.yaml` | 旧名台账（退役名登记，活跃面 0 命中） | 守卫台账 |
| 核心层 | `./norms/core/verification-pipeline.md` | 验证执行流水线（步骤身份 / 偏序 / 前置闭包） | skill 指针 + 快照 |
| 流程层 | `./norms/flow/readiness-standards.md` | 就绪诊断 / 修复 / 整备标准（三 skill 共享） | 随 skill 分发、活读 |
| 流程层 | `./norms/flow/governance-standards.md` | 环境看管与只读巡检标准 | 随 skill 分发、活读 |
| 流程层 | `./norms/flow/discard-standards.md` | 受控废弃与只读勘察标准 | 随 skill 分发、活读 |
| 取值面（不属层） | `./norms/agents-defaults.yaml` | 可迭代取值：工具版本 / 目录布局 / 优先级权重 / 宿主候选 | 各层读取；项目经声明面覆盖 |

> `norms/team/README.md` 是团队层目录说明，不属层成员。收口、看管与废弃 skill 的私有执行标准同属流程层（见 §2.3）；集成收口标准见 `./skills/aind-feature-admit/references/integration-standards.md`、验证标准见 `./skills/aind-feature-qualify/references/verify-standards.md`（随 skill 分发；随包标准 [禁止] 复述 norms 规则正文，判据一律指针 / 活读引用，见 `./norms/core/AGENTS-skill.md` §四）。发布能力（未实现，见 `./docs/reference/skill-map.md` §4 占位）。

## 三、程序项目根 AGENTS.md 角色

程序项目根目录的 `AGENTS.md` 是本规范体系的项目级入口，须为**指针式**文档：

- **指向权威源**：声明本项目遵循的规范体系（用户级 `AGENTS.md` 路径）与项目权威源（如 `openspec/config.yaml` 的 context、文档目录）
- [禁止] 复制权威源内容：不得复制规范体系或 config.yaml context 已有内容（目录结构、放置规则、约定、禁止模式等）
- **保持精简**：仅含权威源指向与权威源未覆盖的项目特有信息

对根 `AGENTS.md` 的合规校验由 `aind-design-audit` skill 按本条款执行。

## 四、使用方式

进入项目后按以下步骤执行：

1. **Step 1 - 项目类型判定**：读取 `./norms/core/AGENTS-project.md`，判定当前项目是配置/文档/程序项目（程序项目再细分单一/多项目）
2. **Step 2 - 规范加载**：按 §二 的归属层与加载条件加载
   - 核心层：无条件（横切）文件所有项目加载；程序项目 / 文档项目文件按判定结果加载；触发条件命中时加载对应文件（articles/ 类文章 / 飞书链接 / 变更工作台作业 / skill 开发 / 工作项登记与定级）
   - 流程层：命中流程操作（openspec / deploy / 定级 / 收口 / 看管 / 废弃）时加载；「可调整与扩充」的机制另立，当前只按内置流程执行
   - 团队层：项目类型与语言栈命中时加载；团队约定由团队维护，项目偏离只能写入项目层特例
   - 项目层：项目启动即加载 `<项目>/norms/project/`（缺目录按「未声明」处理）；取值以项目声明面覆盖 `./norms/agents-defaults.yaml`
3. **Step 3 - 冲突处理**：遇规范冲突按本文件 §五 冲突处理原则裁决

## 五、冲突处理原则

当规范存在冲突时，按以下优先级处理：

1. **最高优先级**：用户明确指令（可覆盖以下所有规范）
2. **次高优先级**：`./norms/core/AGENTS-writing.md` 语言政策（横切规则，优先于其他规范）
3. **基础优先级**：`./norms/core/AGENTS-project.md` 项目类型规范与通用开发规范

| 冲突场景 | 处理方式 |
|----------|----------|
| 规范与用户指令冲突 | 优先用户指令，但提醒规范要求 |
| 技术栈混合 | 应用主要技术栈规范，询问用户 |
| 语言与文风规范与其他规范冲突 | 以 `./norms/core/AGENTS-writing.md` 语言政策为准 |
| 项目类型判定与构建配置冲突 | 标志文件优先，参考 ./norms/core/AGENTS-project.md §1.1 |
| 同层同主题出现两份正文 | 判配置错误（`check_norms` 报红），不按层排序降级 |

## 六、体系元规则

以下元规则适用于所有 `AGENTS-*.md`：

> 元规则按 **4 个家族**组织：**新增元规则必须先归族，不新增孤立条目**。家族归属存疑时按「主题 vs 流程」二分判定，由人定。

| 家族 | 规则条目 | 主题 |
|------|---------|------|
| 单一权威 | §六.1 层归属 · §六.7 主题 · §六.10 引用化 | 清单 / 主题 / 外部标准均单一来源 |
| 内容纪律 | §六.5 默认值 · §六.6 事实 · §六.8 准入 | 规范收什么、放哪 |
| 表述规范 | §六.2 元数据 · §六.3 模态 · §六.4 引用格式 | 文件怎么写 |
| 流程边界 | §六.9 规范与变更工作台 | 规范 vs 工作台 |

> **规范一致性检查器**：本节规则的机器可判定部分由规范体系自带检查器 `skills/_shared/tests/check_norms.py` 与 skill 契约守卫 `skills/_shared/tests/check_skill_contracts.py` 守护（供 `aind-norm-audit` Step1 与收口套件按绝对路径调用；检查项与其规范依据见脚本内）。本行为检查器位置的**唯一声明处**。

1. **层归属单一权威**（单一权威族）：层成员与触发条件仅在 §二 维护；其他文件不得复制清单，只可指针引用 §二。
2. **元数据标准**（表述规范族）：**规范正文 / 标准** [必须] 结尾带「最后更新」（YYYY-MM-DD）与「版本」字段，版本为文件修订号（x.y）；`docs/` 文档 [必须] 结尾带两字段，版本为生效产品版本（x.y.z，语义见 `./norms/core/AGENTS-docs.md` §1.4）；`skills/**/SKILL.md` 的版本唯一锚 = frontmatter `version`（x.y.z），[禁止] 另加结尾版本 / 更新字段（双锚）；可选归属层、相关文件、参考规范；禁止重复行。
3. **模态标记统一**（表述规范族）：统一使用 `[必须]`、`[禁止]`、`[推荐]` 三档；模态一律用方括号标记，加粗不得用于表达模态（加粗整句强调如 `**[必须] ...**` 不受限）；本规则约束**标记载体**——加粗不得充当模态标记，未使用标记的普通陈述不属本条范围；禁止 `SHALL`/`MUST`。
4. **引用格式**（表述规范族）：引用其他规范用相对路径 `./norms/AGENTS-x.md` 加章节锚 `§x.y`；**文件内小节引用用 `§x.y` 锚点**；禁止只写「§章节名」。**引用方向条件**（本族延伸，从格式到引用有效性）：文件 A 以**承载义务 / 判据**方式引用文件 B 时，「A 加载 ⇒ B 加载」[必须] 成立；不成立时该义务 [必须] 在 A 内本地完整表述（先例：出处闸门，`./norms/core/AGENTS-docs.md` §1.3），可附「权威在彼处、产物分工」的导航注记；纯导航注记（不承载义务的「见 X」类引用）豁免本条件；跨层承载引用由规范一致性检查器清单化输出、供 AI 复核。
5. **默认值分离**（内容纪律族）：可迭代的默认值（工具版本、默认目录结构）集中在 `./norms/agents-defaults.yaml`；规范只引用不写死，项目以自身声明文件为准。
6. **规范事实纪律**（内容纪律族）：规范正文只收 ① 约定性规则、② 已核实的事实性判断（必要时附出处）；未核实的事实性判断不得作为规则，确需保留只能作「示例」并标「未验证」；环境相关示例标平台。**一次性迁移记录**（某次搬移的方法 / 映射 / 守恒核对 / 时点叙述）[禁止] 作为常驻规则收进 norms；其**约定后果**（旧形态视为 BREAKING、由哪个入口迁移、存量不追溯）与**文件修订记录**（版本记录 / 变更记录段）不属此类，按原样保留。
7. **主题单一权威**（单一权威族）：同一主题的规则正文仅在唯一权威文件维护；其他文件不得复述该规则正文，只可指针引用；权威文件之间不得就同一主题给出强度不一的重复规则。
8. **规范准入**（内容纪律族）：规范收录范围见 §六.6（约定 + 已核实事实）；可迭代默认值走 `./norms/agents-defaults.yaml`（见 §六.5）；项目特定信息（目录 / 约定 / 放置规则）走项目 `openspec/config.yaml` 的 `context`；代码 / 脚本 / 测试 / 密钥 / 数据不进规范；项目根 `AGENTS.md` 保持指针式（见 §三）。
   **规范准入三问**：一条规则要进入规范，依次过三问——
   - **Q1 归属**：跨项目通用 → 收进规范；项目特有（目录 / 技术栈 / 放置规则 / 禁止区）→ 走项目 `openspec/config.yaml` 的 `context`。产物规则归属依**作者集**判定：产物跨能力 / 跨项目产出 → 规则收进规范（如测试报告 → `./norms/core/AGENTS-test.md`）；产物由单一能力产出 → 规则随包维护在该能力 `references/`（如治理报告 → `aind-env-tidy` 内部标准）
   - **Q2 注入**：违反代价高、需硬保证 → 摘要进根 `AGENTS.md`；代价中等 → openspec 钩子表（见 `./norms/flow/AGENTS-workbench.md` §三）检查；代价低 → 路由表指向即可
   - **Q3 引用**：官方 / 开源标准正文 → 一行引用 + 链接（见 §六.10）；团队增量 → 写全
   三问判据给方向与示例，具体裁决由人定。
9. **规范与变更工作台边界**（流程边界族）：`openspec/` 仅作**变更工作台**（proposal / design / tasks / 归档），不设 specs；内容归所属体系——规范归 `./norms/`，能力行为归 `skills/` 随包文件（`SKILL.md` + `references/`），工具契约归 `./cli/README.md`，项目放置规则归本项目 `openspec/config.yaml` 的 `context`（见 §六.8）。
10. **引用化原则**（单一权威族）：[禁止]复述开源 / 官方标准正文，须引用权威源（附链接）+ 只收团队增量；工具已强制的规则不写进规范。

**最后更新**：2026-12-09
**版本**：4.18
