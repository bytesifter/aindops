# AGENTS-test-flow.md 测试流程规范（流程层）

> 归属：**流程层**（AINDops 内置流程，可调整与扩充，机制另立）；测试对象 / 分层 / 目录定义见 `./norms/core/AGENTS-test.md`；加载条件：迭代准出、测试计划与证据环节（见 `./AGENTS.md` §二）。
> 类型：**规范正文**

## 一、测试计划与测试证据

测试计划与测试证据是测试主题的两类文档产物，同属迭代层（`dev-notes/`，见 `./norms/core/AGENTS-docs.md` §1.8），但分离存放：计划=事前方案、证据=事后事实。

### 1.1 测试计划（Test Plan）

测试计划是测试方案的文档落点，属于测试主题的文档类型。

- **文档类型遵循 IEEE 829（测试文档标准）与 ISO/IEC 29119（测试标准）**：引用权威源（https://standards.ieee.org/standard/829-2008.html · https://www.iso.org/standard/79428.html），不复述官方章节
- **落点**：`dev-notes/feature/<YYYY.MM.DD>-<迭代>/test-plan.md`——迭代目录内的固定文件名，结构以 `./skills/_shared/templates/dev-notes/test-plan.md` 为**唯一权威**（含 `test-stances` 机器读表态段）；**按迭代分目录**（迭代身份见 `./norms/core/AGENTS-docs.md` §1.8 声明制），准出与合并门禁按分支解析出的迭代目录读取
- **团队增量**（规范价值，写全）：
  - 分层映射：按 §1.2 三层**逐层**表态（层粒度；单位维度的义务由声明面 `test_units` 承载，无需逐单位表态，见 §1.1）：[必须] 以 `./norms/core/AGENTS-test.md` §1.3 机器读表态段（` ```test-stances `）声明 `needed` / `not_needed`；声明 `not_needed` 的 [必须] 写理由；散文承载范围细节与决策依据，激活立场以表态段为准
  - **通过标准先于实现**：测试计划在技术方案阶段与实现方案互锁，验证标准先于实现（对齐愿景「方案互锁」）
  - **通过标准以证据根可寻址判据陈述**：「通过标准」[必须] 写成可机械寻址的判据（层 × 被测单位 × 计数 / `checks/<name>` 的 rc / 明确阈值），[禁止] 只写叙述性演练描述；计划与实际执行偏离时 [必须] 走偏差记账（见 `./skills/aind-feature-qualify/references/verify-standards.md` §七）并**追加更正注记**，[禁止] 回改正文（正文是「当时怎么计划的」的事实记录）
  - 覆盖取舍：按「验证成本 x 风险」决定各层范围
  - **无计划即阻断**：准出与合并门禁只认计划表态——无计划 = 未表态 = 未豁免（`./norms/core/AGENTS-test.md` §1.3 同向从严），[禁止] 以「本 change 不测」为由跳过计划；文档 / 规范型 change 的计划只需表态段三层 `not_needed`（各带非空理由），不要求测试设计正文。**唯一例外**：纯文档迭代（页脚声明 `**形态**：纯文档` 且门禁机械复核通过，判据见 `./norms/core/AGENTS-docs.md` §1.8「纯文档迭代豁免」）G3 判 `not_applicable`——计划与三件套义务整体豁免，属一等结局，非「有计划无表态」
- [禁止] 跨迭代混放：一个迭代的计划只描述该迭代的验证范围（准出与合并门禁按迭代目录读取）

### 1.2 测试证据（Test Evidence）

测试证据是测试执行的**成果物**：它记录事实、作为准出与合并门禁的输入、并留作审计证据；不进 openspec（openspec 是变更过程产物），落迭代层。

- **落点**：按执行单元分两类，两类内部结构一致——迭代证据落 `dev-notes/feature/<YYYY.MM.DD>-<迭代>/test-reports/`；master 集成验证证据随 admit 档案袋落 `dev-notes/governance/<YYYYmmdd-HHMMSS>/evidence/`（master 非迭代执行单元，收口产物不进门禁证据扫描面；**一轮 admit 一个档案袋目录**——T2 全层经显式 `EV_ROOT` 固定，判据见 `skills/aind-feature-admit/references/integration-standards.md` §九）。均按「层 × 被测单位」组织（`<执行单元>` 只是**组织标签**，不参与任何判定）：

  ```
  <证据根>/latest/<层>/<被测单位>/summary.json    单元 / 系统内（每个被测单位一份）
  <证据根>/latest/e2e/summary.json                端到端（整个项目一份）
  <证据根>/latest/<层>/<被测单位>/report.md       人读面
  <证据根>/runs/<时间戳>-<指纹前 7 位>/...    每次执行的留档（留档闭集：junit.xml / rc.txt / suites.rc / summary.json，[禁止] 日志类 `*.log` 进留档）
  ```

  （`<证据根>` = 迭代 `test-reports/` 或 governance 档案袋 `evidence/`；档案袋平铺不设 `latest/` 指针层——`evidence/<层>/...` 直接平铺，`runs/` 落 `evidence/runs/`。）

- **非迭代执行单元证据面**：契约沙箱 / 违规直跑 / 散装手动验证等非迭代执行单元的证据面 = 显式 `EV_ROOT` 指定的**临时面**（不入库、不常驻、轮次即弃），[禁止] 向 `dev-notes/` 持久落证据（根回落收容已退役，史实见 `./norms/core/AGENTS-docs.md` §1.8）

- **`runs/` 保留窗口与外置指针**（F-142）：每个证据根保留 `latest/` + 最近 3 个 run 目；更早轮次可经 `skills/_shared/scripts/runs_evidence.py externalize` 外置到 `~/.aindops/evidence/<namespace>/runs/`，同根 `runs/manifest.jsonl` 留指针；门 11 通过后、证据提交前执行；[禁止] 历史重写，[禁止] 与 `dev-notes/raw/manifest.jsonl` 混账。
- **目标机运行期证据落点 = 一次性域**：测试执行**在目标机**产生原始件时，运行期 [必须] 落**一次性域**（落点与清理约定见 `./norms/flow/AGENTS-deploy.md` §五），[禁止] 直接落迭代分支工作树——工作树里长未跟踪证据会让 `git worktree remove` 在生命周期终点被拒（判据见 `skills/_shared/references/safety-redlines.md` §三）。交付时经**收证回传**入迭代 `test-reports/runs/`（义务见 `skills/aind-feature-qualify/references/verify-standards.md` §七 与 `skills/aind-feature-admit/references/integration-standards.md` §八）。
- **「证据不入工作树」的可验判据**（取证后就地可查，容器见 `./norms/flow/AGENTS-deploy.md` §七）：目标机该分支工作树 `git status --porcelain -uall` 输出为空即合规；非空 → 修落点后重取，[禁止] 以「工作树里的副本」替代回传。
- **e2e 步骤事实的落点**：e2e 证据的逐动词 rc 记入 `summary.json` 的 `steps`（机器读面；键 = 步骤名、值 = rc），阶段计量记 `timing`——「演进了几步、每步成不成」由此可复算；[禁止] 以「原始件完整性」为由把零消费者的日志类文件塞进 `runs/` 留档闭集（闭集见上）。

- **寻址按指纹**：证据归属哪一棵代码树只由 `summary.json` 的 `code_fingerprint` 判定——合并门禁在**迭代内 `test-reports/latest/**`** 内逐「层 × 被测单位」定位指纹相等的证据（只扫 `latest/`，不扫 `runs/`；governance 档案袋证据是收口产物，不参与门禁寻址），[禁止] 以目录名与迭代名 / 分支名是否相符来判定证据有效性

- **每份证据双文件**（机器读面 + 人读面的实现形态，三面定义见 `./norms/core/AGENTS-writing.md` §11.1）：[必须] 同时产出 `summary.json`（机器读面，判定唯一输入）与由它渲染的 `report.md`（人读面）
- **`summary.json` 必含字段**：`layer` / `unit` / `status` / `code_fingerprint` / `counts`（`unit` = 被测单位；端到端记 `null`）；unit / systest 证据 [必须] 另含 `carrier`（执行载体，取声明面 `test_units` 的 `carrier`，见 `./norms/flow/AGENTS-deploy.md` §10.1；端到端 / 退化单位无声明则 [必须] **省略字段**，[禁止] 写 `null`——本字段口径以本条为唯一权威，实现面注释与模板措辞从属）；`status` 非 `pass` 时 [必须] 含 `reason`
- **`status` 三态**：`pass` / `fail` / `not_executed`；[必须] 由**收集方**判定，被执行的容器只报事实（容器崩溃时无法自证）
- **计数五桶**：通过 / 失败 / 错误 / 跳过 / 未执行；未采集的计数 [必须] 写 `null`，[禁止] 写 `0`
- **计数口径**：计数单元 = 被测框架的**原子用例**；无法产出原子计数的套件级执行（如 shell 套件整包执行）按套件计 1 例，且 [必须] 在 `report.md` 标注计数口径
- **跳过**：[必须] 写理由（真实外部依赖可跳过）；空理由记 `invalid_skips`，该证据判 `fail`
- **零用例或全部跳过** [必须] 判 `not_executed`（[禁止] 判 `pass`）
- **代码指纹**：`summary.json` [必须] 记被测代码的树指纹（排除面按**路径段**匹配——排除段作为任一路径段出现即排除——证据 / 收口报告自身入库不使证据失效，治理报告记录指纹本身、留在树内会使证据自指过期）。排除段闭集的**唯一权威** = `./norms/agents-defaults.yaml` 的 `fingerprint.excludes`（实现常量是它的投影，parity 由单测守卫；改排除面即换指纹口径，存量证据按口径三态如实报红、重取即愈）。语义判据：**记账面**（进度勾选 `tasks.md`、运行时清单 `lifecycle.json`、治理台账 `issues.md` / `backlog.md`——三者各有自己的守卫面：completeness 判定 / 生命周期清单 checker / 台账 checker，指纹只守被测面）与**交付内容**（`docs/` / `articles/`，F-27 先例）出树；被测与一致性对象（`skills/` / `norms/` / `scripts/` / `deploy/` 等）保持计入。迭代三件套（`requirements.md` / `design.md` / `test-plan.md`，判据见 `./norms/core/AGENTS-docs.md` §1.8）[必须] 保持计入：三件套是被验证对象的一部分，证据指纹必须覆盖含计划的树（faf43de 教训：被验证对象已变而证据照旧即诚实性损失）；被测代码改任一字即失效，证据须重跑。取证后至收口前材料冻结是**契约预期**：期间 [推荐] 冻结全树改动，任何改动（含三件套）都使已取证据指纹过期，[必须] 重跑取证后再收口
- **未执行** [禁止] 以「文件缺省」表达；[必须] 产出 `not_executed` 证据并写明原因
- **用例数变化** [推荐] 在 `report.md` 中列出（相对上一轮），供人判断覆盖是否被稀释
- **接口清单核对**（系统内测试）：项目 [推荐] 在声明面声明被测单位接口清单；已声明的，收集方 [必须] 核对「触达 ⊇ 全集」，缺口判 `fail`（fail-closed，与 `./norms/flow/AGENTS-deploy.md` §三镜像清单核对同构），[禁止] 记入 `invalid_skips`（该字段仅承载无理由跳过）；`report.md` [必须] 含核对段（清单数 / 触达数 / 缺口）；未声明的记不适用，不豁免其余义务
- `report.md` 体例见 `./skills/_shared/templates/test-report.md`
- 三层执行时机见 §2.3

## 二、测试过程

测试过程规则正文的唯一存放处（从 `./norms/core/AGENTS-project.md` §6.1/§6.2 迁移）。

### 2.1 tasks.md 组织规则（唯一权威指针）

tasks.md 的组织与 TDD 配对排列规则（功能点配对、三类任务归类、任务内容边界、收口指派禁令、闭环触发归上层）**唯一权威**为 `./norms/flow/AGENTS-workbench.md` §二；本规范不再承载该主题正文。测试过程本身（质量门禁、执行顺序）见 §2.2 / §2.3。

### 2.2 质量门禁（AI Quality Gate）

所有变更在 **openspec-apply-change** 阶段，AI 在输出代码前[必须]通过以下质量检查（替代 pre-commit 等本地检查工具；原 pre-commit 中的 ruff、mypy 等属**静态检查**，执行点见 §2.4，不在本节）：

#### 检查项

| 检查类别 | 检查内容 | 失败处理 |
|---------|---------|---------|
| 重复实现检查 | 新建文件 / 模块前是否已按 `./norms/team/AGENTS-code.md` §1.6 检查现有实现 | 按 §1.6 重叠分档处置 |
| 废弃清理 | 新增功能后旧模块应标记废弃或删除 | 补充清理任务 |
| 硬编码路径 | 代码中不包含 `"./data/"`、`"config/"` 等文件系统路径 | 改为从项目配置模块读取 |
| 魔法数字 | 魔法数字是否已按 `./norms/team/AGENTS-code.md` §1.2 处置 | 提取为模块级常量 |
| 提交信息 | 是否符合 `./norms/core/AGENTS-project.md` §5.1 | 按 §5.1 重写 |
| 归档一致性（归档前） | `openspec/config.yaml` 的 `context` 目录结构描述与当前代码一致 | 阻止归档，提示先更新 context |
| 归档一致性（归档前） | `openspec/config.yaml` 协议和技术栈描述与当前代码一致 | 阻止归档，提示先更新 config.yaml |
| 场景覆盖（归档前） | openspec 行为契约的场景与具名测试的映射完备（每个场景至少被一个具名测试锁定）且可机械核对；无行为契约的单位记不适用 | 补具名测试，或在测试计划声明豁免并写理由 |
| 测试运行（实现代码时） | 运行对应任务的测试文件，确认新增测试通过 | 排查并解决失败问题后重试 |
| 测试运行（归档前） | 运行项目全量测试命令，确认无新增失败 | 无新增失败即通过；既有失败记录不阻断 |

#### 提交粒度约束

单个任务的代码变更范围[必须]限制在一个关注域内。

### 2.3 执行顺序

[必须] 单元测试先于构建生产镜像；单元测试失败即停，[禁止] 继续构建任何生产镜像。

- 若以镜像承载测试，测试器镜像 [禁止] 与生产镜像混同（测试器与运行件分离）
- [必须] 系统内测试跑在**构建产物**上（如 `FROM <生产镜像>`）；[禁止] 另起一套源码镜像——否则退化为第二个单元测试
- 入口动词与退出码见 `./norms/flow/AGENTS-deploy.md` §三

具体步骤由执行方编排；本规范只固定跨项目的顺序不变量。

### 2.4 静态检查（独立于测试层）

**对象边界**：静态检查判定的是**不运行程序即可判定的源码属性**——语法、格式、类型、lint 规则、规范自洽。按 §一 的对象边界，这类属性[禁止]被裹成测试用例充当断言对象：把 lint 结果写进用例的 `counts`，会让「21 个用例通过」既无法区分行为回归与格式问题，也让「测试通过」这句话失去可判读性。

**与测试层的分工**：[必须]各自独立成证据、独立判定。测试回答「程序行为对不对」，静态检查回答「源码形态合不合规」；[禁止]互相顶替——静态检查全绿不构成测试通过，测试全绿也不构成静态检查通过。

**执行载体**：每条检查[必须]绑定一个 `test_units` 中**已声明**的被测单位（`unit` 字段），复用该单位的 `carrier` 与**同一份源码树**。检查[禁止]在门禁宿主机上直接执行：执行机是薄基线（`./norms/flow/AGENTS-deploy.md` §6.2），装语言工具链会破该边界。

**声明面**：项目在 `deploy/project.yaml` 的 `static_checks` 声明（schema 见 `./norms/flow/AGENTS-deploy.md` §10.1），每项 `name` + `cmd` + `unit`。`cmd` 由项目自选，本规范只给推荐工具与命令（见 `./norms/team/AGENTS-code.md` §三）；[禁止]在本规范固定具体工具。

**产物形态**：`dev-notes/feature/<YYYY.MM.DD>-<迭代>/test-reports/latest/checks/<name>.json`（迭代）、`dev-notes/governance/<YYYYmmdd-HHMMSS>/evidence/checks/<name>.json`（master 集成验证），字段 `{name, unit, cmd, rc, code_fingerprint, ts}`。判定：`rc = 0` → `pass`；`rc ≠ 0` → `fail`；声明的检查无证据 → `not_executed`；`code_fingerprint` 与当前代码树不符 → `stale`（视同未执行，重跑即愈）。[禁止]并入层证据 `summary.json` 的 `counts` 五桶——那五桶的语义是「测试用例五桶」，混入检查会让计数失真。

**未声明的语义**：`static_checks` 键**缺失** = 未表态，只记一条备注、**不阻断**（声明驱动而非缺失驱动，与 §1.1 的 `test_units` 退化同构）；`static_checks: []` = 显式声明「本项目无静态检查」，放行。一旦声明，证据缺失与 `rc ≠ 0` 均**阻断**合并。

### 2.5 环境现场恢复（测试副产物）

[必须] 测试用例在共享环境（目标机 / 集群）物化的派生对象（如测试自造的一次性假分支名经入口物化的命名空间）在用例退出前经入口回收，或在用例内声明该对象由既有机制收管（如测试 Job 的 `ttlSecondsAfterFinished`）并写明该机制覆盖的对象面。[禁止] 将此类对象的清理寄托于分支生命周期终点——假分支名物化的对象没有可到达的生命周期终点，生命周期回收事件（`./norms/flow/AGENTS-deploy.md` §八）对其永不触发。用例遗漏的残留由兜底归属回收（`./norms/flow/AGENTS-deploy.md` §八），不构成对用例义务的豁免。回收动词与判据的机制权威见 `./norms/flow/AGENTS-deploy.md` §三 与 §3.2（本条义务已本地完整表述，引用为机制导航，不随彼处加载与否改变）。

**最后更新**：2026-12-10
**版本**：1.3
**相关文件**：`./norms/core/AGENTS-test.md`（测试对象 / 分层 / 目录）、`./norms/agents-defaults.yaml`（`layout.test` 默认）
