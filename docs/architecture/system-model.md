# AINDops 1.3 系统模型

## 1. 定位与读者

- **本文**：AINDops 1.3 的**系统模型单一权威**——五个活动环、对象登记、6 档权限、环间接口、扩展缝。所有架构文档、skill 规划、mode 声明都指向本文，不另立分类。
- **读者**：AINDops 维护者、skill 作者、架构评审者。
- **不覆盖**：规则正文见 `../../norms/`；skill 行为见 `../../skills/`；具体 schema 见 `../../skills/_shared/references/`；本文只定义坐标系与边界。

## 2. 坐标系

```text
Z 层（抽象层级）                  权限（能做什么）
载体：skill / entry / CLI          G gate   放行 / 阻断
流程：环内跨格子的路径             X execute 执行 / 状态推进
能力：单元格子                     P prepare 受控准备
契约：声明 / 证据 / 缝             A assess  判定（只读出结论）
规范：不变量 / 规则                O observe 观测（只读取数）
                    +----------------------------> X 环（活动，第一轴）
                      定义 / 实现 / 环境 / 发布 / 运营
                              |
                              v Y 对象登记（第二轴）
                      知识 / 交付 / 环境 / 治理 / 分发
```

- **环** = 一组有目的、触发、对象、负责、门、处置、证据、终态的活动。
- **环的主语** = AINDops 自身：五环是 AINDops 自己的产品生命周期（自举）；其他产品借用环的能力（流程 / 入口 / 引擎）跑自己的迭代——被借用的是能力，环始终属于 AINDops。运营环的对象恒为 AINDops 在所有安装处的使用行为，不是宿主产品自身的线上运营。
- **对象登记** = 环里出现的对象类型、寿命、owner、门、证据；它不是第一轴，不按“一线一文件”展开。
- **权限** = 一个单元对对象能做的事，6 档：observe / assess / prepare / execute / gate / destroy。
- **层** = 规范 / 契约 / 能力 / 流程 / 载体；环是活动层，对象登记是对象层。**归属层**（核心层 `core` / 流程层 `flow` / 团队层 `team` / 项目层 `project`）与偏离权见 `../../AGENTS.md` §二，本节不复述。
- **环的三个部分** = skill 部分（调用面）+ 机制部分（执行面）+ 判据部分（判据面）；定义见 §3「环的三个部分」。三部分是**每个活动环的内部结构**，不外推到对象登记、权限、环间接口、扩展缝与分发；核心层规范与契约是判据部分的权威来源（归属见 `../../AGENTS.md` §二），环内只放指针。

## 3. 五个活动环

| 环 | 目的 | 触发 | 主要对象 | 负责 | 门 | 终态 | 现状 |
|---|---|---|---|---|---|---|---|
| **定义** | 把需求、问题、能力升级意图变成可执行的定义 | 需求提出、问题暴露、运营反馈、能力升级意图、技术债 | 需求 / 问题、方案、规范、skill、验收标准 | 人；`aind-requirement-harvest` / `aind-workitem-register`；项目审计（`aind-project-audit`）为传感器；`qualify` / `admit` 收口时回写 | upstream / design / norm audit；人拍板 | 需求 / 方案被接受，或规范 / skill 固化 | 半建 |
| **实现** | 把已接受的定义变成可合并、可验证、可归档的变更 | 定义被接受，进入迭代 | change / 迭代 / 分支 / 证据 / master | `aind-feature-qualify` / `aind-feature-assess` / `aind-feature-admit`；入口提供测试 | 入口 / 三件套 / 证据；merge gate | master 已集成，临时对象已回收 | 已建 |
| **环境** | 保持执行底座就绪，并回收残留 | 项目接入、机器变化、对象空闲、残留暴露 | 基础设施对象 + 项目环境对象 | `aind-machine-provision`（基础设施）/ `aind-env-diagnose` / `aind-worktree-audit` / `aind-env-tidy` / `aind-feature-discard` / `aind-localenv-clean` | 就绪门；人工确认 / 授权 | 就绪，或已回收 | 已建 |
| **发布** | 把候选制品变成 AINDops 的已发布版本（发布能力未来可被其他产品借用发自己的版本） | 实现环产出候选制品，准备发版 | 制品 / 版本 / 发布审批 / 发布部署 / 回滚 | 发布能力（未实现，见 `docs/reference/skill-map.md` 占位）；`deploy/deploy.sh` 为参考 adapter | 发布审批；发布验证 | 已发布，或已回滚 | 未建 |
| **运营** | 观测 AINDops 在所有安装处的使用行为，处理使用事故，把使用反馈送回定义 | 安装 / 升级发生、使用事故、使用反馈、健康指标越线 | 安装实例（installs / manifest / drift）/ 使用行为 / 使用成本 / 使用事故 / 使用反馈 | 未建（碎片已在：分发对象、台账、审计、tidy） | 事故决策；预算阈值；人拍板 | 反馈已记录并进入定义环；事故有结论 | 未建 |

环境环是并行环；发布环消费环境证据；运营环把反馈送回定义环。详细契约见 [`../reference/loops.md`](../reference/loops.md)。

### 环的三个部分

每个活动环由**三部分**构成，共用同一环的目的、触发、门与终态。三部分是八项判据中「负责 / 门 / 证据」三行的载体展开；环是否闭环仍按 [`../charter.md`](../charter.md) §五「八项判据 + 证据落点 + 终态处置」判定，[禁止] 另立「三部分缺一即不闭环」的第二套判据：

| 部分 | 含义 | 落点 | 权威 |
|---|---|---|---|
| **skill 部分** | 调用面——agent 执行者可调用的编排与判定 | `aind-*` skill（`SKILL.md` + mode + `references/`） | `skills/` |
| **机制部分** | 执行面——功能实现 | 入口动词 / 引擎脚本 / 声明面 | `deploy/`、`skills/_shared/`、声明面 |
| **判据部分** | 判据面——规则与证据形状 | 规范指针 + 契约指针（不复述正文） | `norms/`、`skills/_shared/references/` |

- **三部分只描述环的内部结构**，不构成 AINDops 的整体结构：对象登记（§5）、6 档权限（§6）、环间接口（§4）、扩展缝（§8）、规范体系、分发载体与台账各自独立；[禁止] 把「三维一体」写成产品组织原则。
- **判据部分只放指针**：规范与契约的权威在环外，由定义环产出（[`../../skills/_shared/references/norm-ownership-contract.md`](../../skills/_shared/references/norm-ownership-contract.md) §5）；每个环只列「本环消费哪些节 / 哪些契约」。
- **「载体」是 §2 的正式术语**（skill / entry / CLI）；本表用「落点」描述三部分位置；「承载形态」专指 §7 的 skill / entry / CLI，[禁止] 把引擎脚本 / 声明面 / 规范 / 契约称作载体。
- 三部分的衔接由流程承载：流程（skill）以动词调用入口，[禁止] 绕过直连（见 §7「流程 vs 能力」）。机制部分不建 skill 目录、不写 mode 表（mode-schema 边界）；其「有 / 缺」由 [`../reference/skill-map.md`](../reference/skill-map.md) §6 记载，判据部分由同文件 §7 记载。
- 机制层清单、判据层清单与 skill 层目标态**分立计数**：机制行与判据行不并入 28。

## 4. 环间接口

| 接口 | 交换物 | 门 / 证据 | 失败态 |
|---|---|---|---|
| 定义 → 实现 | 被接受的需求 / 方案 / change | upstream / design 审计；人拍板 | 定义不完整 → 实现退回定义 |
| 实现 → 发布 | 已合并 master + 证据 + 候选制品 | merge gate；构建 / 测试证据 | 制品不可构建 → 发布阻断 |
| 环境 ↔ 实现 / 发布 | 就绪状态、部署实例、证据 | readiness；人工确认 | 未就绪 → 实现 / 发布记 `blocked`，不自愈 |
| 发布 → 运营 | 已发布版本 + 生产验证 | 发布审批；生产验证 | 上线失败 → 回滚，运营记事故 |
| 运营 → 定义 | 事故、反馈、使用证据 | 事故决策；人拍板 | 反馈未记录 → 定义环缺输入 |

## 5. 对象登记

| 对象类 | 对象 | 状态链 | 主 owner | 门 | 证据 |
|---|---|---|---|---|---|
| **知识** | 章程 / 架构 / 设计 / change / 迭代文档 / 文章 | 愿景 → 立项 → 变更 → 设计 → 归档 | 项目审计（`aind-project-audit`） + openspec | upstream / design / norm | change 工件、审计报告 |
| **交付** | change / 迭代 / 分支 / 证据 / master / release | 开发 → 提交 → 验证 → 推送 → 门禁 → 合并 → 归档 → 集成 | `aind-feature-qualify` / `aind-feature-admit` | merge gate | `summary.json`、集成报告、指纹 |
| **环境** | 基础设施对象 + 项目环境对象 | 裸机 → 就绪 → 装配 → 部署 → 运行 → 空闲 → 残留 → 回收 | `aind-machine-provision` / `aind-env-diagnose` / `aind-worktree-audit` / `aind-env-tidy` / `aind-feature-discard` / `aind-localenv-clean` | readiness / 授权 | 机器结果、就绪报告、治理报告、回收四态 |
| **治理** | 问题 F / 需求 D / 优先级 | 发现 / 提出 → 查重 → 定级 → 派发 / 暂缓 → 关闭 | `aind-workitem-register` | 无（不是门禁） | `issues.md` / `backlog.md` / 报告 |
| **分发** | 源仓 / CLI / 装配面 / manifest / command / installs | 未装 → 安装 → 更新 → 漂移 / 退役 | `aind` CLI | dirty source / `--force-agents` | manifest / installs.json / sync check |

对象登记是第二轴；详细生命周期见 [`../reference/objects.md`](../reference/objects.md) 与 [`../reference/contracts/lifecycle-object.md`](../reference/contracts/lifecycle-object.md)。

### 环境环的两个子层

| 子层 | 对象 | owner | 边界 |
|---|---|---|---|
| **基础设施（infra）** | 机器 / runtime 组件 / registry / cluster / network / storage / monitor | `aind-machine-provision`（仅 aindops） | 主机层 + 平台服务层；可替换为裸机 / VM / 云 adapter |
| **项目环境** | 项目 / worktree / 分支 / 会话 / ns / 镜像 / Job / runtime 实例 | `aind-env-diagnose` / `aind-worktree-audit` / `aind-env-tidy` / `aind-feature-discard` / `aind-localenv-clean` | 项目接入、开发 / 测试部署、残留回收 |

“机器”仍是基础设施下的一个对象；“基础设施”是域 / 端口名，不是新增层级。

## 6. 6 档权限

| 权限 | 含义 | 典型 | 是否可 gate |
|---|---|---|---|
| **O observe** | 只读取数，不改状态 | inventory / audit 读取 / readiness read | 否 |
| **A assess** | 只读出结论（findings / verdict） | 项目审计（`aind-project-audit`） / `aind-feature-assess` / 台账定级 | 否（可出建议） |
| **P prepare** | 受控写自身产物，幂等 | env-ready 配置修复 / ledger 登记 / report render | 否 |
| **X execute** | 在自身 scope 内推进状态 | qualify 提交推送 / tidy 固化 / machine provision | 否 |
| **G gate** | 对另一对象的迁移放行 / 阻断 | merge gate / readiness gate / human selection | 是（流程专属） |
| **D destroy** | 不可逆删除 / 回收 | discard 删除 / admit 回收 / retire | 是（需授权） |

**关键区分**：判定（A）与放行（G）是两件事。能力可以出 `findings + 建议处置`；放行 / 阻断动作只能由流程或入口执行。

## 7. mode / contract / 承载形态

```text
环（跨线活动组合）
  |
  +-- 流程（环内跨格子路径：权限 / 终态 / 门 / 契约）
  |     |
  |     +-- 能力（单格：只读或受控写自身产物）
  |
  +-- Skill（一组 mode 的包）
        |
        +-- 承载形态（SKILL.md / entry / CLI）
```

- **mode**：一个格子（能力）或一条路径（流程）。`profile` / `action` 是 mode 选择器。
- **skill**：mode 的包；一个 skill 可有多个 mode。
- **环**：跨线活动组合，不是 mode 类型；由流程编排 skill 串联。一个 mode 声明自己服务哪个环。
- **contract**：声明 / 证据 / 缝的规则正文；报告、证据、声明、台账、回收、规范归属、环、对象生命周期都是契约族。
- **承载形态**：skill（AI 编排）、entry（`deploy/deploy.sh` 动词）、CLI（分发）；承载形态只承载，不定义判定。

**流程 vs 能力**：

- 流程 = 环内跨格子的路径，至少一个 gate 与终态；有停止纪律；可编排能力与入口。
- 能力 = 单格，无 gate 动作；可被任意流程调用；只读或受控写自身产物；可带内部方法（步骤 / 检查表），方法不是流程状态机。
- 入口 = 能力的另一种载体；流程以动词调用，skill [禁止] 绕过直连。

## 8. 扩展缝

| Port | 当前 adapter | 归属环 | 稳定契约 | 下一候选 |
|---|---|---|---|---|
| **deploy** | `deploy/deploy.sh` | 环境 / 发布 | 动词面以 `./norms/flow/AGENTS-deploy.md` §三 为唯一权威（必备 7 / 可选 2）；本 adapter 暴露 8 个分发动词，例外 = `prune`（已暴露 · 判据待补）/ `warm`（未暴露）＋ 就绪状态 + 证据 | Compose / Helm / Terraform / 云 CI |
| **host** | `.opencode` / `.dsh` | 定义 + 全环 | skill / command manifest + 安装 / 更新 / 调用 | Claude Code / Codex / 其他宿主 |
| **infra** | `aind-machine-provision` | 环境 | 能力单元 + 前置条件 + 证据 | 裸机 / VM / k8s / 云 |

观察项：`scm` / `test` / `artifact` / `os` / `project-type`；`model/tool` 归宿主所有。端口契约、兼容矩阵、能力协商、一致性测试与版本策略见 [`compatibility.md`](compatibility.md)。

## 9. 当前 skill 投影

| 环 | skill | 角色 |
|---|---|---|
| 定义 | `aind-requirement-harvest` / `aind-workitem-register` / 项目审计（`aind-project-audit`） | 采集 / 台账 / 审计传感器 |
| 实现 | `aind-feature-qualify` / `aind-feature-assess` / `aind-feature-admit` | 准出 / 判定 / 准入 |
| 环境 | `aind-machine-provision` / `aind-env-diagnose` / `aind-worktree-audit` / `aind-env-tidy` / `aind-feature-discard` / `aind-localenv-clean` | 基础设施 / 项目环境 / 回收 |
| 发布 | 发布能力（未实现，见 `docs/reference/skill-map.md` 占位）/ `deploy/deploy.sh`（参考 adapter） | 发布 / 部署载体 |
| 运营 | — | 未建（使用运营：观测 AINDops 在所有安装处的使用行为） |

发布与运营为模板占位，不计入 28 skill 计数。

mode 的逐条声明见各 `SKILL.md` 的 `**模式**` 表；本表只给环归属。

## 10. 与上一代（1.2）的关系

1.2 以对象线为第一轴；1.3 以活动环为第一轴，对象登记降为第二轴。1.2 的五条对象线内容保留在对象登记与 [`../reference/objects.md`](../reference/objects.md) 中；不并存两套活文档，1.2 由 tag `1.2.0` 保留。

版本线如何形成产品理念，见 [`../concepts/product-philosophy/README.md`](../concepts/product-philosophy/README.md)。

**最后更新**：2026-12-10
**版本**：1.3.0
**相关文件**：[README.md](README.md)（架构导航）、[compatibility.md](compatibility.md)（扩展与兼容）、[../reference/loops.md](../reference/loops.md)（五环详情）、[../reference/objects.md](../reference/objects.md)（对象登记）
