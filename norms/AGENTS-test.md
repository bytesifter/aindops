# AGENTS-test.md 测试规范

> 本规范归属于**程序项目层**（层归属与加载见 `../AGENTS.md` §二）；仅程序项目加载。本规范是**测试主题的唯一权威源**（§六.7 主题单一权威）——测试的对象与范围、分层、目录、测试计划、过程、语言专项规则正文仅在本文件维护，其他规范文件只可指针引用。测试**产物定义**（需求文档的验收标准、测试方案文档）归 `./norms/AGENTS-docs.md` 与细化链（`./norms/AGENTS-project.md` §6.3）管理，不在本文件重复。
>
> **business 约定**：测试框架 / 命名 / 覆盖率等栈约定见 `./business/AGENTS-test-conventions.md`（业务项目可改）；本文件是 core 契约。

## 一、测试对象、范围与义务

测试回答且只回答一个问题：**程序运行起来，行为符合预期吗**。据此先界定测试的**对象**与**范围**，本文其余各节都在这条边界内展开。

- **对象**：[必须] 断言程序的**运行时行为**（给定输入与状态 -> 观察输出与副作用）；[禁止] 把**不运行程序即可判定**的静态属性当作断言对象——源码结构（依赖方向、禁用依赖、目录与装配约定）、制品与文档的**正文内容**（团队规范 `AGENTS-*.md`、项目 `spec.md` / `config.yaml` / 项目 `AGENTS.md`）、以及两处声明的**一致性**
- **判据**：应可追溯到**产品需求**（证「该做什么、做对没有」）；实现细节只用于构造用例，不充当判据来源，来源见 `./norms/AGENTS-docs.md`（需求与验收标准）
- **范围**：本项目自身 x 本次迭代引入或改动的行为 x 既有行为的回归锁；不伸向团队规范、其他项目或文档一致性
- **归口**：静态结构约束归**静态分析工具 / 架构检查**（执行点见 §4.4）；声明与实际的一致性归**外部审计（只读、按需）**与 `§4.2` 归档一致性检查；二者 [禁止] 以测试代码承载

### 1.1 义务：测什么单位、欠几份证据

[必须] 以**被测单位**为义务计量单位：被测单位是项目**声明面** `deploy/project.yaml` 的 `test_units` 键声明的测试对象，每单位以层标志（`unit` / `systest`）声明其负有的测试层义务（声明 schema 见 `./norms/AGENTS-deploy.md` §10.1）。义务锚点是声明面清单，[禁止] 借用部署域的运行时实体「应用」（`./norms/AGENTS-deploy.md` §2.1）作计量锚——有部署的项目中被测单位通常与环境内工作负载对应，零工作负载项目（工具 / CLI / 契约脚本套件）同样按声明负有义务。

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
- [必须] 测试计划声明需要的层，本轮 [必须] 产出对应证据（准出时判定，见 §3.2）。

### 1.4 基础设施依赖

- 单元测试 [必须] 零依赖基础组件：协作者通过替身（内存实现 / fakeredis 等）替换，被测代码不得触达真实中间件，[禁止] 以执行载体回填层定义（见 §1.2）；执行载体由声明面 `test_units` 的 `carrier` 字段声明（见 `./norms/AGENTS-deploy.md` §10.1）
- 系统内与端到端测试依赖的基础设施 [推荐] 以声明式配置提供（如 docker-compose.test.yml）
- 基础设施缺失时测试 [必须] 显式跳过或快速失败，[禁止] 无限等待 / 挂死（如连接重试无超时）；跳过的 [必须] 写理由（见 §3.2）

## 二、测试目录

测试代码按层分子目录，测试是**持久资产**（不经过临时目录 `temp/`）。

**落点是「被测单位 × 层」，不是「项目 × 层」**：义务的计量单位是被测单位（§1.1），各单位源码树独立，因此不存在「项目级唯一的 `tests/unit/`」——该形态在多单位项目里物理上不成立（不同单位的测试分属不同语言与构建根，共享一个层级目录会把两个构建根混进同一棵树）。

落点按三级优先序判定：

1. **语言机制强制共置**：Go 的 `_test.go` 必须与所在包同目录（编译单位即包，`go test ./...` 依赖此布局，无法写成集中目录）。
2. **生态默认共置**：TypeScript 的 `*.test.ts` 与源文件同目录（测试运行器默认收集 `**/*.test.ts`）；Python 的 `<package>/tests/`（与 `pytest` 的 rootdir 习惯一致）。
3. **其余**：单位根下的 `tests/<层>/`，结构默认见 `./norms/agents-defaults.yaml` 的 `layout.test`。

- 目录是**默认值不是强制**：存量项目无需搬迁，仅新增测试遵循本节（测试证据的寻址只依赖代码树指纹，与目录形态无关）
- 测试代码直接写入上述落点，**不经过临时目录**
- 测试**证据**按执行单元分两类落迭代层（见 §3.2）：迭代证据落 `dev-notes/feature/<YYYY.MM.DD>-<迭代>/test-reports/`，master 集成验证证据随 admit 档案袋落 `dev-notes/governance/<YYYYmmdd-HHMMSS>/evidence/`；不写进测试目录
- 临时测试脚本 / 调试文件仍走 `temp/`（见 `./norms/AGENTS-project.md` §5.2）

## 三、测试计划与测试证据

测试计划与测试证据是测试主题的两类文档产物，同属迭代层（`dev-notes/`，见 `./norms/AGENTS-docs.md` §1.8），但分离存放：计划=事前方案、证据=事后事实。

### 3.1 测试计划（Test Plan）

测试计划是测试方案的文档载体，属于测试主题的文档类型。

- **文档类型遵循 IEEE 829（测试文档标准）与 ISO/IEC 29119（测试标准）**：引用权威源（https://standards.ieee.org/standard/829-2008.html · https://www.iso.org/standard/79428.html），不复述官方章节
- **落点**：`dev-notes/feature/<YYYY.MM.DD>-<迭代>/test-plan.md`——迭代目录内的固定文件名，结构以 `./skills/_shared/templates/dev-notes/test-plan.md` 为**唯一权威**（含 `test-stances` 机器读表态段）；**按迭代分目录**（迭代 = worktree = 分支 = feature，见 `./norms/AGENTS-docs.md` §1.8），准出与合并门禁按分支解析出的迭代目录读取
- **团队增量**（规范价值，写全）：
  - 分层映射：按 §1.2 三层**逐层**表态（层粒度；单位维度的义务由声明面 `test_units` 承载，无需逐单位表态，见 §1.1）：[必须] 以 §1.3 机器读表态段（` ```test-stances `）声明 `needed` / `not_needed`；声明 `not_needed` 的 [必须] 写理由；散文承载范围细节与决策依据，激活立场以表态段为准
  - **通过标准先于实现**：测试计划在技术方案阶段与实现方案互锁，验证标准先于实现（对齐愿景「方案互锁」）
  - 覆盖取舍：按「验证成本 x 风险」决定各层范围
  - **无计划即阻断**：准出与合并门禁只认计划表态——无计划 = 未表态 = 未豁免（§1.3 同向从严），[禁止] 以「本 change 不测」为由跳过计划；文档 / 规范型 change 的计划只需表态段三层 `not_needed`（各带非空理由），不要求测试设计正文。**唯一例外**：纯文档迭代（页脚声明 `**形态**：纯文档` 且门禁机械复核通过，判据见 `./norms/AGENTS-docs.md` §1.8「纯文档迭代豁免」）G3 判 `not_applicable`——计划与三件套义务整体豁免，属一等结局，非「有计划无表态」
- [禁止] 跨迭代混放：一个迭代的计划只描述该迭代的验证范围（准出与合并门禁按迭代目录读取）

### 3.2 测试证据（Test Evidence）

测试证据是测试执行的**成果物**：它记录事实、作为准出与合并门禁的输入、并留作审计证据；不进 openspec（openspec 是变更过程产物），落迭代层。

- **落点**：按执行单元分两类，两类内部结构一致——迭代证据落 `dev-notes/feature/<YYYY.MM.DD>-<迭代>/test-reports/`；master 集成验证证据随 admit 档案袋落 `dev-notes/governance/<YYYYmmdd-HHMMSS>/evidence/`（master 非迭代执行单元，收口产物不进门禁证据扫描面；**一轮 admit 一个档案袋目录**——T2 全层经显式 `EV_ROOT` 固定，判据见 `skills/and-feature-admit/references/integration-standards.md` §九）。均按「层 × 被测单位」组织（`<执行单元>` 只是**组织标签**，不参与任何判定）：

  ```
  <证据根>/latest/<层>/<被测单位>/summary.json    单元 / 系统内（每个被测单位一份）
  <证据根>/latest/e2e/summary.json                端到端（整个项目一份）
  <证据根>/latest/<层>/<被测单位>/report.md       人读面
  <证据根>/runs/<时间戳>-<指纹前 7 位>/...    每次执行的留档（留档闭集：junit.xml / rc.txt / suites.rc / summary.json，[禁止] 日志类 `*.log` 进留档）
  ```

  （`<证据根>` = 迭代 `test-reports/` 或 governance 档案袋 `evidence/`；档案袋平铺不设 `latest/` 指针层——`evidence/<层>/...` 直接平铺，`runs/` 落 `evidence/runs/`。）

- **非迭代执行单元证据面**：契约沙箱 / 违规直跑 / 散装手动验证等非迭代执行单元的证据面 = 显式 `EV_ROOT` 指定的**临时面**（不入库、不常驻、轮次即弃），[禁止] 向 `dev-notes/` 持久落证据（根回落收容已退役，史实见 `./norms/AGENTS-docs.md` §1.8）

- **目标机运行期证据落点 = 一次性域**：测试执行**在目标机**产生原始件时，运行期 [必须] 落**一次性域**（落点与清理约定见 `./norms/AGENTS-deploy.md` §五），[禁止] 直接落迭代分支工作树——工作树里长未跟踪证据会让 `git worktree remove` 在生命周期终点被拒（判据见 `skills/_shared/references/safety-redlines.md` §三）。交付时经**收证回传**入迭代 `test-reports/runs/`（义务见 `skills/and-feature-qualify/references/verify-standards.md` §七 与 `skills/and-feature-admit/references/integration-standards.md` §八）。
- **「证据不入工作树」的可验判据**（取证后就地可查，容器见 `./norms/AGENTS-deploy.md` §七）：目标机该分支工作树 `git status --porcelain -uall` 输出为空即合规；非空 → 修落点后重取，[禁止] 以「工作树里的副本」替代回传。

- **寻址按指纹**：证据归属哪一棵代码树只由 `summary.json` 的 `code_fingerprint` 判定——合并门禁在**迭代内 `test-reports/latest/**`** 内逐「层 × 被测单位」定位指纹相等的证据（只扫 `latest/`，不扫 `runs/`；governance 档案袋证据是收口产物，不参与门禁寻址），[禁止] 以目录名与迭代名 / 分支名是否相符来判定证据有效性

- **每份证据双文件**（机器读面 + 人读面的实现形态，三面定义见 `./norms/AGENTS-writing.md` §11.1）：[必须] 同时产出 `summary.json`（机器读面，判定唯一输入）与由它渲染的 `report.md`（人读面）
- **`summary.json` 必含字段**：`layer` / `unit` / `status` / `code_fingerprint` / `counts`（`unit` = 被测单位；端到端记 `null`）；unit / systest 证据 [必须] 另含 `carrier`（执行载体，取声明面 `test_units` 的 `carrier`，见 `./norms/AGENTS-deploy.md` §10.1；端到端 / 退化单位无声明则 [必须] **省略字段**，[禁止] 写 `null`——本字段口径以本条为唯一权威，实现面注释与模板措辞从属）；`status` 非 `pass` 时 [必须] 含 `reason`
- **`status` 三态**：`pass` / `fail` / `not_executed`；[必须] 由**收集方**判定，被执行的容器只报事实（容器崩溃时无法自证）
- **计数五桶**：通过 / 失败 / 错误 / 跳过 / 未执行；未采集的计数 [必须] 写 `null`，[禁止] 写 `0`
- **计数口径**：计数单元 = 被测框架的**原子用例**；无法产出原子计数的套件级执行（如 shell 套件整包执行）按套件计 1 例，且 [必须] 在 `report.md` 标注计数口径
- **跳过**：[必须] 写理由（真实外部依赖可跳过）；空理由记 `invalid_skips`，该证据判 `fail`
- **零用例或全部跳过** [必须] 判 `not_executed`（[禁止] 判 `pass`）
- **代码指纹**：`summary.json` [必须] 记被测代码的树指纹（排除面按**路径段**匹配——排除段作为任一路径段出现即排除——证据 / 收口报告自身入库不使证据失效，治理报告记录指纹本身、留在树内会使证据自指过期）。排除段闭集的**唯一权威** = `./norms/agents-defaults.yaml` 的 `fingerprint.excludes`（实现常量是它的投影，parity 由单测守卫；改排除面即换指纹口径，存量证据按口径三态如实报红、重取即愈）。语义判据：**记账面**（进度勾选 `tasks.md`、运行时清单 `lifecycle.json`、治理台账 `issues.md` / `backlog.md`——三者各有自己的守卫面：completeness 判定 / 生命周期清单 checker / 台账 checker，指纹只守被测面）与**交付内容**（`docs/` / `articles/`，F-27 先例）出树；被测与一致性对象（`skills/` / `norms/` / `scripts/` / `deploy/` 等）保持计入。迭代三件套（`requirements.md` / `design.md` / `test-plan.md`，判据见 `./norms/AGENTS-docs.md` §1.8）[必须] 保持计入：三件套是被验证对象的一部分，证据指纹必须覆盖含计划的树（faf43de 教训：被验证对象已变而证据照旧即诚实性损失）；被测代码改任一字即失效，证据须重跑。取证后至收口前材料冻结是**契约预期**：期间 [推荐] 冻结全树改动，任何改动（含三件套）都使已取证据指纹过期，[必须] 重跑取证后再收口
- **未执行** [禁止] 以「文件缺省」表达；[必须] 产出 `not_executed` 证据并写明原因
- **用例数变化** [推荐] 在 `report.md` 中列出（相对上一轮），供人判断覆盖是否被稀释
- **接口清单核对**（系统内测试）：项目 [推荐] 在声明面声明被测单位接口清单；已声明的，收集方 [必须] 核对「触达 ⊇ 全集」，缺口判 `fail`（fail-closed，与 `./norms/AGENTS-deploy.md` §三镜像清单核对同构），[禁止] 记入 `invalid_skips`（该字段仅承载无理由跳过）；`report.md` [必须] 含核对段（清单数 / 触达数 / 缺口）；未声明的记不适用，不豁免其余义务
- `report.md` 体例见 `../skills/_shared/templates/test-report.md`
- 三层执行时机见 §4.3

## 四、测试过程

测试过程规则正文的唯一存放处（从 `./norms/AGENTS-project.md` §6.1/§6.2 迁移）。

### 4.1 tasks.md 组织规则（唯一权威指针）

tasks.md 的组织与 TDD 配对排列规则（功能点配对、三类任务归类、任务内容边界、收口指派禁令、闭环触发归上层）**唯一权威**为 `./norms/AGENTS-openspec.md` §二；本规范不再承载该主题正文。测试过程本身（质量门禁、执行顺序）见 §4.2 / §4.3。

### 4.2 质量门禁（AI Quality Gate）

所有变更在 **openspec-apply-change** 阶段，AI 在输出代码前[必须]通过以下质量检查（替代 pre-commit 等本地检查工具；原 pre-commit 中的 ruff、mypy 等属**静态检查**，执行点见 §4.4，不在本节）：

#### 检查项

| 检查类别 | 检查内容 | 失败处理 |
|---------|---------|---------|
| 重复实现检查 | 新建文件 / 模块前是否已按 `./norms/AGENTS-code.md` §1.6 检查现有实现 | 按 §1.6 重叠分档处置 |
| 废弃清理 | 新增功能后旧模块应标记废弃或删除 | 补充清理任务 |
| 硬编码路径 | 代码中不包含 `"./data/"`、`"config/"` 等文件系统路径 | 改为从项目配置模块读取 |
| 魔法数字 | 魔法数字是否已按 `./norms/AGENTS-code.md` §1.2 处置 | 提取为模块级常量 |
| 提交信息 | 是否符合 `./norms/AGENTS-project.md` §5.1 | 按 §5.1 重写 |
| 归档一致性（归档前） | `openspec/config.yaml` 的 `context` 目录结构描述与当前代码一致 | 阻止归档，提示先更新 context |
| 归档一致性（归档前） | `openspec/config.yaml` 协议和技术栈描述与当前代码一致 | 阻止归档，提示先更新 config.yaml |
| 场景覆盖（归档前） | openspec 行为契约的场景与具名测试的映射完备（每个场景至少被一个具名测试锁定）且可机械核对；无行为契约的单位记不适用 | 补具名测试，或在测试计划声明豁免并写理由 |
| 测试运行（实现代码时） | 运行对应任务的测试文件，确认新增测试通过 | 排查并解决失败问题后重试 |
| 测试运行（归档前） | 运行项目全量测试命令，确认无新增失败 | 无新增失败即通过；既有失败记录不阻断 |

#### 提交粒度约束

单个任务的代码变更范围[必须]限制在一个关注域内。

### 4.3 执行顺序

[必须] 单元测试先于构建生产镜像；单元测试失败即停，[禁止] 继续构建任何生产镜像。

- 若以镜像承载测试，测试器镜像 [禁止] 与生产镜像混同（测试器与运行件分离）
- [必须] 系统内测试跑在**构建产物**上（如 `FROM <生产镜像>`）；[禁止] 另起一套源码镜像——否则退化为第二个单元测试
- 入口动词与退出码见 `./norms/AGENTS-deploy.md` §三

具体步骤由执行方编排；本规范只固定跨项目的顺序不变量。

### 4.4 静态检查（独立于测试层）

**对象边界**：静态检查判定的是**不运行程序即可判定的源码属性**——语法、格式、类型、lint 规则、规范自洽。按 §一 的对象边界，这类属性[禁止]被裹成测试用例充当断言对象：把 lint 结果写进用例的 `counts`，会让「21 个用例通过」既无法区分行为回归与格式问题，也让「测试通过」这句话失去可判读性。

**与测试层的分工**：[必须]各自独立成证据、独立判定。测试回答「程序行为对不对」，静态检查回答「源码形态合不合规」；[禁止]互相顶替——静态检查全绿不构成测试通过，测试全绿也不构成静态检查通过。

**执行载体**：每条检查[必须]绑定一个 `test_units` 中**已声明**的被测单位（`unit` 字段），复用该单位的 `carrier` 与**同一份源码树**。检查[禁止]在门禁宿主机上直接执行：执行机是薄基线（`./norms/AGENTS-deploy.md` §6.2），装语言工具链会破该边界。

**声明面**：项目在 `deploy/project.yaml` 的 `static_checks` 声明（schema 见 `./norms/AGENTS-deploy.md` §10.1），每项 `name` + `cmd` + `unit`。`cmd` 由项目自选，本规范只给推荐工具与命令（见 `./norms/AGENTS-code.md` §三）；[禁止]在本规范固定具体工具。

**产物形态**：`dev-notes/feature/<YYYY.MM.DD>-<迭代>/test-reports/latest/checks/<name>.json`（迭代）、`dev-notes/governance/<YYYYmmdd-HHMMSS>/evidence/checks/<name>.json`（master 集成验证），字段 `{name, unit, cmd, rc, code_fingerprint, ts}`。判定：`rc = 0` → `pass`；`rc ≠ 0` → `fail`；声明的检查无证据 → `not_executed`；`code_fingerprint` 与当前代码树不符 → `stale`（视同未执行，重跑即愈）。[禁止]并入层证据 `summary.json` 的 `counts` 五桶——那五桶的语义是「测试用例五桶」，混入检查会让计数失真。

**未声明的语义**：`static_checks` 键**缺失** = 未表态，只记一条备注、**不阻断**（声明驱动而非缺失驱动，与 §1.1 的 `test_units` 退化同构）；`static_checks: []` = 显式声明「本项目无静态检查」，放行。一旦声明，证据缺失与 `rc ≠ 0` 均**阻断**合并。

### 4.5 环境现场恢复（测试副产物）

[必须] 测试用例在共享环境（目标机 / 集群）物化的派生对象（如测试自造的一次性假分支名经入口物化的命名空间）在用例退出前经入口回收，或在用例内声明该对象由既有机制收管（如测试 Job 的 `ttlSecondsAfterFinished`）并写明该机制覆盖的对象面。[禁止] 将此类对象的清理寄托于分支生命周期终点——假分支名物化的对象没有可到达的生命周期终点，生命周期回收事件（`./norms/AGENTS-deploy.md` §八）对其永不触发。用例遗漏的残留由兜底归属回收（`./norms/AGENTS-deploy.md` §八），不构成对用例义务的豁免。回收动词与判据的机制权威见 `./norms/AGENTS-deploy.md` §三 与 §3.2（本条义务已本地完整表述，引用为机制导航，不随彼处加载与否改变）。

## 五、语言专项

各语言测试框架约定（从 `./norms/AGENTS-code.md` §三 迁移）：

| 语言 | 测试运行器与约定 | 证据适配（junit 从哪来） |
|------|-----------------|------------------------|
| TypeScript | 运行器 **vitest**，遵循 TypeScript 官方 + ESLint / Prettier（https://www.typescriptlang.org/docs/ · https://eslint.org/）。以 Bun 作包管理器时[必须]写 `bun run test`——`bun test` 命中 Bun 内置运行器，不是项目配置的 vitest | `native`（`vitest run --reporter=junit --outputFile=<文件>`） |
| Vue (TS) | 组件测试遵循 Vue 官方 Style Guide（https://vuejs.org/style-guide/），运行器同 TypeScript（vitest + `@vue/test-utils`），测试文件与组件同目录（`*.test.ts`，§二 ②） | `native`（同 TypeScript） |
| Java | 测试用 JUnit（跟随 Gradle），遵循 Google Java Style Guide（https://google.github.io/styleguide/javaguide.html） | `project-config`（Gradle 须开 `test { reports { junitXml.required = true } }`；默认关闭） |
| Java Spring Cloud | 集成测试用 Spring Test（跟随 Spring / Spring Cloud Alibaba 官方，https://docs.spring.io/ · https://sca.aliyun.com/），落点按 §二：需独立构建根时为单位根 `tests/systest/` | `project-config`（继承 Java，同一 Gradle 配置） |
| Python | 测试用 pytest（跟随 PEP 8 / Google Python Style Guide，https://peps.python.org/pep-0008/），落 `<package>/tests/`（§二 ②） | `native`（`pytest --junitxml=<文件>`，核心内置） |
| Go | [必须] 测试用 Go 原生 `testing` 包（[禁止] 第三方测试框架替代），遵循 Go 官方 + Effective Go（https://go.dev/doc/effective_go）；`_test.go` 必须与所在包同目录（§二 ①，语言机制强制） | `converter:<仓内相对路径>`（`go test -json` 无原生 junit 输出，项目[必须]自备转换器；默认命名 `scripts/gotest-junit.py`，实际路径以项目声明为准） |

**证据适配**这一列回答「junit XML 从哪来」——层证据由 junit 归并成 `summary.json` 的 `counts`，没有 junit 就没有计数。值域三值：`native` = 运行器自带 junit 输出；`converter:<仓内相对路径>` = 需由仓内转换器把运行器原始输出转成 junit；`project-config` = 需项目侧构建配置开启 junit 报告（镜像管不着）。**这一格留空**等于把「证据从哪来」留给落地时现猜——第一个该语言的项目会拿到一份无法归并的证据。

**载体语言**：系统内 / 端到端测试的语言由项目**执行载体声明**（声明面 `test_units` 的 `carrier` 字段，见 `./norms/AGENTS-deploy.md` §10.1）决定（如共享 runner 镜像栈即 `shared-runner`），与被测应用语言解耦；载体即应用自身运行时（如上表 Spring Test 在应用 JVM 内）则自然一致。[禁止] 以「应用是某语言」回填载体选择——测试侧语言不约束应用技术栈，反之亦然；载体选型的决策理由留技术方案文档（细化链见 `./norms/AGENTS-project.md` §6.3），声明面只落结论。

> 测试分层默认见 `./norms/agents-defaults.yaml` 的 `layout.test`；包结构默认见各语言 layout（如 `layout.python`）。项目以自身声明为准。

**最后更新**：2026-11-23
**版本**：2.15
**相关文件**：../AGENTS.md（主索引）、./norms/AGENTS-project.md（细化链 / 临时文件）、./norms/AGENTS-code.md（代码规范）、./norms/AGENTS-docs.md（文档类型 / 四层分层）
**参考规范**：IEEE 829、ISO/IEC 29119、TypeScript 官方、Vue Style Guide、Google Java Style Guide、Spring 官方、PEP 8、Go 官方 + Effective Go
