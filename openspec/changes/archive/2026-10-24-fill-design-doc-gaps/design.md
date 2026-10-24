# Design

## Context

审计发现与归属裁决见 proposal.md（Why）。补充与本设计相关的现状约束：

- 规范体系对文档的宪法约束是**单一权威**（`../AGENTS.md` §六.7）：`docs/` 层承载设计/规划视角，[禁止] 复述 skill `references/` 行为正文；细化链两层分工为架构答「长什么样」、技术方案答「怎么做对」（`./norms/AGENTS-project.md` §6.3）。
- 先例：`add-architecture-docs`（已归档）证明了纯文档 change 的任务形态（撰写/迁移 + 每任务验证条款 + 终检）与 skip_specs 用法。
- `docs/architecture/README.md` 的活引用仅 `docs/roadmap.md` 三处；`docs/ops-skills-manual.md` 的活引用仅 `./norms/AGENTS-skill.md`、根 `README.md`、`docs/architecture/business.md`——其余引用全在归档 change 与治理报告等历史产物中（证据不可变，不改写）。

## Goals / Non-Goals

**Goals:**

- 六处审计 finding 全部闭环：位置关三处 [必须] 缺失补齐、两处归属失配按人裁决执行、声明面悬空指针修正
- `docs/technical/skill-system/` 以「设计决策与理由」为内容边界，成为细化链技术方案层的首位住客
- 全部活引用同步，无断链、无悬空锚

**Non-Goals:**

- 不新增/修改任何 skill 行为、`references/` 行为标准正文、守卫脚本（command description 漂移守卫为另案，见审计支线 A）
- 不建 `docs/developer-guide/` 作者教程（缺口 B，人未选入，留待后续 change）
- 不改写历史产物；不动 `agents-defaults.yaml` 与规范正文（`AGENTS-docs.md` §1.2 行文歧义仅作观察记录）

## Decisions

- **D1 单主题、单 change**：六项任务同源（同一份审计报告缺口清单）、同一目标（文档体系合规与细化链补齐），合成一个 change。备选拆「合规修复」与「技术方案层」两个 change：拒绝——发现同源、总量小（约 10 个文件），拆分徒增两次收口开销（`./norms/AGENTS-openspec.md` §一 单主题判据）。
- **D2 skip_specs**：本 change 无任何 skill 行为契约变化，且含规范指针行修改（`AGENTS-skill.md` §三），按 `../AGENTS.md` §六.9 与 `./norms/AGENTS-openspec.md` §一 [必须] skip_specs；`.openspec.yaml` 已声明。
- **D3 architecture/README 退役方案**：其系统概览段（一句定位「仓库形态的工具」）并入 `business.md` §1 定位节；分篇导航职能由各篇「相关文件」元数据与 `roadmap.md` §十 承担。备选「规范为目录索引开豁免」：拒绝——规范明文「理论上不应存在未定义类型」，为索引开豁免属规则增生；人已裁决删除。
- **D4 手册迁移引用面**：改三处活引用（`./norms/AGENTS-skill.md` §三 与「相关文件」行、根 `README.md` 仓库内容行、`business.md` 两处）；归档 change、治理报告、`dev-notes/` 需求与证据中的旧路径一律不改写（历史证据不可变）。
- **D5 skill-system 拆篇结构与内容边界**：`README.md`（总览 + 决策摘要）+ 四拆篇——`governance-loop.md`（qualify→admit 交接契约、tidy→discard 报告即契约、硬顺序的设计理由）、`audit-family.md`（五审计件判据来源与互补、替代守护边界）、`shared-engine.md`（`_shared` worktree_\* 模块所有权与调用口径，指针 `gate-contract.md` 等实现侧契约而不复述）、`entry-matrix.md`（执行入口 × 操作对象矩阵，`application.md` §5 编排面的展开）。每篇 [必须] 引用 `application.md` 上游章节（`./norms/AGENTS-docs.md` §1.7）；[禁止] 复述任何 `references/` 行为正文。
- **D6 getting-started 内容策略**：`installation.md` 以后端安装为主线（`npm link` 本仓开发模式 + `cli/README.md` 为详尽权威，引用不复述）；`quick-start.md` 面向目标项目接入者（`and init` → `and update` → `and-env-ready` 就绪 → 进入迭代环）。备选「照搬 cli/README」：拒绝——跨层重复，违反单一权威。
- **D7 LICENSE 类型假设**：默认 MIT 入库；版权人与许可证类型由人终审，apply 阶段可平替（任务中显式标注此假设）。
- **D8 三类任务口径**：纯文档 change 无「代码实现」类任务（先例 `add-architecture-docs` 同型通过收口）；正确性由每任务验证条款 + 终检任务（全量单元测试与守卫套件无回归）承载。

**上游确认（§6.3）**：愿景 ✓ `docs/roadmap.md`；架构 ✓ `docs/architecture/` 五必备篇；技术方案层 = 本 change 产物本身——本 change 为修正类（非升级迭代），无独立技术方案层，按 §6.3 表第三行显式标注该层不适用。

## Risks / Trade-offs

- [概览并入或手册迁移漏改活引用] → 任务内置 grep 自检 + 终检全量链接自检（六文件互引相对路径与 `§` 锚逐一可达）
- [skill-system 拆篇与 skill `references/` 双写漂移] → D5 内容边界（只写设计理由与指针，行为正文零复述）；复验可跑 `and-design-audit` 确认无新增「未定义文档类型」
- [config.yaml 编辑误伤 schema/规则字段] → 仅 context 内一行指针替换，`schema:` 与其余字段不动；`openspec validate` 复检
- [MIT 假设与版权人意向不符] → 任务显式标注假设，apply 时人可平替许可证文本

## Open Questions

- LICENSE 许可证类型与版权人署名——apply 阶段由人终审（不影响任务拆分与结构）。
