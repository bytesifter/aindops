# AGENTS-test.md 测试规范

> 本规范归属于**程序项目层**（层归属与加载见 `../AGENTS.md` §二）；仅程序项目加载。本规范是**测试主题的唯一权威源**（§六.7 主题单一权威）——测试的对象与范围、分层、目录、测试计划、过程、语言专项规则正文仅在本文件维护，其他规范文件只可指针引用。测试**产物定义**（需求文档的验收标准、测试方案文档）归 `./norms/AGENTS-docs.md` 与细化链（`./norms/AGENTS-project.md` §6.3）管理，不在本文件重复。

## 一、测试对象、范围与分层

测试回答且只回答一个问题：**程序运行起来，行为符合预期吗**。据此先界定测试的**对象**与**范围**，本文其余各节都在这条边界内展开。

- **对象**：[必须] 断言程序的**运行时行为**（给定输入与状态 -> 观察输出与副作用）；[禁止] 把**不运行程序即可判定**的静态属性当作断言对象——源码结构（依赖方向、禁用依赖、目录与装配约定）、制品与文档的**正文内容**（团队规范 `AGENTS-*.md`、项目 `spec.md` / `config.yaml` / 项目 `AGENTS.md`）、以及两处声明的**一致性**
- **判据**：应可追溯到**产品需求**（证「该做什么、做对没有」）；实现细节只用于构造用例，不充当判据来源，来源见 `./norms/AGENTS-docs.md`（需求与验收标准）
- **范围**：本项目自身 x 本次迭代引入或改动的行为 x 既有行为的回归锁；不伸向团队规范、其他项目或文档一致性
- **归口**：静态结构约束归**静态分析工具 / 架构检查**（[推荐] 由项目工具链或 CI 承载）；声明与实际的一致性归**外部审计（只读、按需）**与 `§4.2` 归档一致性检查；二者 [禁止] 以测试代码承载

测试再按层级组织，从便宜到昂贵逐层递进——**便宜的检查在本地、贵的在远程**（对齐团队愿景「验证分层」，参考：ISO/IEC 29119 测试层级 https://www.iso.org/standard/79428.html）：

| 层 | 目录 | 职责 | 运行时机 | 成本取向 | 基础设施 |
|----|------|------|---------|---------|---------|
| 单元测试 | `tests/unit/` | 组件 / 函数 / 类 | 开发时即时 | 便宜 / 本地 | 零依赖（替身） |
| 系统内测试 | `tests/integration/` | 跨组件 / 接口 / 服务 | 构建 / CI | 中等 | 完整基础设施 |
| 端到端测试 | `tests/e2e/` | 全链路 / 用户场景 | 发布前 | 贵 / 按需 | 真实环境 |

- 上层测试不替代下层：端到端通过不豁免单测/集成层
- 层级选择按「验证成本 x 风险」权衡，昂贵的层按需执行

### 1.1 基础设施依赖

- 单元测试 [必须] 零依赖基础组件：协作者通过替身（内存实现 / fakeredis 等）替换，保证开发时即时、零环境前置
- 系统内与端到端测试依赖的基础设施 [推荐] 以声明式配置提供（如 docker-compose.test.yml）
- 基础设施缺失时测试 [必须] 显式跳过或快速失败，[禁止] 无限等待 / 挂死（如连接重试无超时）

## 二、测试目录

测试目录按层分子目录，测试是**持久资产**（不经过临时目录 `temp/`）：

结构默认见 `./norms/agents-defaults.yaml` 的 `layout.test`。

```
tests/
├── unit/         # 单元测试
├── integration/  # 系统内测试
└── e2e/          # 端到端测试
```

- 测试直接写入 `tests/` 对应层级目录，不经过临时目录
- 临时测试脚本 / 调试文件仍走 `temp/`（见 `./norms/AGENTS-project.md` §5.2）

## 三、测试计划与测试报告

测试计划与测试报告是测试主题的两类文档产物，同属迭代层（`dev-notes/`，见 `./norms/AGENTS-docs.md` §1.8），但分离存放：计划=事前方案、报告=事后证据。

### 3.1 测试计划（Test Plan）

测试计划是测试方案的文档载体，属于测试主题的文档类型。

- **文档类型遵循 IEEE 829（测试文档标准）与 ISO/IEC 29119（测试标准）**：引用权威源（https://standards.ieee.org/standard/829-2008.html · https://www.iso.org/standard/79428.html），不复述官方章节
- **落点**：`dev-notes/test-plans/<feature>/`——README.md（总览 + 决策摘要）+ 按需拆篇（复杂方案单一主题一篇）；按 feature 分目录
- **团队增量**（规范价值，写全）：
  - 分层映射：按 §一 三层表组织测试计划（单元 / 系统内 / 端到端）
  - **通过标准先于实现**：测试计划在技术方案阶段与实现方案互锁，验证标准先于实现（对齐愿景「方案互锁」）
  - 覆盖取舍：按「验证成本 x 风险」决定各层范围

### 3.2 测试报告（Test Report）

测试报告是测试执行的**成果物**，记录测试结果并作为验收/审计证据留存；不进 openspec（openspec 是变更过程产物），落迭代层。

- **落点**：`dev-notes/test-reports/<feature>/`——按 feature（一次迭代/change）分目录，三层各一份
- **文件**：`unit-report.md`（单元测试）/ `integration-report.md`（系统内测试）/ `e2e-report.md`（端到端测试）
- **内容要点**（每份报告）：用例数 / 通过 / 失败 / 覆盖率 / 关键风险
- 未执行层（如 e2e 按需未跑）：该层报告记「未执行」或缺省，不阻塞其他层
- 三层执行时机对应 §一 分层表（开发时即时 / 构建 CI / 发布前），各层报告在对应时点产出

## 四、测试过程

测试过程规则正文的唯一存放处（从 `./norms/AGENTS-project.md` §6.1/§6.2 迁移）。

### 4.1 TDD 原则

每个 OpenSpec 变更的 tasks.md [必须]以功能点为单位，按 TDD 循环顺序排列任务：

| 任务模式 | 说明 | 示例 |
|---------|------|------|
| `编写测试` -> `实现代码` | 同一功能点的测试先于实现 | 登录编写测试 -> 登录实现代码 |
| 测试直接写入 `tests/` | 测试是持久资产，不经过临时目录 | `tests/unit/user-auth.test.ts` |
| 无需改动归类 | 三类任务（代码实现/测试编写/文档更新）通过任务文本关键词自动归类 | `实现`->代码实现、`测试`->测试编写、`文档`->文档更新 |

★ 每项"实现代码"任务完成后[必须]运行对应测试命令确认通过；归档前[必须]运行全量测试确认无回归。

### 4.2 质量门禁（AI Quality Gate）

所有变更在 **openspec-apply-change** 阶段，AI 在输出代码前[必须]通过以下质量检查（替代 pre-commit 等本地检查工具，原 pre-commit 中的 ruff、mypy 等改为 CI 兜底）：

#### 检查项

| 检查类别 | 检查内容 | 失败处理 |
|---------|---------|---------|
| 重复模块检查 | 新建文件前 grep 现有代码是否存在相似功能 | 合并而非新建 |
| 废弃清理 | 新增功能后旧模块应标记废弃或删除 | 补充清理任务 |
| 硬编码路径 | 代码中不包含 `"./data/"`、`"config/"` 等文件系统路径 | 改为从项目配置模块读取 |
| 魔法数字 | 魔法数字是否已按 `./norms/AGENTS-code.md` §二 处置 | 提取为模块级常量 |
| 提交信息 | 提交信息是否语义化、不包含无意义词 | 拒绝提交，要求重写 |
| 归档一致性（归档前） | `openspec/config.yaml` 的 `context` 目录结构描述与当前代码一致 | 阻止归档，提示先更新 context |
| 归档一致性（归档前） | `openspec/config.yaml` 协议和技术栈描述与当前代码一致 | 阻止归档，提示先更新 config.yaml |
| 测试运行（实现代码时） | 运行对应任务的测试文件，确认新增测试通过 | 排查并解决失败问题后重试 |
| 测试运行（归档前） | 运行项目全量测试命令，确认无新增失败 | 无新增失败即通过；既有失败记录不阻断 |

#### 提交粒度约束

单个任务的代码变更范围[必须]限制在一个关注域内。

## 五、语言专项

各语言测试框架约定（从 `./norms/AGENTS-code.md` §三 迁移）：

| 语言 | 测试约定 |
|------|---------|
| TypeScript | 测试框架 / 运行器遵循 Bun 原生（`bun test`），遵循 TypeScript 官方 + ESLint / Prettier（https://www.typescriptlang.org/docs/ · https://eslint.org/） |
| Vue (TS) | 组件测试遵循 Vue 官方 Style Guide（https://vuejs.org/style-guide/），测试文件落 `tests/unit/` |
| Java | 测试用 JUnit（跟随 Gradle），遵循 Google Java Style Guide（https://google.github.io/styleguide/javaguide.html） |
| Java Spring Cloud | 集成测试用 Spring Test（跟随 Spring / Spring Cloud Alibaba 官方，https://docs.spring.io/ · https://sca.aliyun.com/），落 `tests/integration/` |
| Python | 测试用 pytest（跟随 PEP 8 / Google Python Style Guide，https://peps.python.org/pep-0008/），落 `tests/unit/` |
| Go | [必须] 测试用 Go 原生 `testing` 包（[禁止] 第三方测试框架替代），遵循 Go 官方 + Effective Go（https://go.dev/doc/effective_go） |

> 测试分层默认见 `./norms/agents-defaults.yaml` 的 `layout.test`；包结构默认见各语言 layout（如 `layout.python`）。项目以自身声明为准。

**最后更新**：2026-10-07
**版本**：1.4
**相关文件**：../AGENTS.md（主索引）、./norms/AGENTS-project.md（细化链 / 临时文件）、./norms/AGENTS-code.md（代码规范）、./norms/AGENTS-docs.md（文档类型 / 四层分层）
**参考规范**：IEEE 829、ISO/IEC 29119、TypeScript 官方、Vue Style Guide、Google Java Style Guide、Spring 官方、PEP 8、Go 官方 + Effective Go
