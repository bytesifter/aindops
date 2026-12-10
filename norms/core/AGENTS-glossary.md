# AGENTS-glossary.md 体系名词索引

> 本文件是**体系名词的唯一索引**（**指针式**）：每条只写「术语 + 概念类型 + 一句话辨识 + 权威指针（文件 + §锚）」，**不复述定义正文**（§六.7 主题单一权威）。定义正文一律在各自权威文件内维护。
> 归属：**核心层**；加载条件：无条件（横切，见 `../AGENTS.md` §二）。
> 类型：**规范正文**

## 一、概念类型

- **轴**：可切分流程 / 结构的维度（阶段 / 环节 / 分层 / 回边 / 细化链）。
- **实体**：有生命周期与状态的对象（change / worktree / 会话 / 分支）。
- **状态**：实体的取值（in-progress / complete / archived）。
- **角色**：环路参与者（需求方 / 交付方 / AI / 系统）。
- **概念**：其余专有名词（技能 / 承载者 / 深度 / 运行域 / 后备 / 交接 / 证据 / 门禁 / 人工测试）。

## 二、名词索引

| 术语 | 类型 | 一句话辨识 | 权威指针 |
|------|------|-----------|---------|
| 阶段 | 轴（流程·粗） | 全流程的 4 个大段 | `./docs/charter.md` §三 |
| 环节 | 轴（流程·细） | 阶段内的 7 个执行步骤 | `./docs/charter.md` §三 |
| 回边 | 轴（流程·机制） | 反馈 / 演进，闭合环路 | `./docs/charter.md` §三 |
| 分层 | 轴（结构·放置） | 东西放在哪一类（加载 / 文档 / 测试 / 文章） | `./norms/core/AGENTS-docs.md` §1.8、`../AGENTS.md` §二、`./norms/core/AGENTS-test.md` §一 |
| 细化链 | 轴（产物·顺序） | 愿景→架构→技术方案→change→代码 | `./norms/core/AGENTS-project.md` §6.3 |
| 人工测试 | 概念 | 验证环节的非自动子层 | `./docs/charter.md` §三 |
| 技能 | 概念 | 可承载的工程能力颗粒 | `./docs/charter.md` §四 |
| 承载者 | 概念 | 承载技能者（人 / AI） | `./docs/charter.md` §四 |
| 深度 | 概念 | 同一技能的深浅 | `./docs/charter.md` §四 |
| 运行域 | 概念 | AI 可靠承载技能的范围 | `./docs/charter.md` §四 |
| 后备 / 交接 | 概念 | 可接管状态 / 带证据换手 | `./docs/charter.md` §四 |
| 证据 | 概念 | 每个环节的可审产出 | `./docs/charter.md` §三 |
| 门禁 | 概念 | 合并 / 归档前的检查关卡 | `./norms/flow/AGENTS-workbench.md` §三、`./skills/aind-feature-admit/references/integration-standards.md` §三 |
| change | 实体 | openspec 变更单元（**feature 之内的单元**） | `./norms/flow/AGENTS-workbench.md` §一 |
| feature | 实体 | 一轮迭代的**交付单元**（一分支 = 一 feature）；**feature ⊃ change**（一个 feature 分支可携带多个 change）；技能命名的"作用对象"词 | `./norms/core/AGENTS-skill.md` §二 |
| 迭代 | 实体 | 一次开发到准出的交付周期；**迭代 ⊃ change**（一轮迭代可承载多个 change）；与 worktree / 分支**无绑定**（多对多）；落点 `dev-notes/feature/<YYYY.MM.DD>-<feat_dir>/`，身份权威是迭代 `README.md` 页脚（声明制） | `./norms/core/AGENTS-docs.md` §1.8 |
| 文档版本 / 发布版本 | 概念 | **文档版本** = `docs/` 文档页脚 `**版本**`，即该文档生效的产品版本（最后一次内容变更所属的发布）；规范 / 标准 / skill 文件的页脚版本是该文件自身的修订号，与产品版本无关；**发布版本** = 产品 tag 声明的版本；两者同源于产品版本，承载对象不同 | `./norms/core/AGENTS-docs.md` §1.4、`./norms/core/AGENTS-project.md` §5.3 |
| worktree / 分支 / 会话 | 实体 | 开发机本地对象 | `./norms/flow/governance-standards.md` §八、§三、`./skills/aind-feature-qualify/SKILL.md` 的「安全红线」段 |
| 部署域规范 | 概念 | 开发/测试机部署域的规则正文（对象模型 / 写权 / 接口 / 边界） | `./norms/flow/AGENTS-deploy.md` §一、§二、§三 |
| 实体层级（D1） | 轴（结构） | 部署域的五层实体：主机 / 平台服务 / 项目 / 环境 / 应用 | `./norms/flow/AGENTS-deploy.md` §2.1 |
| 写权域（D2） | 概念 | 跨层的写所有权：机器域 / 项目 git 域 / 应用 runtime 域 | `./norms/flow/AGENTS-deploy.md` §2.2 |
| 观测面（D3） | 轴（观测） | 诊断入口的五个面；面 ≠ 层 | `./skills/aind-env-diagnose/references/readiness-standards.md` §二 |
| 参数来源（D4） | 轴（输入） | 键类 → 声明面 → 消费者 | `./norms/flow/AGENTS-deploy.md` §九 |
| 保障边界（D5） | 概念 | 界内实现交付物 / 界外基础设施结果 | `./norms/flow/AGENTS-deploy.md` §1.1 |
| 目标机工作树 | 实体 | 目标机上按分支检出的 git worktree（由 skill 检出；≠ 本地 worktree） | `./norms/flow/AGENTS-deploy.md` §四、§五 |
| 分支派生三对象 | 概念 | 目标机工作树（skill）/ 命名空间 / 镜像 tag（入口） | `./norms/flow/AGENTS-deploy.md` §四、§八 |
| 执行读面 | 概念 | 长动作（`build` / `up` / `warm`）执行期的存活与进度输出面（stderr 流 + 消费方采样转述）；≠ 观测面（D3，诊断入口的五个面） | `./norms/flow/AGENTS-deploy.md` §3.1 |
| 等待类动作 | 概念 | 入口内以「等待某对象到达终态」为语义的执行段（部署就绪 / 测试执行载体 / 镜像校验后等待；机制与清单不约束） | `./norms/flow/AGENTS-deploy.md` §3.3 |
| 早失败义务 | 概念 | 等待类动作遇可判定失败必须提前非零退出、禁止以超时作唯一失败出口 | `./norms/flow/AGENTS-deploy.md` §3.3 |
| 部署周期 | 概念 | 同一环境两次 `up` 之间的生命周期段（自一次 `up` 起，至下一次 `up` 或 `recycle` 止）；数据寿命的计量单位 | `./norms/flow/AGENTS-deploy.md` §3.4 |
| 数据态 | 概念 | 环境中由应用运行期产生的数据内容（会话 / 业务数据 / 运行期凭据）；≠ 声明物（声明面每次 `up` 重新物化的配置与凭据） | `./norms/flow/AGENTS-deploy.md` §3.4 |
| 机器域 | 概念 | 目标机的机器供给与回收（runtime/registry/k8s/监控/buildkit），归 aindops `aind-machine-provision`（仅本仓） | `./norms/flow/AGENTS-deploy.md` §二 |
| 孤儿回收 | 概念 | 回收「无主」残留（无主 ns / PVC 宿主目录 / 孤儿镜像 / 孤儿工作树）；有主对象归分支生命周期 | `./skills/aind-machine-provision/references/machine-standards.md` |
| 仅本仓 skill | 概念 | 不随 CLI 分发、仅 aindops 安装 / 使用的 skill | `./norms/core/AGENTS-skill.md` §二 |
| 被测单位 | 概念 | 测试义务的计量单位，由项目声明面 `test_units` 声明（每单位带层标志 unit / systest） | `./norms/core/AGENTS-test.md` §1.1、`./norms/flow/AGENTS-deploy.md` §10.1 |
| in-progress / complete / archived | 状态 | change 的生命周期取值 | `./norms/flow/AGENTS-workbench.md` §三、`./skills/aind-feature-admit/references/integration-standards.md` §五 |
| 需求方 / 交付方 / AI / 系统 | 角色 | 环路参与者 | `./docs/charter.md` §八 |
| 平台件 | 概念 | 平台服务层中**非服务类**的资产（如测试执行载体镜像）；随机器生命周期存续、不进任何项目镜像清单 | `./norms/flow/AGENTS-deploy.md` §十、`./skills/aind-machine-provision/references/machine-standards.md` §4.14 |
| 应用基础镜像 | 概念 | **应用半**的构建基座（应用 Dockerfile 的 `FROM`）；由入口预热、随分支 / 环境回收、进镜像清单，与「平台件」相对 | `./norms/flow/AGENTS-deploy.md` §十 |
| 测试执行载体（runner） | 概念 | 测试 Job 的执行环境原型所对应的镜像（`carrier` 取 `shared-runner` 时的执行载体）；归属与规则同「平台件」；**本体系 `carrier` 只指此义** | `./norms/flow/AGENTS-deploy.md` §10.1、§十 |
| 机器读面 | 概念 | 产物受众三面之一：供程序解析的面（json 文件 / 文档内嵌 fence 块 / jsonl 账本 / `--json` 出口） | `./norms/core/AGENTS-writing.md` §11.1 |
| 交接面 | 概念 | 产物受众三面之一：供下游 AI 交接复判的面（契约小节或固定列 + 取值词表） | `./norms/core/AGENTS-writing.md` §11.1 |
| 人读面 | 概念 | 产物受众三面之一：供人扫读的面（要点 / 结论区），密度由示范句驱动 | `./norms/core/AGENTS-writing.md` §11.1 |
| 需求台账 | 实体 | 单文件常驻需求池 + 履历（`D-xx` 编号；与 `F-xx` / `R-x` 三套编号分域） | `./dev-notes/backlog.md`、`./norms/core/AGENTS-docs.md` §1.8 |
| 里程碑台账 | 实体 | 路线图层级台账（`M-xx` 编号，行对象 = 里程碑项，按「阶段」派发，判型本质 = 建新换形）；历史词「里程表」已退役（英文旧名记入 `./norms/core/retired-names.yaml`；add-workitem-roadmap-model 因退役名约束改名），勿混用 | `./dev-notes/milestones.md`、`./skills/aind-workitem-register/references/ledger-standards.md` §二 |
| 立项材料 | 概念 | 项目章程（项目要变成什么、承诺走到哪）；运营期条目不入 | `./docs/charter.md` §一 |

## 三、分层 ≠ 链（关键区分）

**分层**回答"放在哪一类"（结构 / 放置），**细化链**回答"从抽象到具体的顺序"（产物 · 顺序）——两者是**不同坐标**，不可互称：

- **分层权威**：`./norms/core/AGENTS-docs.md` §1.8（文档分层）、`../AGENTS.md` §二（加载分层）。
- **细化链权威**：`./norms/core/AGENTS-project.md` §6.3（愿景→架构→技术方案→change→代码）。

例：技术方案的**分层**是"顶层规划层"，**细化链位置**是"第 3 级"——同一产物、两个坐标。

## 四、同名词消歧纪律

**[必须] 一术语一概念。** 同一词不得在同一体系内指两个概念——本仓已实证：`carrier` 曾同时指五义（承载形态 / 测试执行载体 / 承接态 / 行为面 / 迭代载体）。

- **同词多义**：承载对象不同的同族概念 [必须] 以**承载对象限定**区分（如「执行载体」「承载形态」「承接态」「行为面」「迭代载体」），[禁止] 裸用同词。
- **新词准入**：新增同义自造词 [禁止]；确需新术语时 [必须] 先在本表登记（术语 + 类型 + 一句话辨识 + 权威指针），再在权威文件定义正文。
- **落点**：术语索引权威 = 本表；定义正文归各权威文件（主题单一权威，见根 `AGENTS.md` §六.7）。
- **不设检查器**：散文限定无法可靠机械判定，硬上 checker 只会产生假红与逐轮人工豁免；本纪律靠评审与本表复核兜住。

**限定词表**（五义登记面；**纯导航引用，不承载义务**——术语辨识已在本表本地完整给出，定义正文归权威文件）：

| 术语 | 类型 | 一句话辨识 | 权威 |
|---|---|---|---|
| 执行载体 | 限定词 | 测试 Job 执行环境原型所对应的镜像（`carrier` 取 `shared-runner`）；[禁止] 指 skill / entry / CLI | 见 `./norms/flow/AGENTS-deploy.md` §10.1、§十（术语辨识句已本地完整表述） |
| 承载形态 | 限定词 | skill / entry / CLI 三类落点；只承载、不定义判定 | `./docs/architecture/system-model.md` §7 |
| 承接态 | 限定词 | 台账 `承接:` 指向载体的四态（live / dangling / stale / legacy） | `./skills/aind-workitem-register/references/ledger-standards.md` §八 |
| 行为面 | 限定词 | 程序面目录内的 `.md` 改动面；只作 gate 的 `ambiguous` 输入，不指产品本体 | `./norms/core/gate-rubric.md`（`ambiguous` 判定） |
| 迭代载体 | 限定词 | 迭代的分支 / 工作树 / git 对象；回收对象，[禁止] 指 skill / entry / CLI | 见 `./norms/flow/AGENTS-deploy.md` §五、§八（术语辨识句已本地完整表述） |

**最后更新**：2026-12-10
**版本**：1.10
**相关文件**：../AGENTS.md（路由表）、./docs/charter.md（立项材料 / 环路模型）、./dev-notes/backlog.md（需求台账）、./norms/core/AGENTS-docs.md、./norms/core/AGENTS-project.md
