# AINDops 产品章程

## 一、定位

**AINDops 把团队的研发规范和 AI 执行能力装进项目，让产品迭代从需求跑到交付。**

五环的主语是 **AINDops 自身的产品生命周期**：AINDops 自己就是被这套环开发和运营的产品（自举）；其他产品**借用环的能力**（流程 / 入口 / 引擎）跑自己的迭代——被借用的是能力，环始终属于 AINDops。运营环的对象因此恒为 AINDops 在所有安装处的使用行为，不是宿主产品自身的线上运营。

本文件是 **AINDops 产品章程**，回答四个问题：**为什么做、是什么、做到哪、还差什么**。规则正文在 `../norms/` 与 `../skills/`，系统结构见 [`architecture/system-model.md`](architecture/system-model.md)，扩展与兼容见 [`architecture/compatibility.md`](architecture/compatibility.md)。本文件不承载规则，只作参照系与现状。

- **读者**：决策者、维护者、项目接入者。
- **不覆盖**：规则正文见 `../norms/`；skill 行为见 `../skills/`；change 见 `../openspec/`；本文只作参照系与现状。

## 二、产品身份

- **双身份**：平台身份——为其他产品的迭代提供可借用的环与能力；产品身份——自举，AINDops 自己也被这套环开发、发布与运营。
- **产品不是“能力仓库”，是“活动组织”**：能力（规范 + skill + 工具）是定义环固化出来的耐用产物，同时又是运行其他环的生产规则。
- **AI 是环中的执行者，不是产品的组织原则**：环按工作目的切分，不按“AI 能做什么”切分。
- **命名口径**：`AINDops` 是专名，[禁止] 展开为 `AI native for DevOps`；对外只用 `AINDops` + 标语「研发流程，装进项目就能跑」。载体随 2026-12-01 `rename-aindops-surface` 迁移完成（`@aindops/cli` / `aind` / `aindops.yaml` / `~/.aindops` / `aind-*`），保留面见 [`user-guide/project-owner.md`](user-guide/project-owner.md)。
- **每个环必须可判定**：没有目的、触发、对象、负责、门、处置、证据、终态的“环”，不成立。
- **临时对象回收，成果对象固化**：迭代、分支、工作树、会话、命名空间、镜像 tag 等临时对象在环终态回收；需求、设计、规范、skill、发布版本等成果对象固化下来，进入下一轮。
- **自举**：规范与 skill 既是产品，也是生产这些产品的规则。自举不等于自证——规则变更要用旧基线 + 新规则双跑、独立审计、版本冻结，不能只用新规则验证新规则。

理念的版本线论证见 [`concepts/product-philosophy/README.md`](concepts/product-philosophy/README.md)；本节只给身份断言。

## 三、五个活动环

| 环 | 目的 | 触发 | 主要对象 | 负责 | 门 | 终态 | 现状 |
|---|---|---|---|---|---|---|---|
| **定义** | 把需求、问题、能力升级意图变成可执行的定义 | 需求提出、问题暴露、运营反馈、能力升级意图、技术债 | 需求 / 问题、方案、规范、skill、验收标准 | 人 + `aind-requirement-harvest` / `aind-workitem-register`；项目审计（`aind-project-audit`）为传感器；`aind-feature-qualify` / `admit` 在收口时回写需求 / 问题 | upstream / design / norm audit；人拍板 | 需求 / 方案被接受，或规范 / skill 固化 | 半建：结构与门已有，生产者 skill 缺 |
| **实现** | 把已接受的定义变成可合并、可验证、可归档的变更 | 定义被接受，进入迭代 | change / 迭代 / 分支 / 证据 / master | `aind-feature-qualify` / `aind-feature-assess` / `aind-feature-admit`；入口提供测试 | 入口 / 三件套 / 证据；merge gate | master 已集成，临时对象已回收 | 已建 |
| **环境** | 保持执行底座就绪，并回收残留 | 项目接入、机器变化、对象空闲、残留暴露 | 基础设施：机器 / runtime / registry / cluster / network / storage；项目环境：项目 / worktree / 分支 / 会话 / ns / 镜像 / Job / runtime | `aind-machine-provision`（基础设施，历史名“机器域”，仅 AINDops 自用）/ `aind-env-diagnose` / `aind-worktree-audit` / `aind-env-tidy` / `aind-feature-discard` / `aind-localenv-clean` | 就绪门；人工确认 / 授权 | 就绪，或已回收 | 已建（基础设施 skill 仅 AINDops） |
| **发布** | 把候选制品变成 AINDops 的已发布版本（发布能力未来可被其他产品借用发自己的版本） | 实现环产出候选制品，准备发版 | 制品 / 版本 / 发布审批 / 发布部署 / 回滚 | 发布能力（未实现）；`deploy/deploy.sh` 为参考 adapter | 发布审批；发布验证 | 已发布，或已回滚 | 未建 |
| **运营** | 观测 AINDops 在所有安装处的使用行为，处理使用事故，把使用反馈送回定义 | 安装 / 升级发生、使用事故、使用反馈、健康指标越线 | 安装实例（installs / manifest / drift）/ 使用行为 / 使用成本 / 使用事故 / 使用反馈 | 未建（碎片已在：分发对象、台账、审计、tidy、volume） | 事故决策；预算阈值；人拍板 | 反馈已记录并进入定义环；事故有结论 | 未建 |

环境环是**并行环**，不占价值链阶段；发布环消费环境证据，运营环把反馈送回定义环。

## 四、权限与门

| 动作 | 谁可发起 | 谁可放行 | 谁可销毁 / 回收 | 证据 |
|---|---|---|---|---|
| 定义环：需求 / 方案 / 能力升级 | 人 / AI | 人 | 人 | 需求、设计、审计 |
| 实现环：提交 / 合并 | AI | 人 / AI（按门） | — | 测试、评审、收口 |
| 环境环：供给 / 回收 | AI | 人（按档） | 人 | 就绪、治理、回收四态 |
| 发布环：上线 / 回滚 | AI | 人 | 人 | 审批、生产验证 |
| 运营环：事故处置 | AI | 人 | — | 使用运营报告、事故报告 |

权限档位沿用 6 档：observe / assess / prepare / execute / gate / destroy。**判定（assess）与放行（gate）分离**：能力只出结论，放行 / 阻断由流程或入口执行。

## 五、闭环判据

一个环成立，必须同时给出八项：

1. **目的**：这个环把什么变成什么。
2. **触发**：什么事件或时间点启动它。
3. **对象**：环里出现哪些对象，谁是临时、谁是成果。
4. **负责**：哪个 skill / 人 / 入口推进它。
5. **门**：谁在什么条件下放行或阻断。
6. **处置**：门通过或不通过时，对象去哪里。
7. **证据**：每个门的结论由什么可审产出支撑。
8. **终态**：环结束时，临时对象回收、成果对象固化到哪。

没有目的的“环”不成立；没有终态的“环”只是流程片段。

- 三部分载体（skill / 机制 / 判据）是「负责 / 门 / 证据」三行的展开；本节八项是唯一的闭环判据，[禁止] 另立「三部分缺一即闭环」的第二套判据。

## 六、语义边界

| 旧说法 | 1.3 位置 | 说明 |
|---|---|---|
| 产品（被做出来的对象） | 五环主语 | 五环的主语 = AINDops 自身；其他产品借用环能力跑自己的迭代；宿主产品的线上运营不在五环内 |
| 需求 / 方案 | 定义环 | 需求与问题先进入定义，方案是定义环的输出之一 |
| 实现 / 验证 / 收口 | 实现环 | 测试、评审、评估、合并、归档、临时对象回收都在实现环内；收口不是独立阶段 |
| 交付（制品） | 发布环 | 候选制品是发布环的输入；不再作为独立“交付阶段” |
| 部署（开发 / 测试） | 环境环 | 环境环负责开发 / 测试环境就绪与部署 |
| 发布 / 生产部署 | 发布环 | 发布审批、生产部署、回滚属发布环 |
| 运维 / 运营 | 运营环 | 监控、事故、运营反馈；反馈回定义环 |
| 治理（F / D / 优先级） | 跨环台账 | 台账记录问题与需求，是传感器与账本，不是环 |
| 分发（CLI / 规范 / skill） | 定义环产物 + 载体 | 规范 / skill 是定义环固化产物，CLI 是分发载体，不是环 |
| 审计 | 传感器 | 项目审计（`aind-project-audit`）只出结论，不构成环 |
| 测试 | 实现环证据 | 测试是实现环的门证据 |
| 评测 | 定义环传感器 | 能力是否值得继续投入，由定义环消费评测结论 |

## 七、按环现状

**定义环（半建）**

- 已建：需求 / 设计文档的结构与门禁；变更工作台；项目审计（`aind-project-audit`）；需求采集与台账；迭代三件套起草（`aind-iteration-draft`，D-01 / D-02 / D-13 已交付）。
- 缺：已派发需求的撤承接；能力升级意图的统一入口；评测闭环。
- 注：需求与问题可以在实现环的 worktree 里被发现，经 `aind-feature-qualify` / `aind-feature-admit` 收口时回写定义环；迭代层的需求 / 方案文档由 `aind-iteration-draft` 起草。

**实现环（已建）**

- 已建：`aind-feature-qualify` / `aind-feature-assess` / `aind-feature-admit`；入口测试；证据；merge gate；归档；临时对象回收。
- 缺：在途迭代主动放弃（abandon）无通道（D-22 在册待立项）；主干撤回（revert）无通道。
- 注：收口在实现环内，不是独立阶段。

**环境环（已建）**

- 已建：`aind-machine-provision`（基础设施，仅 AINDops 自用）/ `aind-env-diagnose` / `aind-worktree-audit` / `aind-env-tidy` / `aind-feature-discard` / `aind-localenv-clean`。
- 缺：独立部署编排 skill（不经收口链直接部署指定分支；未登记，占位见 `reference/skill-map.md` §4）；意图驱动的废弃入口（现仅报告候选驱动的受控废弃）。
- 注：基础设施与项目环境是两个子层；机器、runtime、registry、cluster、network、storage 属基础设施；项目、worktree、分支、会话、ns、镜像、Job、runtime 实例属项目环境。

**发布环（模板已定义；能力未建）**

- 发布能力未实现：AINDops 版本 / tag / 发布流水线（D-03 在册）；发布审批、发布部署、回滚属发布能力实现范围。发布能力未来可被其他产品借用发自己的版本。

**运营环（模板已定义；未建）**

- 使用运营未建：观测 AINDops 在所有安装处的使用行为（安装实例 / 使用行为 / 使用成本 / 使用事故 / 使用反馈）。碎片已存在：分发对象（installs / manifest / drift）、台账、项目审计（`aind-project-audit`）、tidy、体积预算；宿主产品自身的线上运营不在范围。

## 八、范围

- **属于**：五个活动环的流程、规范、对象生命周期、证据与门、自举规则（跨项目通用）。
- **不属于**：具体项目的功能设计、技术选型、产品路线图。

## 九、治理

- 本文件由 change 驱动修订并版本化，不随意改写。
- 单一模型：五环、对象登记、6 权限、环间接口、扩展缝只在 [`architecture/system-model.md`](architecture/system-model.md) 维护；本文件只做产品层陈述。
- 闭环红线：一个环以“八项判据 + 证据落点 + 终态处置”三件为准（唯一判据见 §五，三部分载体不另立判据）；只有规范 + skill + 证据、没有终态处置的，不算闭环。
- 自举纪律：规范 / skill 变更走“旧基线 + 新规则双跑 → 独立审计 → 版本冻结”，不以新规则自证。

**最后更新**：2026-12-10
**版本**：1.3.0
**相关文件**：[architecture/system-model.md](architecture/system-model.md)（系统模型）、[architecture/compatibility.md](architecture/compatibility.md)（扩展与兼容）、[reference/loops.md](reference/loops.md)（五环详情）、[reference/objects.md](reference/objects.md)（对象登记）
