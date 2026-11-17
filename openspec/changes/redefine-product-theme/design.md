# Design

## Context

2.x docs 以对象线为第一轴，并把模型投影成多篇 architecture 页；顶层读者要穿过 `lines/` 与 `contracts/` 才能理解产品。产品本身改为活动环第一性后，这种“分类先行”的文档结构会把读者带向旧模型。

本 change 只改 `docs/**` 与根 `README.md`。2.x 未发布，docs 原地换代为 3.x；不并存两套活文档。

约束：

- `docs/README.md` 的 6 类文档模型不变；新增内容归入 architecture / reference，不新增文档类型。
- `check_docs.py` 仍要求 6 类文档行、元数据、可达链接；新页必须满足。
- `openspec/` 不设 specs（`AGENTS.md` §六.9），本 change 已声明 `skip_specs: true`。
- 契约权威正文在 `skills/_shared/references/`；本 change 只改 docs 投影，不动权威。

## Goals / Non-Goals

**Goals:**

- 顶层只留三篇：`charter.md`、`system-model.md`、`compatibility.md`。
- 把五环与对象生命周期的细节下沉到 `reference/loops.md`、`reference/objects.md`。
- 给出扩展与兼容性规划：Port / Adapter / 兼容矩阵 / 版本与一致性测试。
- 去掉 2.x 的“AI 原生 / L2-L4 / 全链路”叙事，换成可指认的机制。
- 更新 `docs/README.md` 与根 `README.md`，修正旧链接与过期状态。

**Non-Goals:**

- 不改 `skills/`、`norms/`、`cli/`、`deploy/`、`openspec/config.yaml`、`articles/`、`dev-notes/`。
- 不改 skill id、命令面、检查器实现。
- 不在本 change 打 2.x 基线 tag。
- 不把 `norms/AGENTS-glossary.md` 的术语同步并入本 change。

## Decisions

### D1 顶层三篇，参考层合并

- 顶层：`charter.md`（为什么 / 是什么 / 范围 / 现状）、`system-model.md`（模型）、`compatibility.md`（扩展与兼容）。
- 参考层：`reference/loops.md`（五环，一文件五节）、`reference/objects.md`（对象登记 + 生命周期，一文件五节）。
- 不再创建 `architecture/loops/`、`architecture/lines/` 目录；`lines/` 五篇内容迁入 `reference/objects.md` 后删除。
- 理由：顶层回答决策问题，不承载逐对象清单；一文件一环 / 一线会让读者把“目录完整”误当“产品清楚”。
- 备选：保留五环五篇、五线五篇。否决：重复 2.x 的过度分类，且顶层阅读成本高。

### D2 system-model 双轴

- X 轴：5 个活动环——定义 / 实现 / 环境 / 发布 / 运营。
- Y 轴：对象登记——知识 / 交付 / 环境 / 治理 / 分发；只保留一张登记表，不一线一文件。
- 6 权限不变：observe / assess / prepare / execute / gate / destroy。
- 新增“环间接口”：定义→实现、实现→发布、环境↔实现/发布、发布→运营、运营→定义。
- 扩展缝：`deploy`、`host`、`infra` 三个 Port 写在 system-model 的“扩展缝”节，细节放 `compatibility.md`。
- 理由：活动环回答“工作怎么闭环”，对象登记回答“环里出现什么”，两者不再争第一性。

### D3 五环的语义边界

- 定义环：需求 / 问题 / 方案 / 能力升级意图；产出需求、设计、规范、skill 等耐用对象。
- 实现环：change / 迭代 / 分支 / 证据；含测试、评审、评估、收口；到合并为止。
- 环境环：基础设施 + 项目环境；并行环，不占价值链阶段。
- 发布环：候选制品 / 发布审批 / 生产部署 / 回滚；消费环境证据。
- 运营环：监控 / 事故 / 运营反馈；反馈回定义环。
- 收口放在实现环内部，不单列；审计是传感器，不是环；测试是实现环证据，能力评测是定义环传感器。

### D4 扩展层：Port / Adapter，先做三个端口

- `deploy`：入口动词 `build / up / check / smoke / recycle` + 就绪状态 + 证据；`deploy.sh` 是参考 adapter。
- `host`：skill / command manifest + 安装 / 更新 / 调用；`.opencode` / `.dsh` 是当前 adapter。
- `infra`：主机 + 平台服务 + runtime + registry + cluster + network + storage；`and-machine-manage` 是当前 adapter，skill id 不改。
- 观察不抽象：`scm`、`test`、`artifact`、`os`、`project-type`；`model/tool` 归宿主，不拥有。
- 每个 Port 契约含：动词 / 输入 / 输出 / 证据 / 能力声明 / 失败态。Adapter 先声明能力，skill 不支持就记 `not_applicable` / `blocked`，不静默降级。
- 一致性测试与版本：Port v1、adapter manifest、破坏性变更走 major、弃用窗。
- 理由：现在只有一个实现，但未来明确会出现第二实现；先定端口，不建通用插件框架。

### D5 machine → 基础设施（infra）

- 概念层改名：`machine` → `基础设施（infra）`；对象“机器”仍是基础设施下的一个对象，不把所有“机器”字样机械替换。
- 层级不变：不新增第六层 / 第六环；环境环内部拆两个子层——基础设施、项目环境。
- 实现层不动：`and-machine-manage` 保留 id，文档描述为“基础设施域（历史名：机器域）”；改名另开机械 change。
- 理由：现名覆盖主机 + 平台服务 + runtime + cluster，已超出“一台机器”；但改命令面不属于本 change。

### D6 去 AI 味的写作纪律

- 身份句只写“是什么 / 做什么”，不写“AI 原生 / AI 驱动 / 全链路”。
- 用权限表替代 L2-L4 / 自动驾驶叙事：谁可发起、谁可放行、谁可销毁、要什么证据。
- 闭环必须可判定：目的、触发、对象、负责、门、处置、证据、终态；不用“闭环”作形容词。
- 事实与判断分离：已建 / 半建 / 未建是事实；未验证判断标“假设”，不写成熟度档位。
- 一页一主张：顶层五分钟读完；细节下沉 reference；少用三段式、排比和整句加粗。
- “AI”只在描述执行者 / 工具时出现，不作为产品组织原则。
- 落点：`docs/README.md` 的“文档纪律” + `charter.md` / `system-model.md` 的正文。

### D7 docs 是 3.x 目标模型，不是当前实现快照

- 状态表用“已建 / 半建 / 未建 / 目标”区分；未实现的能力写明“待后续 change”，不写成已落地。
- 契约投影只写目标字段；权威仍在 `skills/_shared/references/`。目标字段尚无权威时标“待权威补齐”，不伪造。
- 理由：本 change 不改 skill 实现；docs 必须能表达目标，但不能冒充实现。

### D8 2.x 保留方式

- 不并存两套活文档；docs 原地改写。
- 2.x 内容由 git 历史保留；是否打 `v2.0-baseline` tag 另行决定。
- 迁移顺序：先把 `lines/` 内容并入 `reference/objects.md`，再删旧文件，避免内容丢失。

### D9 验证

- `python skills/_shared/tests/check_docs.py .` 通过。
- `openspec validate redefine-product-theme --strict` 通过（`skip_specs`）。
- 根 README / docs README 的链接逐条可达；旧 `lines/` 链接零残留。

## Risks / Trade-offs

- [删除 lines/ 丢内容] → 先迁移到 `reference/objects.md`，再删；迁移清单逐篇核对。
- [旧链接断裂] → 先改 `docs/README.md` 地图，再改正文；最后 grep `lines/`、`loops/`、`ops-skills-manual` 零残留。
- [顶层过度抽象] → 顶层只三篇；对象 / 环细节全部下沉，不在顶层加表。
- [docs 目标与当前 skill 不一致] → 状态列 + “待后续 change”；不声称已实现。
- [扩展层过度设计] → 只做三个 Port；其余列“观察”，不建插件框架。
- [AI 味规则主观] → 落成可复核清单（可指认、去标签、八字段、事实/判断分离），在 review 时逐条对照。
- [check_docs 旧规则拦截] → 不新增文档类型；新页放 architecture/reference，元数据与链接齐备。

## Migration Plan

1. 改 `docs/README.md` 目标树与阅读路径；改 `architecture/README.md` 导航。
2. 重写 `charter.md`、`system-model.md`。
3. 新建 `reference/loops.md`、`reference/objects.md`；把 `lines/` 五篇内容迁入后删除旧文件。
4. 新建 `architecture/compatibility.md`；在 system-model 写“扩展缝”。
5. 适配 `architecture/contracts/` 的 README + 七页；新增 `loop.md`、`lifecycle-object.md`。
6. 适配 `technical/mode-system.md`、`reference/mode-matrix.md`、`reference/report-schemas.md`、`deployment.md`、`technology.md`。
7. 适配 `user-guide/operator.md`、`project-owner.md`、`maintainer.md`、`getting-started/quick-start.md`；更新根 `README.md`。
8. 清理过期状态、拼写、幻影链接；跑 `check_docs.py` 与 `openspec validate`。

回滚：docs-only，`git revert` 本 change 提交即可；无数据 / 运行时副作用。

## Open Questions

- 是否在 3.x docs 定稿后给 2.x 打 `v2.0-baseline` tag：不影响本 change 的文档写法，可后定。
- `and-machine-manage` 是否在后续机械 change 改名为 `and-infra-manage`：不影响本 change 的模型与文档用词，可后定。
