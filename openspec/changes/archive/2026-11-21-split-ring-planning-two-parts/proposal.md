# Proposal

## Why

规划层只建模了环的 skill 部分：skill-map 有 28 行目标态与未建环占位，而每环的功能实现（入口动词 / 引擎脚本 / 常驻文档 / 声明面）从未成为规划对象——机制层唯一被规划过的局部只有 AGENTS-deploy 的入口契约。四张规划表（charter 缺行、loops 现状句、skill-map 占位、台账 D 行）都没有「已建环缺一个槽位」的表达形式，缺口因此不可见：独立部署编排、需求处置执行者、revert、已派发撤承接四项连台账行都没有；abandon 只活在台账（D-22）；评测与能力升级入口有词无承载。F-96（2026-11-20 手工废弃致三份未入库 change 定义永久丢失）是缺口不可见的直接代价。本轮探索（会话 2026-11-20/21）裁决采用「拆法 A」：环数不变，每环拆成 skill 部分 + 机制部分，两份规划清单。

## What Changes

- **docs/architecture/system-model.md**：环的结构声明补第二层——每环由 **skill 部分**（agent 调用面，and-* skill）与 **机制部分**（功能实现：入口动词 / 引擎脚本 / 常驻文档 / 声明面）构成；在 §3 新增小节作为唯一权威声明处，§2 坐标系加注记。
- **docs/reference/skill-map.md**：§1 定位从「五环 skill 目标清单」扩为「环资源清单（skill 层 + 机制层）」；新增**机制层清单**节——三个已建环（定义 / 实现 / 环境）按步骤逐行列 [有] / (缺)，缺口带台账锚（D-22 / D-24 / D-27 在册）或显式「未登记」；§4 远期占位补已建环槽位两行（独立部署编排、迭代 abandon 槽位）。
- **docs/charter.md**：§七 实现环、环境环**新增「缺」行**（此前仅定义环有缺行结构）；定义环缺行同步裁决——移除已交付项「需求 / 方案的生产者 skill」（D-01 / D-02 / D-13 已由 `and-iteration-draft` 交付，2026-11-19），保留能力升级统一入口与评测闭环。
- **docs/reference/loops.md**：定义 / 实现 / 环境三环的「现状」句从粗值扩为「粗值 + 缺口句」（意图放弃、独立部署无槽位、处置无执行者等缺口在此可查）。
- **README.md（根）**：项目面一段同步环的两部分结构（一句话级，细节指向 docs）。
- **docs/README.md**：文档地图同步——skill-map 定位描述更新、文档清单状态刷新。

## Capabilities

### New Capabilities

- 无（`skip_specs: true`——本仓 openspec 不承载 specs，见 AGENTS.md §六.9；本 change 纯规划文档改造，无 spec 级行为变化）

### Modified Capabilities

- 无（同上）

## Impact

- **改动面**：根 `README.md` + `docs/` 下 5 文件（README.md / charter.md / architecture/system-model.md / reference/skill-map.md / reference/loops.md），共 6 文件；无代码、无 API、无依赖变化。
- **不触碰**：`norms/`（规范正文零改动）；`skills/`（含 `skills/_shared/references/lifecycle-object-contract.md`——A / B / C 表唯一权威保持不动，机制层清单以指针引用其缺口）；`dev-notes/`；`openspec/config.yaml`；任何机制实现与 skill 目录。
- **文档元数据**：docs 文档页脚版本维持生效产品版本 1.3.0（norms/AGENTS-docs.md §1.4），「最后更新」刷新为本 change 日期。
- **下游承接项**：全盲项（独立部署编排、已派发撤承接、revert 通道）需 master 侧经 `and-workitem-register` 登记 D 行；本 change 不直写台账（治理线单写者在 master worktree）。登记动作不阻塞本 change 交付，但必须在本 change 收口报告中留痕。
