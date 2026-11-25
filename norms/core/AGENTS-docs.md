# AGENTS-docs.md 项目文档编写规范

> 归属：**核心层**（文档类型与落点不可改；三件套与报告路径等流程规则见 `./flow/`）；加载条件：程序项目（见 `../AGENTS.md` §二）。
>
> **business 约定**：README / 文档文风见 `./business/AGENTS-docs-style.md`（业务项目可改）；本文件是 core 结构契约。

## 一、规范

### 1.1 根目录文件

| 优先级 | 文件 | 要求 |
|--------|------|------|
| [必须] | `README.md` | 项目入口：简介、特性、快速开始 |
| [必须] | `AGENTS.md` | 规范体系项目级入口：指针式，指向用户级规范与项目权威源 |
| [必须] | `LICENSE` | 明确开源许可证 |
| [必须] | `.gitignore` | Git 忽略文件 |
| [推荐] | `CONTRIBUTING.md` | 贡献指南 |
| [推荐] | `CODE_OF_CONDUCT.md` | 行为准则 |
| [推荐] | `CHANGELOG.md` | 版本变更记录（SemVer） |
| [推荐] | `.editorconfig` | 编辑器配置 |

### 1.2 文档目录结构

项目文档包含技术文档和宣传文章两类。

技术文档存放在 `docs/` 目录，宣传文章存放在 `articles/` 目录：

**[必须] 文档目录结构（docs/ 与 getting-started/ 无条件必建；其余子目录按文档类型有无决定）：**

各子目录的必建 / 条件：`docs/` 与 `getting-started/` 无条件必建；`reference/`、`concepts/`、`user-guide/`、`api-reference/`、`developer-guide/`、`assets/` 按有无决定；`articles/` 有宣传文章则必须。细化链相关目录（愿景/架构/技术方案）的落点与必须性见 `./norms/core/AGENTS-project.md` §6.3。完整布局见 `./norms/defaults/agents-defaults.yaml` 的 `layout.docs`。文档体系四层结构（对外层 / 顶层规划层 / 迭代层 / 落地层）见 §1.8。

**架构文档类型枚举**（`docs/architecture/` 内的文档 [必须] 采用以下枚举类型）：

| 类别 | 必备/可选 | 覆盖内容 |
|------|----------|---------|
| 业务 | 必备 | 业务域、能力、业务流程 |
| 应用 | 必备 | 系统组件、模块、编排、组合根 |
| 部署 | 必备 | 部署拓扑、环境、运行时依赖 |
| 数据 | 必备 | 数据模型、存储、数据流转 |
| 技术 | 必备 | 技术选型、技术栈、基础设施 |
| 安全 | 可选 | 认证授权、威胁模型、数据安全 |
| 集成与开放 | 可选 | 系统集成、开放接口、生态接入 |

- **枚举外类型不属架构**（如接口契约类文档不是架构文档）
- **契约类文档落点**：接口 / 证据 / 声明 schema 的文档投影落 `docs/reference/contracts/`，[禁止] 计入 `docs/architecture/`（不在本节架构类型枚举内）。
- 前端架构归入应用架构、领域架构归入业务架构，不单列

**未定义文档类型规则**：文档类型 [必须] 有规范落点/枚举归属；出现规范未定义的文档类型时，审计标注「需人工确认归属（归档/迁移/新增类型）」——规范定义的文档体系理论上不应存在未定义类型。

### 1.3 文档类型定位

| 类型 | 面向 | 重点 |
|------|------|------|
| 入门文档 | 新手 | 5 分钟内上手 |
| 概念文档 | 学习者 | 设计哲学和核心思想 |
| 教程文档 | 用户 | 步骤引导完成任务 |
| 参考文档 | 开发者 | 详尽参数和 API |
| 架构文档 | 开发者 | 系统设计和实现 |
| 宣传文章 | 社区/潜在用户 | 展示技术深度、项目理念、使用案例 |

**概念文档类型身体**（落点 `docs/concepts/<topic>/`，布局见 `./norms/defaults/agents-defaults.yaml` 的 `layout.docs`）：

- **是什么 / 何时写**：讲清一个稳定机制的因果与判据，回答「为什么这样设计」；当同一机制的「为什么」被反复口头解释、且机制本身不随单次迭代变化时写。当次迭代的过程与调查归 §1.8 迭代层（`dev-notes/analysis/`），不入概念文档。
- **写什么（骨架，按主题类型选）**：先识别主题类型再选骨架；混合主题按主类型选骨架、辅类型作补充段。三种类型骨架——
  - 解释型：对象（讲什么）→ 模型（怎么运作）→ 场景（何时遇到）→ 边界（何时不适用）。
  - 对比型：场景（何时面临选择）→ 维度（用什么比较）→ 对比表 → 判定结论（何者何时成立 / 适用）；终点段是判定结论（帮读者懂），「帮读者选」的选型建议属宣传文章产物，其骨架权威在 `./norms/core/AGENTS-article.md` §3.2，两者按产物分工、互不替代。
  - 机制型：结构性矛盾（为什么绕不开）→ 必要形态（被矛盾逼出的设计）→ 代价（该形态放弃了什么）→ 边界（何时不适用）。
  - 通用禁令：[禁止] 调查过程叙述（我怎么发现 / 怎么排查），任何类型骨架均适用。
- **怎么写（声明式双端）**：每篇头部 [必须] 带声明行锚定端别，格式 [必须] 单行且含固定 token：`真值锚：不朽端` 或 `真值锚：精确端`；全仓扫描该 token 即得端别清单，无声明行的概念文档不合规范。端别判据（可复演）：删去附录台账全部具体值后正文结论仍成立 → 不朽端；垮 → 精确端。
  - **不朽端纪律**：[禁止] 状态断言入正文——数字、版本号、第三方姿态等一切会烂的事实均属状态断言，不止数字；证据 [必须] 入附录台账并带 as-of 戳；台账允许过时，正文结论 [禁止] 依赖台账现值；不朽端零同步义务。
  - **机制论证判据（不朽端）**：机制论证 [必须] 由可复算关系承载——恒等式、量纲、单调性、序关系、上下界任一形态；自造术语仅可作命名助记，首次出现 [必须] 随文解释。
  - **不朽端质量线（四项）**：正文结论可复算、一名一概念（同一概念全篇唯一命名）、边界完备（写明结论失效条件）、无裸状态断言。「图能画错」等试金石仅作端别识别器，[禁止] 用作不朽端文档的质量标准。
  - **精确端纪律**：事实可入正文但 [必须] 带版本戳；文档背同步义务（触发行见 §三 映射表）；[必须] 含衰减率条款，失效顺序：符号 > 行号 > 取值。
  - **出处闸门**（本条为概念文档正文的本地完整表述；articles 的闸门权威仍是 `./norms/core/AGENTS-article.md` §3.4，两者按产物分工、互不替代）：正文每个断言 [必须] 属三类之一——①可核实（现给得出可查出处）②标注观点（明示主观判断）③文内推理（由本文前文推出）；三类皆不属则删。[禁止] 将本条改为跨层引用 `./norms/core/AGENTS-article.md` 承载（该文件属触发层，未命中 articles 条件的项目不加载，跨层引用断链）；两处闸门表述的语义一致性由 and-norm-audit 边界与重复维度复核。
- **同主题多篇（切分）**：同一主题允许多篇并存；每篇 [必须] 声明本文终点（讲清什么为止），并点名与相邻篇共享的交界概念；[禁止] 复述前篇已论证链条——复述指重复论证链，「A 篇已论证 X，本文不重复」式指认引用不算复述。
- **溯源锚（引用只读子树）**：引用 submodule / 上游只读子树的实现时，溯源 [必须] 以符号名为锚、行号仅作辅助定位；上游升级行号失效后，按符号名判定文档引用是否仍有效（失效顺序与精确端纪律一致：符号 > 行号 > 取值）。
- **案例（端别判定示范，无时间绑定；规范不记账，下游状态以下游对齐记录为准）**：取自下游项目 mynewapi 概念文档 `docs/concepts/stateful-inference/`，作端别判定与出处闸门的判据示范；本条不对下游现状作断言——
  - A《一条请求为什么必须回到同一台机器》（`request-journey.md`）：正文纯因果推理，代码符号引用集中在附录「溯源清单」；删去全部符号后「请求必须回到同一台机器」的结论仍成立 → 不朽端。
  - B《状态为什么可以被留下》（`state-ownership.md`）：判据（保留的代价落在谁头上）不依赖任何具体价格与版本，删去台账数字后结论仍立 → 不朽端。该篇曾有两行正文状态断言（服务端会话形态、第三方合规姿态），出处不可达，不满足出处闸门三类之一，同违不朽端「禁状态断言入正文」——判据示范：改法为证据入台账（带 as-of 戳），或将正文降格为不依赖现值的定性表述；该判定链不绑定具体行号，行号会随上游升级失效，判定以模式是否复现为准。

### 1.4 格式要点

- [必须] 使用 `.md` 格式，编码 UTF-8，换行符 LF
- [必须] 禁止使用 `---`（水平分割线）作为内容分隔，章节划分统一由标题层级实现（代码块内部的 `---` 不受限）
- [必须] 标题层级严格递增，不得跳级（如 `#` 后直接 `###`）
- [必须] 代码块必须标注语言类型
- [推荐] 列表符号统一使用 `-`
- [推荐] 表格展示结构化数据，引用块突出重要信息
- [推荐] 图表用 Mermaid 或纯 ASCII 二选一绘制（流程图、时序图等），两种形式不作场景强制；选用纯 ASCII 时 [必须] 使用字符集 `+ - | > < ^ v * x`（等宽不漂移、可 diff、可 grep）
- [必须] 文档环境无关（docs 全域）：[禁止] 主机名、内网地址、真实会话标识、个人目录绝对路径、凭据写入文档正文与示例；示例中的同类取值 [必须] 使用占位符
- [必须] `docs/**` 文档页脚 `**版本**` 写该文档生效的**产品版本**（`<主>.<次>.<补>`）：语义 = 该文档最后一次内容变更所属的发布（产品版本语义见 `./norms/core/AGENTS-project.md` §5.3）；打 tag 前 [必须] 把本次实际变更的文档页脚刷到该版本；归档文档页脚冻结，不回改

### 1.5 语言规范

- [必须] 文档语言规则（中文撰写、专有名词保留、中英排版等）见 `./norms/core/AGENTS-writing.md`
- [必须] 代码注释格式见 `./norms/core/AGENTS-code.md` §二

### 1.6 职责边界

文档的**修改时机**（什么变更需要同步什么文档）由本文件 §三 变更-文档映射规则定义，本章节仅规定文档的**编写格式和内容标准**。

### 1.7 技术方案落点

技术方案文档存放在 `docs/technical/<topic>/`：

| 文件 | 要求 |
|------|------|
| `docs/technical/<topic>/README.md` | 方案总览（含决策摘要） |
| `docs/technical/<topic>/<detail>.md` | 复杂方案按需拆篇，保持单一主题 |

- 每篇[必须]引用其上游架构文档章节
- 技术方案在细化链中的位置、升级类强制要求、上游确认流程见 `./norms/core/AGENTS-project.md` §6.3
- `docs/technical/` 承载**全局技术方案/流程**；**迭代技术方案**（本次迭代实际执行的方案）落迭代目录的 `design.md`。布局与齐备判据见 §1.8

### 1.8 文档体系分层

程序项目的文档产物按四层组织，本小节是**文档分层**（产物落点）的**唯一权威源**（各层目录 / 各层定位）；细化**顺序**是另一坐标，见 `./norms/core/AGENTS-project.md` §6.3（详见 `./norms/core/AGENTS-glossary.md` §三「分层 ≠ 链」）；各层子目录的细化规则见对应文件：

```
层 1  对外层        articles/                   宣传文章
层 2  顶层规划层    docs/                       charter / architecture / technical（全局技术方案/流程）/ reference / concepts（概念文档，见 §1.3）/ user-guide / api-reference / developer-guide / assets / getting-started
层 3  迭代层        dev-notes/                  feature/<YYYY.MM.DD>-<迭代>/（README + 三件套 + test-reports）/ analysis / governance / host
层 4  落地层        openspec/                   proposal / design / tasks（本仓不设 specs，见 ./AGENTS.md §六.9）
```

- **对外层**：面向社区/潜在用户的交付物，见 `./norms/core/AGENTS-article.md`（触发加载）
- **顶层规划层**：稳定、对外可见的规划与说明文档——回答「系统长什么样 / 往哪走」；承载细化链上游（愿景/架构/技术方案），见 `./norms/core/AGENTS-project.md` §6.3
- **迭代层**：过程产物、对内——回答「这次迭代实际做了什么」；治理报告、三件套、测试证据与分析报告均在此层，规则见 `norms/flow/governance-standards.md` §八（环境治理报告）、`skills/and-feature-admit/references/integration-standards.md` §八（集成收口报告）与 `./norms/core/AGENTS-test.md` §三（测试报告）
  - **布局**：一次迭代（worktree = 分支 = feature）一个目录 `dev-notes/feature/<YYYY.MM.DD>-<feat_dir>/`——前缀是**受理日批次**（不是发布版本），`<feat_dir>` 由入口按分支派生（剥 `feature/` 前缀、余斜杠转连字符；纯组织标签）：
    ```
    dev-notes/feature/<YYYY.MM.DD>-<feat_dir>/
    ├── README.md          迭代索引与身份锚（页脚 **批次** / **change 清单**；纯文档迭代加 **形态** 行，见下）
    ├── requirements.md    迭代需求
    ├── design.md          迭代技术方案（区别于 docs/technical/ 全局技术方案）
    ├── test-plan.md       测试计划（含 test-stances 机器读表态段）
    ├── test-reports/      迭代测试证据（latest/ + runs/，见 AGENTS-test-flow.md §1.2）
    └── changes/           按需拆篇视图（复杂需求 / 方案单一主题一篇）
    ```
    存量边界：月粒度批次目录（前缀缺日段）零采纳——解析不再命中，无迁移规则；存量目录不动，新迭代一律按日粒度建。
    **历史迭代目录**（考古收敛产物，2026-11-08）：与活迭代同构但三件套不造——`README.md` 为**身份锚**（声明「考古还原，非当期产物」+ 原分支全 ref + merge 哈希 + 认领键清单 + 互引路径失效注记），历史文档落 `legacy/<树名>/<change名>/`（保留当时形态），证据落 `test-reports/`；空迭代（无 dev-notes 产物的历史 merge）不回填。
  - **顶层动作分类学**：`dev-notes/` 顶层只允许**动作类**目录——`feature/`（迭代）、`analysis/`（分析）、`governance/`（治理）、`host/`（主机治理）——与静态说明页 `README.md`，及**常驻面** `ledger/`（台账事件流事实面，按月 JSONL 分片）与 `raw/`（证据原件外置 + `manifest` 指针面）；常驻面非动作类、非动作实例，判据见「常驻台账页」条与 `./norms/defaults/agents-defaults.yaml` `layout.dev_notes`。**每类动作一个目录，每次动作一个子目录**，动作实例 [禁止] 平铺顶层。各类唯一生产者总账见 `dev-notes/README.md`（静态说明页，不维护实时索引）。
  - **常驻台账页（动作分类学例外，白名单四处）**：`dev-notes/` 下允许四个单文件常驻台账页——`dev-notes/issues.md`（问题台账）、`dev-notes/backlog.md`（需求台账）、`dev-notes/milestones.md`（里程碑台账）与 `dev-notes/tasks.md`（任务台账）；均为非动作目录、非动作实例；可在 master 侧由 `and-feature-admit` / `and-env-tidy` / `and-feature-discard` / 台账四 skill（register / grade / close / dispatch）直接更新，各本台账均 [禁止] 在 feature worktree 修改（单写者细则见文件自身）；台账事实面 = `dev-notes/ledger/events/` 事件流，各本 md 为 `ledger.py render` 产出的**只读投影**（[禁止] 直接编辑投影文件——checker 以投影对拍守卫）；台账写动作经台账 skill 的 `ledger.py append` 落事件即提交（事件文件 + 各投影一次 add + commit，committer = ledger CLI，失败自动回退事件行；schema / payload 键 / 提交序列判据见 `./skills/and-workitem-register/references/ledger-standards.md` §九-§十）；不参与准出 / 准入门禁——准出 / 准入不因台账缺失阻断，台账中存在承接指向本迭代的行时 [必须] 更新（qualify 写这些行的进展；关闭归口 admit——归档阶段按承接反查批量关闭，单件补关走 `and-workitem-close`，关闭细则见 `./skills/and-workitem-register/references/ledger-standards.md` §五）。各自列语义、状态 / 优先级闭集与生命周期写在文件自身（单一权威）；本处只给位置与类型规则，[禁止] 复述台账 schema。
  - **迭代身份权威（声明制）**：迭代 `README.md` 页脚 [必须] 含 `**批次**：<YYYY.MM.DD>` + `**change 清单**：<逗号分隔的 change 名>`；声明纯文档豁免的迭代另加一行 `**形态**：纯文档`（判据见「纯文档迭代豁免」）；[推荐] 另声明 `**内容面**：code | article | norm | design | mixed`（收口时据其强制调用对应审计 skill——内容面管**审计编排**，`**形态**` 管**豁免**，两者正交）。迭代身份由**声明**确定，与 worktree / 分支**无绑定**：`**分支**：<全 ref>` 已删除，不再作为身份锚或判定依据（存量迭代的旧 `**分支**` 行读入忽略、不回改）。迭代与 worktree / 分支是**多对多**：一个迭代可分多个 worktree 做，一个 worktree 可先后承载多个迭代。清单缺失（旧格式）按降级处理并记「清单缺失（旧格式）」，不静默通过。
  - **三件套结构**：`requirements.md` / `design.md` / `test-plan.md` 的结构以 `./skills/_shared/templates/dev-notes/` 的三份模板为**唯一权威**（三段契约：fence 外说明 / `markdown` fence 骨架 / `<占位>` 表示未填）；本节只声明义务与判据口径，[禁止] 复述小节清单。三件套模板 [必须] 在 fence 外声明受众三面落点（`./norms/core/AGENTS-writing.md` §11.1），声明不进骨架、不参与判据
  - **模板双根**（[禁止] 第三处模板实体）：skill 产物模板唯一根 = `./skills/_shared/templates/`（AI 照抄 + 门禁机械读取，随 skill 契约演进）；分发模板唯一根 = `./cli/templates/`（渲染进用户项目，随 CLI 发版）。规范内嵌骨架定位为「骨架即规则正文」，不属模板实体、不迁出
  - **下游承接项**（[必须]）：三件套记录本次迭代对**下游项目**产生的契约义务——对象项目 / 要改什么 / 是否 BREAKING / 归属哪个下游 change；无下游影响时显式写「无」。承接项是**记录**不是 change：change 限单项目，下游 change 由下游项目自建
  - **产出义务**（[必须]）：进入实施的迭代 [必须] 随迭代建立上述目录与三件套；义务随迭代建立、向前生效，存量不追溯
  - **非迭代产物**（每类一个目录，每次动作一个子目录，实例 [禁止] 平铺）：`dev-notes/governance/<YYYYmmdd-HHMMSS>/`（环境治理 / 集成收口 / 受控废弃报告，报告文件 `report.md`；三类混居，靠报告头部标识区分；master 集成验证证据落其 `evidence/` 子目录，见 `./norms/flow/AGENTS-test-flow.md` §1.2）、`dev-notes/analysis/<YYYYMMDD>-<主题>/`（分析报告，基调为「假设 -> 数据 -> 判决」，判决须含被证伪项与残留疑点，报告文件 `report.md`）、`dev-notes/host/<hostname>/`（主机治理运行证据，按主机一目录）
  - **迭代三件套齐备与对齐**（判据唯一权威）：每个进入实施的迭代，其三件套在准出与准入时刻 [必须] 齐备且上下对齐；产出时机不限定（何时写由人自主，门禁只认时刻快照）。**例外**：纯文档迭代（下方豁免条款命中且复核通过）判 `exempt`，三件套与测试计划义务整体豁免，G3 判 `not_applicable`：
    - **齐备（机械判据，供确定性校验）**：三文件存在；各文件二级标题集合 ⊇ 模板骨架的二级标题集合；每个骨架小节去掉 `<占位>` 行后非空；互引可检——requirements [必须] 带 `R-<n>` 序号标识，test-plan [必须] 以该标识引用其覆盖的需求项。判据读**执行引擎旁**的模板（模板变更须先入 master，判据不随被判 worktree 变化）
    - **对齐（语义判据，AI 判定 + 留痕）**：R 项 -> 技术决策 -> needed 测试层通过标准的链覆盖，由准出/准入环节 AI 判定，结论留痕（写入测试报告 / 收口报告）；机械校验不判语义
    - **不齐备即不通过**（fail-closed）：机械判据任一不满足即门禁不通过，无过渡期；补齐后重判——判据是存在性的，补一篇薄文档成本低，被拦即是提醒
  - **纯文档迭代豁免**（声明制 + 机械复核，未声明从严）：仅触及 `docs/`、`articles/`、`dev-notes/` 三类路径（无代码改动）的迭代，可在迭代 `README.md` 页脚声明 `**形态**：纯文档` 豁免三件套与测试计划。判定链：**未声明** -> 从严，三件套照旧（与 test-stances「未表态 = 未豁免」同构）；**已声明** -> 门禁机械复核本轮 diff ⊆ 白名单（`docs/` `articles/` `dev-notes/` 路径前缀），声明与实际不符即阻断并列出违例路径；复核通过 -> `docs_triad` 判 `exempt`、G3 判 `not_applicable`（一等结局，非 missing），准出/准入 AI 层留痕声明与复核结果。[禁止] 把「norms/」「skills/」等行为载体视作纯文档——它们是产品本体，改它们照常走全三件套。
  - **存量地层考古收敛**（2026-11-08）：前三件套时代旧树（`proposals|requirements|test-plans/<change>/`）与散置证据已按 master 第一父链 merge 还原为 `dev-notes/feature/` 迭代目录（三树文档落 `legacy/<树名>/<change名>/`、证据落迭代 `test-reports/`、README 身份锚声明还原方法）；原 `dev-notes/archive/`（史前封闭存档）拆除，根 `test-reports/master/`（master 集成验证证据）归位 `dev-notes/governance/<ts>/evidence/`。树间互引路径为时间点快照，不回改。**无主文档处置**：优先考古归位，真无主（对不上任何 change 与迭代）开 change 定去处——不开常设收容目录（总账见 `dev-notes/README.md`）。**存量项目迁移指引**（下游一次性）：布局变更经 `and update` 继承规范后，对各自 `dev-notes/` 旧形态目录按上述方法自行考古搬移——搬移用 `git mv` 保持历史可追溯、搬移前后做文件数与字节数守恒核对、映射清单与判定表留痕于执行迭代 `test-reports/`；本仓方法可参照（还原脚本形态见本仓 `dev-notes/feature/2026.11.08-converge-dev-notes-strata/test-reports/` 留痕），不作行为标准。**回落收容退役**（2026-11-13，change `retire-fallback-evidence-face`）：根 `dev-notes/test-reports/` 回落收容面拆除——门禁寻址面收窄为迭代内单路径，非迭代执行单元证据走显式 `EV_ROOT` 临时面（不入库，见 `./norms/flow/AGENTS-test-flow.md` §1.2）；存量根批次 `rebind-andops-machine-101-temp/runs/` 归位 `dev-notes/feature/2026.11.08-rebind-andops-machine-101-temp/test-reports/runs/`，其余无独立信息件清除（映射清单留痕执行迭代 `test-reports/`）。
  - **权威边界**：`dev-notes/` 与 `docs/` 承载完整文档（权威）；openspec 落地层（`openspec/changes/<x>/` 的 proposal / design）是加工/引用层，引用迭代层与规划层文档而非替代
- **落地层**：openspec 变更契约，独立目录不动，见 `./norms/flow/AGENTS-openspec.md`

完整目录布局见 `./norms/defaults/agents-defaults.yaml` 的 `layout.docs` 与 `layout.dev_notes`；三件套结构见 `./skills/_shared/templates/dev-notes/` 的三份模板（唯一权威）。

**最后更新**：2026-11-23
**版本**：3.11
**适用范围**：程序项目文档编写和维护
**参考规范**：../AGENTS.md（总规范）、./norms/core/AGENTS-project.md（通用开发规范）、./norms/core/AGENTS-test.md（测试规范）
