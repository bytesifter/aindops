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
| 核心层 | `./norms/core/AGENTS-norm-authoring.md` | 规范写作判据（准入三问 / 事实纪律 / 引用方向 / 元数据 / 元规则增删流程的细则面） | 触发：新增 / 修改任一 `AGENTS-*.md` 规范正文，或裁决规范准入三问 |
| 核心层 | `./norms/core/AGENTS-audit.md` | 项目审计规范（对象模型 / 判定词汇 / 维度模型与行登记簿 / 循环语义 / 定性边界） | 触发：审计作业（点名审计、审计 skill 开发、审计报告产出） |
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
| 项目层 | `<项目>/norms/project/AGENTS-*.md` | 项目特例（对团队约定的偏离与自定） | 项目启动；缺目录按「未声明」处理；有标注暂落点时按「待迁入」加载 |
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

> 触发条件的机械信号见 `./norms/agents-defaults.yaml` 的 `triggers:` 段与 `skills/_shared/tests/check_trigger_load.py`（本表仍是加载条件的唯一权威，§六.1；信号只出「应加载清单」，不阻断）。

> `norms/team/README.md` 是团队层目录说明，不属层成员。收口、看管与废弃 skill 的私有执行标准同属流程层（见 §2.3）；集成收口标准见 `./skills/aind-feature-admit/references/integration-standards.md`、验证标准见 `./skills/aind-feature-qualify/references/verify-standards.md`（随 skill 分发；随包标准 [禁止] 复述 norms 规则正文，判据一律指针 / 活读引用，见 `./norms/core/AGENTS-skill.md` §四）。发布能力（未实现，见 `./docs/reference/skill-map.md` §4 占位）。

## 三、程序项目根 AGENTS.md 角色

程序项目根目录的 `AGENTS.md` 是本规范体系的项目级入口，须为**指针式**文档：

- **指向权威源**：声明本项目遵循的规范体系（用户级 `AGENTS.md` 路径）与项目权威源（如 `openspec/config.yaml` 的 context、文档目录）
- [禁止] 复制权威源内容：不得复制规范体系或 config.yaml context 已有内容（目录结构、放置规则、约定、禁止模式等）
- **保持精简**：仅含权威源指向与权威源未覆盖的项目特有信息

对根 `AGENTS.md` 的合规校验由 `aind-project-audit` 文档面组（D1–D3，见 `./norms/core/AGENTS-audit.md` §三）按本条款执行。

## 四、使用方式

进入项目后按以下步骤执行：

1. **Step 1 - 项目类型判定**：读取 `./norms/core/AGENTS-project.md`，判定当前项目是配置/文档/程序项目（程序项目再细分单一/多项目）
2. **Step 2 - 规范加载**：按 §二 的归属层与加载条件加载
   - 核心层：无条件（横切）文件所有项目加载；程序项目 / 文档项目文件按判定结果加载；触发条件命中时加载对应文件（articles/ 类文章 / 飞书链接 / 变更工作台作业 / skill 开发 / 工作项登记与定级）
   - 流程层：命中流程操作（openspec / deploy / 定级 / 收口 / 看管 / 废弃）时加载；「可调整与扩充」的机制另立，当前只按内置流程执行
   - 团队层：项目类型与语言栈命中时加载；团队约定由团队维护，项目偏离只能写入项目层特例
   - 项目层：项目启动即加载 `<项目>/norms/project/`（缺目录按「未声明」处理；有标注暂落点时按「待迁入」加载）；取值以项目声明面覆盖 `./norms/agents-defaults.yaml`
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

> 元规则按 **4 个家族**组织：新增元规则 [必须] 先归族，不新增孤立条目；归属存疑按「主题 vs 流程」二分，由人定（细则见 `./norms/core/AGENTS-norm-authoring.md` §五）。

| 家族 | 规则条目 | 主题 |
|------|---------|------|
| 单一权威 | §六.1 层归属 · §六.7 主题 · §六.10 引用化 · §六.11 宿主内容边界 | 均单一来源 |
| 内容纪律 | §六.5 默认值 · §六.6 事实 · §六.8 准入 | 规范收什么、放哪 |
| 表述规范 | §六.2 元数据 · §六.3 模态 · §六.4 引用格式 | 文件怎么写 |
| 流程边界 | §六.9 规范与变更工作台 | 规范 vs 工作台 |

> **规范一致性检查器**：本节规则的机器可判定部分由 `skills/_shared/tests/check_norms.py` 与 `check_skill_contracts.py` 守护（检查项与依据见脚本内）。本行为检查器位置的**唯一声明处**。

1. **层归属单一权威**：层成员与触发条件仅 §二 维护，他处只可指针。
2. **元数据标准**：**规范正文 / 标准** 与 `docs/` 文档 [必须] 结尾带「最后更新」（YYYY-MM-DD）与「版本」——前者为文件修订号（x.y），后者为生效产品版本（x.y.z，语义见 `./norms/core/AGENTS-docs.md` §1.4）；「最后更新」= 最后实质修订（内容行变更之日；纯格式 / 锚点 / 链接修正 / 元数据自身更新不算实质修订）；`skills/**/SKILL.md` 的版本唯一锚 = frontmatter `version`（x.y.z），[禁止] 另加结尾版本 / 更新字段（双锚）；可选项与禁重复行见 `./norms/core/AGENTS-norm-authoring.md` §四。
3. **模态标记统一**：用 `[必须]`、`[禁止]`、`[推荐]` 三档；加粗不得承载模态；普通陈述不属本条；禁止 `SHALL`/`MUST`。
4. **引用格式**：引用用相对路径 + `§x.y` 锚，文件内小节亦然；禁止只写「§章节名」。承载义务的跨层引用 [必须] 保证同时加载，否则本地完整表述（细则见 `./norms/core/AGENTS-norm-authoring.md` §三）。
5. **默认值分离**：可迭代默认值集中在 `./norms/agents-defaults.yaml`；规范只引用不写死。
6. **规范事实纪律**：只收约定性规则与已核实事实（必要时附出处）；未经核实者不作规则（细则见 `./norms/core/AGENTS-norm-authoring.md` §二）。
7. **主题单一权威**：同一主题规则正文仅在唯一权威维护；他处不得复述，只可指针；权威间不得强度不一。
8. **规范准入**：收录范围见 §六.6；项目信息走项目 `context`；代码 / 脚本 / 测试 / 密钥 / 数据不进规范；根 `AGENTS.md` 保持指针式（§三）。
   **规范准入三问**（细则见 `./norms/core/AGENTS-norm-authoring.md` §一；具体裁决由人定）：
   - **Q1 归属**：跨项目通用收规范，项目特有走项目 `context`。
   - **Q2 注入**：代价高常驻，代价中等走触发型规范文件，代价低走路由指向。
   - **Q3 引用**：官方正文一行引用 + 链接，团队增量写全。
9. **规范与变更工作台边界**：`openspec/` 仅作变更工作台，不设 specs；内容落点见 `./norms/core/AGENTS-norm-authoring.md` §一。
10. **引用化原则**：[禁止]复述开源 / 官方标准正文，须引用权威源（附链接）+ 只收团队增量；工具已强制的规则不写进规范。

11. **规范与能力的内容边界**：同一知识只进一个宿主——治理规则与义务条款（[必须] / [禁止]、判定语义定性）进 norms；单一能力的编排、执行纪律、产物形态、判定细则进 skill（SKILL.md 编排 + `references/` 行为标准）；可机械判定的实现进脚本 / checker。判据 = 换一个 skill 或换一个项目仍然成立 → norms；只服务本能力 → skill。norms [禁止] 复述判定细则与实现；skill [禁止] 复述规范正文（§六.7 同向）。细则 = `./norms/core/AGENTS-skill.md` §四（skill 侧）；既有分散表述（`openspec/config.yaml` context 白名单、§六.8 Q1 作者集）为本条投影，[禁止] 另立第二权威。

**最后更新**：2026-12-13
**版本**：4.24
