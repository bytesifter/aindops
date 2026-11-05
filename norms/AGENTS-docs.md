# AGENTS-docs.md 项目文档编写规范

> 本规范归属于**程序项目层**（层归属与加载条件见 `../AGENTS.md` §二）；仅程序项目加载。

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

各子目录的必建 / 条件：`docs/` 与 `getting-started/` 无条件必建；`user-guide/`、`api-reference/`、`developer-guide/`、`assets/` 按有无决定；`articles/` 有宣传文章则必须。细化链相关目录（愿景/架构/技术方案）的落点与必须性见 `./norms/AGENTS-project.md` §6.3。完整布局见 `./norms/agents-defaults.yaml` 的 `layout.docs`。文档体系四层结构（对外层 / 顶层规划层 / 迭代层 / 落地层）见 §1.8。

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

### 1.4 格式要点

- [必须] 使用 `.md` 格式，编码 UTF-8，换行符 LF
- [必须] 禁止使用 `---`（水平分割线）作为内容分隔，章节划分统一由标题层级实现（代码块内部的 `---` 不受限）
- [必须] 标题层级严格递增，不得跳级（如 `#` 后直接 `###`）
- [必须] 代码块必须标注语言类型
- [推荐] 列表符号统一使用 `-`
- [推荐] 表格展示结构化数据，引用块突出重要信息
- [推荐] 用 Mermaid 绘制流程图、时序图

### 1.5 语言规范

- [必须] 文档语言规则（中文撰写、专有名词保留、中英排版等）见 `./norms/AGENTS-language.md`
- [必须] 代码注释格式见 `./norms/AGENTS-code.md` §二

### 1.6 职责边界

文档的**修改时机**（什么变更需要同步什么文档）由本文件 §三 变更-文档映射规则定义，本章节仅规定文档的**编写格式和内容标准**。

### 1.7 技术方案落点

技术方案文档存放在 `docs/technical/<topic>/`：

| 文件 | 要求 |
|------|------|
| `docs/technical/<topic>/README.md` | 方案总览（含决策摘要） |
| `docs/technical/<topic>/<detail>.md` | 复杂方案按需拆篇，保持单一主题 |

- 每篇[必须]引用其上游架构文档章节
- 技术方案在细化链中的位置、升级类强制要求、上游确认流程见 `./norms/AGENTS-project.md` §6.3
- `docs/technical/` 承载**全局技术方案/流程**；**迭代技术方案**（本次迭代实际执行的方案）落 `dev-notes/proposals/`（见 §1.8）

### 1.8 文档体系分层

程序项目的文档产物按四层组织，本小节是**文档分层**（产物落点）的**唯一权威源**（各层目录 / 各层定位）；细化**顺序**是另一坐标，见 `./norms/AGENTS-project.md` §6.3（详见 `./norms/AGENTS-glossary.md` §三「分层 ≠ 链」）；各层子目录的细化规则见对应文件：

```
层 1  对外层        articles/                   宣传文章
层 2  顶层规划层    docs/                       roadmap / architecture / technical（全局技术方案/流程）/ user-guide / api-reference / developer-guide / assets / getting-started
层 3  迭代层        dev-notes/                  governance / requirements / proposals / test-plans / test-reports / analysis
层 4  落地层        openspec/                   proposal / specs / design / tasks
```

- **对外层**：面向社区/潜在用户的交付物，见 `./norms/AGENTS-article.md`（触发加载）
- **顶层规划层**：稳定、对外可见的规划与说明文档——回答「系统长什么样 / 往哪走」；承载细化链上游（愿景/架构/技术方案），见 `./norms/AGENTS-project.md` §6.3
- **迭代层**：过程产物、对内——回答「这次迭代实际做了什么」；治理报告、迭代需求、迭代技术方案、测试计划、测试报告与分析报告均在此层，规则见 `skills/and-env-tidy/references/governance-standards.md` §八（环境治理报告）、`skills/and-feature-admit/references/integration-standards.md` §八（集成收口报告）与 `./norms/AGENTS-test.md` §三（测试报告）
  - `dev-notes/requirements/<feature>/` 迭代需求：按 feature（一次迭代/change 的功能点）分目录，目录名 kebab-case；目录内 `README.md`（需求总览：需求清单 + 优先级 + 判据摘要 + **下游承接项**）+ 按需拆篇（复杂需求单一主题一篇）
    - **下游承接项**（[必须]）：记录本次迭代对**下游项目**产生的契约义务——对象项目 / 要改什么 / 是否 BREAKING / 归属哪个下游 change；无下游影响时显式写「无」。承接项是**记录**不是 change：change 限单项目，下游 change 由下游项目自建
  - `dev-notes/proposals/<feature>/` 迭代技术方案（区别于 `docs/technical/` 全局技术方案）：按 feature 分目录，目录名 kebab-case；目录内 `README.md`（方案总览：决策摘要）+ 按需拆篇（复杂方案单一主题一篇）
    - **产出义务**（[必须]）：以迭代为单位产出——进入实施的迭代（feature/change）[必须] 随迭代建立 `dev-notes/proposals/<迭代名>/`（齐备与对齐判据见本节「迭代三方案齐备与对齐」）；义务随迭代建立、向前生效，存量不追溯
  - `dev-notes/test-plans/<feature>/` 与 `dev-notes/test-reports/<feature>/` 见 `./norms/AGENTS-test.md` §三
  - `dev-notes/analysis/<topic>/` 分析报告：对内、过程产物、数据证据（与 test-reports 同族）；按 topic 分目录，目录名 kebab-case；目录内 `README.md`（报告主体）+ 按需拆篇（复杂数据单一主题一篇）；基调为「假设 -> 数据 -> 判决」，判决须含被证伪项与残留疑点
  - **迭代三方案齐备与对齐**（判据唯一权威）：每个进入实施的迭代，其三方案（迭代需求 / 迭代技术方案 / 测试计划）在准出与准入时刻 [必须] 在工作区齐备且上下对齐；产出时机不限定（何时写由人自主，落地层工作期间自然产出，门禁只认时刻快照）：
    - **齐备（机械判据，供确定性校验）**：`dev-notes/requirements/<迭代名>/`、`dev-notes/proposals/<迭代名>/`、`dev-notes/test-plans/<迭代名>/` 三目录同名（目录键 = 迭代名，per-change 粒度，[禁止] 跨迭代混放）；各目录 `README.md` 存在且非空壳（至少一个二级标题 + 一个引用锚）；互引可检——requirements 需求清单条目 [必须] 带 `R-<n>` 序号标识，test-plans 正文 [必须] 以该标识引用其覆盖的需求项，proposals 正文 [必须] 含迭代名
    - **对齐（语义判据，AI 判定 + 留痕）**：R 项 → 技术决策 → needed 测试层通过标准的链覆盖，由准出/准入环节 AI 判定，结论留痕（写入测试报告 / 收口报告）；机械校验不判语义
    - **不齐备即不通过**（fail-closed）：机械判据任一不满足即门禁不通过，无过渡期；补齐后重判——判据是存在性的，补一篇薄文档成本低，被拦即是提醒
  - **权威边界**：`dev-notes/` 与 `docs/` 承载完整文档（权威）；openspec 落地层（`openspec/changes/<x>/` 的 proposal / design）是加工/引用层，引用迭代层与规划层文档而非替代
- **落地层**：openspec 变更契约，独立目录不动，见 `./norms/AGENTS-openspec.md`

完整目录布局见 `./norms/agents-defaults.yaml` 的 `layout.docs` 与 `layout.dev_notes`。

## 二、LLM 工作流指南

### 2.1 项目识别

LLM 进入程序项目后，声明应用 AGENTS-docs.md 规范：

- **程序项目**："检测到程序项目，加载 AGENTS-docs.md 规范"

### 2.2 检查清单

**进入项目时：**
- [ ] 检查核心文档文件是否存在
- [ ] 确认规范选择并明确声明


**文档结构：**
- [ ] 目录结构符合规范（docs/ 必建；子目录按文档类型有无）
- [ ] articles/ 目录结构符合规范（如有宣传文章）

**文档质量：**
- [ ] README 包含必需章节
- [ ] Markdown 格式合规

**Markdown 格式：**
- [ ] 无 `---` 分割线
- [ ] 标题层级未跳级
- [ ] 代码块已标注语言类型
- [ ] 列表符号统一

**文档内容：**
- [ ] 内容清晰完整
- [ ] 内部和外部链接有效
- [ ] 术语和风格一致
- [ ] 文档可读性良好
- [ ] 文档版本与代码版本一致
- [ ] 文档语言统一为中文（技术专有名词除外）

### 2.3 文档编写要点

| 文档类型 | 必须包含 |
|----------|---------|
| README.md | 简介、特性、快速开始、安装、使用示例 |
| API 文档 | 端点说明、参数说明、请求示例、响应示例 |
| 教程文档 | 步骤说明、代码示例、预期结果 |
| 架构文档（docs/architecture/ 按枚举分篇） | 架构文档族整体覆盖系统概览/组件说明/数据流/部署说明；单篇按枚举类型含相应组成 |

## 三、变更-文档映射规则

以下映射表定义什么变更类型必须同步修改什么文档文件。propose 阶段根据此表生成具体文档任务，archive 阶段根据此表验证文档差异。

| 变更类型 | 判断关键词 | 必须修改的文档 |
|---------|-----------|--------------|
| 新增/修改 API 端点 | "接口""API""端点""路由" | `docs/api-reference/` 对应文件 |
| 新增功能/用户可见特性 | "新增""功能""特性""feature" | `README.md` + `docs/user-guide/` 对应文件 |
| 新增/修改配置项 | "配置""参数""选项""config" | `docs/getting-started/` 或 `docs/user-guide/` 配置章节 |
| 架构/模块结构调整 | "架构""模块""重构结构""拆分" | `docs/architecture/` 对应文件 |
| 愿景/路线图变更 | "roadmap""愿景""路线图""北极星" | `docs/roadmap.md` |
| 安装/部署/构建变更 | Dockerfile/docker-compose/构建脚本 | `docs/getting-started/installation.md` |
| 破坏性变更 | "breaking""不兼容""移除""废弃" | `CHANGELOG.md` + 所有受影响文档 |
| 契约 / 破坏性变更影响下游项目 | "契约""接口""BREAKING""下游""外仓" | `dev-notes/requirements/<feature>/README.md`（下游承接项） |
| 技术方案/设计决策变更 | "技术方案""设计决策""技术文档""docs/technical" | `docs/technical/<topic>/` 对应文件 |

**规则说明：**

- 目标文档文件不存在时，文档任务应包含创建该文件及必要的父目录
- 映射表依赖关键词匹配，用户可手动调整 tasks.md 中的文档任务，映射表仅作兜底
- 纯内部变更（对外接口、行为、配置无变化）允许豁免声明：`> 本文档变更无需更新：[原因]`
- 「契约 / 破坏性变更影响下游项目」面向下游项目的承接记录（见 §1.8），与本项目对外文档的「破坏性变更」行（`CHANGELOG.md`）并行、互不替代

**参考链接**：[Standard Readme](https://github.com/RichardLitt/standard-readme) · [Keep a Changelog](https://keepachangelog.com/) · [Contributor Covenant](https://www.contributor-covenant.org/)

**最后更新**：2026-11-05
**版本**：3.2
**适用范围**：程序项目文档编写和维护
**参考规范**：../AGENTS.md（总规范）、./norms/AGENTS-project.md（通用开发规范）、./norms/AGENTS-test.md（测试规范）
