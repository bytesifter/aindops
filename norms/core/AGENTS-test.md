# AGENTS-test.md 测试规范

> 归属：**核心层**（测试对象 / 分层 / 目录定义，无偏离；计划 / 过程 / 报告流程见 `./flow/`）；加载条件：程序项目（见 `./AGENTS.md` §二）。本文件是测试主题的唯一权威源（`./AGENTS.md` §六.7）；栈约定见团队层 `./norms/team/AGENTS-test-conventions.md`。
> 类型：**规范正文**
>
> **团队层约定**：测试框架 / 命名 / 覆盖率等栈约定见 `./norms/team/AGENTS-test-conventions.md`（团队整份改、项目可声明特例）；本文件是核心层契约。

## 一、测试对象、范围与义务

测试回答且只回答一个问题：**程序运行起来，行为符合预期吗**。据此先界定测试的**对象**与**范围**，本文其余各节都在这条边界内展开。

- **对象**：[必须] 断言程序的**运行时行为**（给定输入与状态 -> 观察输出与副作用）；[禁止] 把**不运行程序即可判定**的静态属性当作断言对象——源码结构（依赖方向、禁用依赖、目录与装配约定）、制品与文档的**正文内容**（团队规范 `AGENTS-*.md`、项目 `spec.md` / `config.yaml` / 项目 `AGENTS.md`）、以及两处声明的**一致性**
- **判据**：应可追溯到**产品需求**（证「该做什么、做对没有」）；实现细节只用于构造用例，不充当判据来源，来源见 `./norms/core/AGENTS-docs.md`（需求与验收标准）
- **范围**：本项目自身 x 本次迭代引入或改动的行为 x 既有行为的回归锁；不伸向团队规范、其他项目或文档一致性
- **归口**：静态结构约束归**静态分析工具 / 架构检查**（执行点见 `./norms/flow/AGENTS-test-flow.md` §2.4）；声明与实际的一致性归**外部审计（只读、按需）**与 `./norms/flow/AGENTS-test-flow.md` §2.2 归档一致性检查；二者 [禁止] 以测试代码承载

### 1.1 义务：测什么单位、欠几份证据

[必须] 以**被测单位**为义务计量单位：被测单位是项目**声明面** `deploy/project.yaml` 的 `test_units` 键声明的测试对象，每单位以层标志（`unit` / `systest`）声明其负有的测试层义务（声明 schema 见 `./norms/flow/AGENTS-deploy.md` §10.1）。义务锚点是声明面清单，[禁止] 借用部署域的运行时实体「应用」（`./norms/flow/AGENTS-deploy.md` §2.1）作计量锚——有部署的项目中被测单位通常与环境内工作负载对应，零工作负载项目（工具 / CLI / 契约脚本套件）同样按声明负有义务。

[必须] 未声明 `test_units` 的项目，整个项目视为**一个被测单位**且层标志为 `unit` 与 `systest` 全有（退化规则）；[禁止] 因此免除义务。

义务数量固定为 **Σ 各被测单位的层标志数 + 1**（端到端恒为项目一份）：

| 单位 | 层 | 份数 |
|------|----|------|
| 层标志含 `unit` 的每个被测单位 | 单元测试 | 每单位 1 份 |
| 层标志含 `systest` 的每个被测单位 | 系统内测试 | 每单位 1 份 |
| 整个项目 | 端到端测试 | 项目 1 份 |

- 端到端 [禁止] 按被测单位拆分：它验的是环境承载的用户场景，拆开即退化为系统内。
- 被测单位清单取自项目声明面（`test_units`），本规范不固定其数量与名称；义务（声明面）与激活（测试计划）分离见 §1.3。

### 1.2 层：按替身边界定义

[必须] 按**替身边界**（被测目标的外沿）定义层，[禁止] 按执行位置（本地 / CI / 发布前）定义——同一个层在不同项目会落到不同位置，无法判定。层的划分对齐团队愿景「验证分层」（参考：ISO/IEC 29119 测试层级 https://www.iso.org/standard/79428.html）。

| 层 | 替身边界 | 协作者 | 判定什么 |
|----|---------|--------|---------|
| 单元测试 | 被测目标的外沿 | 全部用替身（内存实现 / fake） | 目标自身逻辑正确 |
| 系统内测试 | 单个被测单位的外沿（有部署的项目中即应用外沿） | 被测单位内部用真实件；外部依赖可用替身 | 被测单位作为一个整体可用 |
| 端到端测试 | 环境的外沿 | 全部用真实件 | 环境承载的用户场景可达 |

- [禁止] 用「跨组件」描述系统内测试：消费者看不到被测单位内部有几个组件，也不该依赖这一点。
- [必须] 上层证据不替代下层：端到端通过不豁免单元与系统内。

### 1.3 义务与激活分离

| 概念 | 每轮必须回答 | 决定什么 |
|------|-------------|---------|
| 义务 | 该单位该层**具备 / 不适用 + 理由** | 缺什么证据 |
| 激活 | 本轮**是否执行** | 这轮跑哪几层 |

- [必须] 未激活的层仍要表态；[禁止] 以「按需执行」为由省略义务声明。
- [必须] 测试计划以**机器读表态段**声明各层激活立场，格式唯一、写死如下——计划 README.md 内嵌自定义 fence 块 ` ```test-stances `：

  ```test-stances
  layer_stances:
    - layer: unit
      stance: needed
    - layer: systest
      stance: not_needed
      reason: "<不需要的理由>"
    - layer: e2e
      stance: needed
  ```

- [必须] 表态三态语义：`needed`（激活，该层按 §1.1 义务单位逐一对账证据）/ `not_needed`（显式豁免，[必须] `reason` 非空，空 `reason` 视同 `needed`）/ 段或层缺失视同 `needed`（未表态 = 未豁免，从严）。**显式表态是唯一合法豁免通道**，[禁止] 以「计划散文未提及该层」表达不需要；合并门禁按本格式机械解析（消费契约以本节 fence 定义为唯一权威），表态段与计划散文矛盾时以表态段为准，矛盾本身交 AI 门禁 / 人判。
- [必须] 测试计划声明需要的层，本轮 [必须] 产出对应证据（准出时判定，见 `./norms/flow/AGENTS-test-flow.md` §1.2）。

### 1.4 基础设施依赖

- 单元测试 [必须] 零依赖基础组件：协作者通过替身（内存实现 / fakeredis 等）替换，被测代码不得触达真实中间件，[禁止] 以执行载体回填层定义（见 §1.2）；**执行载体**由声明面 `test_units` 的 `carrier` 字段声明（见 `./norms/flow/AGENTS-deploy.md` §10.1）——本体系 `carrier` 只指这一义，其余四义另有其名（承载形态 / 承接态 / 行为面 / 迭代载体），消歧纪律见 `./norms/core/AGENTS-glossary.md` §四
- 系统内与端到端测试依赖的基础设施 [推荐] 以声明式配置提供（如 docker-compose.test.yml）
- 基础设施缺失时测试 [必须] 显式跳过或快速失败，[禁止] 无限等待 / 挂死（如连接重试无超时）；跳过的 [必须] 写理由（见 `./norms/flow/AGENTS-test-flow.md` §1.2）

## 二、测试目录

测试代码按层分子目录，测试是**持久资产**（不经过临时目录 `temp/`）。

**落点是「被测单位 × 层」，不是「项目 × 层」**：义务的计量单位是被测单位（§1.1），各单位源码树独立，因此不存在「项目级唯一的 `tests/unit/`」——该形态在多单位项目里物理上不成立（不同单位的测试分属不同语言与构建根，共享一个层级目录会把两个构建根混进同一棵树）。

落点按三级优先序判定：

1. **语言机制强制共置**：Go 的 `_test.go` 必须与所在包同目录（编译单位即包，`go test ./...` 依赖此布局，无法写成集中目录）。
2. **生态默认共置**：TypeScript 的 `*.test.ts` 与源文件同目录（测试运行器默认收集 `**/*.test.ts`）；Python 的 `<package>/tests/`（与 `pytest` 的 rootdir 习惯一致）。
3. **其余**：单位根下的 `tests/<层>/`，结构默认见 `./norms/agents-defaults.yaml` 的 `layout.test`。

- 目录是**默认值不是强制**：存量项目无需搬迁，仅新增测试遵循本节（测试证据的寻址只依赖代码树指纹，与目录形态无关）
- 测试代码直接写入上述落点，**不经过临时目录**
- 测试**证据**按执行单元分两类落迭代层（见 `./norms/flow/AGENTS-test-flow.md` §1.2）：迭代证据落 `dev-notes/feature/<YYYY.MM.DD>-<迭代>/test-reports/`，master 集成验证证据随 admit 档案袋落 `dev-notes/governance/<YYYYmmdd-HHMMSS>/evidence/`；不写进测试目录
- 临时测试脚本 / 调试文件仍走 `temp/`（见 `./norms/core/AGENTS-project.md` §5.2）

## 三、语言专项

各语言测试框架约定（约定出处：`./norms/team/AGENTS-code.md` §三）：

| 语言 | 测试运行器与约定 | 证据适配（junit 从哪来） |
|------|-----------------|------------------------|
| TypeScript | 运行器 **vitest**，遵循 TypeScript 官方 + ESLint / Prettier（https://www.typescriptlang.org/docs/ · https://eslint.org/）。以 Bun 作包管理器时[必须]写 `bun run test`——`bun test` 命中 Bun 内置运行器，不是项目配置的 vitest | `native`（`vitest run --reporter=junit --outputFile=<文件>`） |
| Vue (TS) | 组件测试遵循 Vue 官方 Style Guide（https://vuejs.org/style-guide/），运行器同 TypeScript（vitest + `@vue/test-utils`），测试文件与组件同目录（`*.test.ts`，§二 ②） | `native`（同 TypeScript） |
| Java | 测试用 JUnit（跟随 Gradle），遵循 Google Java Style Guide（https://google.github.io/styleguide/javaguide.html） | `project-config`（Gradle 须开 `test { reports { junitXml.required = true } }`；默认关闭） |
| Java Spring Cloud | 集成测试用 Spring Test（跟随 Spring / Spring Cloud Alibaba 官方，https://docs.spring.io/ · https://sca.aliyun.com/），落点按 §二：需独立构建根时为单位根 `tests/systest/` | `project-config`（继承 Java，同一 Gradle 配置） |
| Python | 测试用 pytest（跟随 PEP 8 / Google Python Style Guide，https://peps.python.org/pep-0008/），落 `<package>/tests/`（§二 ②） | `native`（`pytest --junitxml=<文件>`，核心内置） |
| Go | [必须] 测试用 Go 原生 `testing` 包（[禁止] 第三方测试框架替代），遵循 Go 官方 + Effective Go（https://go.dev/doc/effective_go）；`_test.go` 必须与所在包同目录（§二 ①，语言机制强制） | `converter:<仓内相对路径>`（`go test -json` 无原生 junit 输出，项目[必须]自备转换器；默认命名 `scripts/gotest-junit.py`，实际路径以项目声明为准） |

**证据适配**这一列回答「junit XML 从哪来」——层证据由 junit 归并成 `summary.json` 的 `counts`，没有 junit 就没有计数。值域三值：`native` = 运行器自带 junit 输出；`converter:<仓内相对路径>` = 需由仓内转换器把运行器原始输出转成 junit；`project-config` = 需项目侧构建配置开启 junit 报告（镜像管不着）。**这一格留空**等于把「证据从哪来」留给落地时现猜——第一个该语言的项目会拿到一份无法归并的证据。

**执行载体语言**：系统内 / 端到端测试的语言由项目**执行载体声明**（声明面 `test_units` 的 `carrier` 字段，见 `./norms/flow/AGENTS-deploy.md` §10.1）决定（如共享 runner 镜像栈即 `shared-runner`），与被测应用语言解耦；执行载体即应用自身运行时（如上表 Spring Test 在应用 JVM 内）则自然一致。[禁止] 以「应用是某语言」回填执行载体选择——测试侧语言不约束应用技术栈，反之亦然；执行载体选型的决策理由留技术方案文档（细化链见 `./norms/core/AGENTS-project.md` §6.3），声明面只落结论。

> 测试分层默认见 `./norms/agents-defaults.yaml` 的 `layout.test`；包结构默认见各语言 layout（如 `layout.python`）。项目以自身声明为准。

**最后更新**：2026-12-10
**版本**：2.20
**相关文件**：./AGENTS.md（主索引）、./norms/core/AGENTS-project.md（细化链 / 临时文件）、./norms/team/AGENTS-code.md（代码规范）、./norms/core/AGENTS-docs.md（文档类型 / 四层分层）
**参考规范**：IEEE 829、ISO/IEC 29119、TypeScript 官方、Vue Style Guide、Google Java Style Guide、Spring 官方、PEP 8、Go 官方 + Effective Go
