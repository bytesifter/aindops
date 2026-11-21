# Design

## Context

现状：skill-map 是唯一的规划清单（§3 目标态 28 行 + §4 未建环占位），机制层（入口动词 / 引擎脚本 / 常驻文档 / 声明面）从未成为规划对象——唯一被规划过的局部是 AGENTS-deploy 的入口契约。charter §七 仅定义环有「缺」行；loops 现状句只写「已建 / 半建 / 未建」粗值。动机与范围见 proposal.md——Why；本 change 的授权改动面 = 根 README + docs/ 下 5 文件（用户 2026-11-21 裁决）。

既有词汇约束：system-model §2 坐标系 Z 层已有「载体：skill / entry / CLI」、§7 已定义 carrier 三形态；本设计**不新增轴、不新增概念名**，只把既有载体词汇升格为环的结构部分（skill 部分 / 机制部分）。

## Goals / Non-Goals

**Goals:**

- 每环两部分（skill 部分 + 机制部分）在系统模型层成为一等结构，单一权威声明一处、其余文档投影。
- 三个已建环（定义 / 实现 / 环境）的机制层清单建成：按步骤逐行 [有] / (缺)，缺口带台账锚或显式「未登记」。
- 缺口在 charter §七（产品层）、loops 现状句（契约层）、skill-map §4（槽位层）三处各自权威可查，全盲项从此有落点。

**Non-Goals:**

- 不建任何 skill、不动任何机制实现；`norms/`、`skills/`、`dev-notes/`、`openspec/config.yaml` 零改动。
- 不直写台账（治理线单写者在 master；全盲项登记为下游承接项，见 proposal Impact）。
- 不重画环图为双 lane（D5）；不新增文档文件（D1）。
- 不发布环 / 运营环的机制层清单（整环未建，占位已在 §4，避免为未建环造空表）。

## Decisions

| # | 决策 | 理由 | 备选与否决理由 |
|---|---|---|---|
| D1 | 机制层清单的家 = skill-map 扩节；§1 定位声明从「五环 skill 目标清单」扩为「环资源清单（skill 层 + 机制层）」 | skill-map 本就是查表文档（「查表用，不叙事」），机制清单同为查表性质；与 §2 环图、§4 占位同处一册，交叉引用最短 | 新册 `docs/reference/mechanism-map.md`：否决——增加一个权威文件与一份同步义务，且 skill-map 定位本就该随清单扩面而改 |
| D2 | 两部分结构的**唯一权威声明**放 system-model §3 新小节（「环的两个部分」），§2 坐标系加一行注记 | docs/README §6 单一模型纪律：「五环 + 对象登记 + 6 权限 + 环间接口 + 扩展缝只在 system-model 维护」——环的结构声明属模型层；既有 Z 层载体词汇（skill / entry / CLI）是其概念基础 | 声明放 charter（否决：charter 只做产品层陈述，§九明令不维护单一模型）；放 skill-map（否决：查表文档不定义模型） |
| D3 | charter 定义环缺行移除「需求 / 方案的生产者 skill」，保留「能力升级统一入口」「评测闭环」，并新增「已派发需求的撤承接」 | 「生产者」已交付：D-01 / D-02 / D-13 关闭行（backlog.md 已交付索引，2026-11-19，add-iteration-draft 归档 8c60c337）——迭代 requirements / design 的 AI 直产已落地；若该词另有所指（定义环自身的需求文档生产者），apply 后由人复核，回退方案见 Risks | 保留原句并加注（否决：缺行是状态断言，留着已交付项即陈述失真，AGENTS-docs 不朽端纪律不允许「注释豁免错误断言」） |
| D4 | 缺口记法：机制层清单与占位的 (缺) 行只记「缺口 + 锚点」（D-xx 在册锚或显式「未登记」），**不写实现方案、不发明未立项语义** | loops 的处置 / 门 / 终态契约正文一字不动——abandon / revert / 撤承接的语义由后续 change 立项时定义；规划文档只记「缺」，不预设裁决 | 在清单行直接写 abandon 语义草案（否决：与 D-22 立项裁决冲突，产生第二语义源） |
| D5 | skill-map §2 各环图保持单链不重画；两层结构由 §3（skill 目标态）与新增机制层清单节承载，§2 图加一行指向注记 | 图表达环内活动路径，表表达资源与缺口；重画 8 步双 lane 图的维护成本高且信息与表重复 | 双 lane 图（否决：ASCII 双 lane 宽表在终端渲染脆弱——docs/README §6「一页一主张」；且 D10 类先例：盘点名下图表分工已有「主表 / 附表」分流习惯） |
| D6 | objects.md 本 change 不动 | 意图路径缺口（B 表无 abandon、A 表只有成功路径）由机制层清单承载；objects.md 是对象登记投影，再记一遍缺口即投影层重复 | objects.md §4 加边界注记（否决：同一缺口两处记载违反「一文件一主题」；如 review 需要可作一行指针补入，代价低） |
| D7 | 改动面硬边界：根 `README.md` + `docs/README.md` / `charter.md` / `architecture/system-model.md` / `reference/skill-map.md` / `reference/loops.md` 恰 6 文件 | 用户授权范围（「只改根目录 readme 及 docs」）与单一权威分工的交集；每处改动各有唯一动机（声明 / 清单 / 缺行 / 现状句 / 地图 / 项目面） | 扩到 user-guide（否决：操作手册描述现状操作，不承载规划缺口）；扩到 objects.md（见 D6） |
| D8 | 上游引用完整性：L1 愿景层 = charter，L2 架构层 = system-model，本 change 不超出两者边界；L3 技术方案层**不适用**（纯文档改造，无技术方案），显式标注 | norms/AGENTS-project.md §6.3 允许缺层但须显式标注；本 change 的全部内容均可在 charter / system-model 找到锚 | — |

## Risks / Trade-offs

- [两层清单与 §3 计数口径混淆] → 机制层清单独立计数（不混入 28）；skill-map §5 计数口径句补「skill 层 28 行、机制层另行计数」说明。
- [D3 裁决误删（「生产者 skill」另有所指）] → 证据链（D-01/02/13 关闭行 + add-iteration-draft 归档号）写入 charter 改动与迭代 README；若复核判定另有所指，回退该行并改记「迭代层生产者已交付，定义环自身生产者仍缺」。
- [机制层清单与 AGENTS-deploy 入口契约重复] → 清单行只记「有 / 缺 + 指针」，动词契约正文权威仍在 norms/AGENTS-deploy.md 与 deploy/README.md，清单不复述。
- [(缺) 行被误读为已立项承诺] → 统一带「未登记」标记或 D-xx 锚；占位表沿用既有「不产生命令、不建目录、不计数」口径。
- [六文件同步漂移（改一处忘另一处）] → tasks 按依赖排序（模型 → 清单 → 缺行 → 现状句 → 地图 → 项目面）+ 末任务做链接可达与页脚自检（docs/README §6 纪律）。

## Migration Plan

纯文档原地改写，无迁移：docs/README §6「不并存旧代」纪律——上一代由 git 历史保留。回滚 = `git revert` 本分支合并提交；无数据 / 行为影响。

## Open Questions

无——探索期三项 open questions 已收敛：清单的家（D1）、charter 断言裁决（D3，含回退方案）、台账登记时序（proposal Impact 下游承接项）。
