# Proposal：新增概念文档类型规范（add-concept-docs-norm）

## Why

概念文档这一文档类型在规范体系中四项全空：`AGENTS-docs.md` §1.3（L52）仅一行占位且四项（是什么/何时写/写什么/怎么写）全空、§1.2 末（L45）的「未定义类型规则」无类可归、§2.3 目录表无对应行、§三 变更-文档映射无触发行。与此同时，下游项目 mynewapi 已产出两篇概念文档（A《一条请求为什么必须回到同一台机器》、B《状态为什么可以被留下》），自发形成「正文因果 + 附录台账精确」的三层结构并通过不朽判据检验，证明该文体有效但无规范可依；B 篇另有两行无锚引用实违（正文放会烂的事实而无出处），暴露了缺规范的实害。

本 change 把探索结论固化为规范：让「概念文档」成为一等文档类型，并引入「声明式双端」刻度（不朽端 / 精确端）解决概念文档固有的时效两难——纯推理永不过时但装不进任何会烂的事实，具体可查但背上同步义务。二维刻度图上五象限四占据（架构/技术方案=活精确、analysis=化石、articles=化石带出处闸门、不朽+同步=空集），概念文档是唯一空象限，正好由声明行按篇选择。

## What Changes

- `norms/AGENTS-docs.md` §1.2/§1.3：补「概念文档」类型身体——
  - 落点：`docs/concepts/<主题>/`（README + 按需拆篇，对齐 §1.7 既有模式）
  - 骨架：对象 → 模型 → 场景 → 边界；[禁止] 调查过程叙述
  - 声明式双端条款：每篇头部固定格式声明行（可 grep、可审计）锚定不朽端或精确端
  - 不朽端纪律：禁一切状态断言入正文（含 ZDR/HIPAA 类会烂事实，不止数字）、证据入附录台账（as-of 戳、允许烂、正文结论不得依赖台账现值）、零同步义务
  - 精确端纪律：版本戳 + 同步义务 + 衰减率条款（失效顺序：符号 > 行号 > 取值）
  - 不朽端自有质量线（结论可复算、一名一概念、边界完备、无裸状态断言）；「图能画错」等三试金石仅作识别器，不作不朽端质量标准
  - 出处闸门本地化：正文断言三类归属（可核实 / 标注观点 / 文内推理）在本节自带完整表述，[禁止] 跨层引用 `AGENTS-article.md`（article.md 属触发层，概念文档项目常不加载该文件，跨层引用会断链）；article.md 作为结构禁令权威不动
- `norms/AGENTS-docs.md` §2.3：目录表补 `docs/concepts/` 行（第五空格补齐）
- `norms/AGENTS-docs.md` §三：变更-文档映射补「精确端概念文档」同步触发行（上游变更时精确端须随改，不朽端零义务）
- `norms/agents-defaults.yaml`：`layout.docs` 补 `concepts/` 行；`user-guide` 注释让出「核心概念」占位（L109）
- `norms/AGENTS-project.md` §6.3：细化链补一句「概念文档不在细化链上，不产约束」
- 附录案例章节：记录 A/B 两篇对声明式双端的符合性判定（litmus 演示）与 B 篇两行实违的清偿要求（`state-ownership.md` L24 事实二·服务端会话形态、L26 事实三·ZDR/HIPAA 合规姿态——正文状态断言且出处标注「正文不可达」）
- 与并行 change `add-prose-style-norm` 互留一行指针：两 change 均编辑 `agents-defaults.yaml` 不同段，合并顺序注记见各自 tasks

**不在本 change 范围**：文风纪律与 `AGENTS-language.md` → `AGENTS-writing.md` 改名（归 `add-prose-style-norm`）；mynewapi 任何文件的修改（B 篇两行实违记为下游对齐债）；`.opencode/` 下两处他人未提交文件。

## Capabilities

> 本 change 属**规范内容变更**，按工作台规范（`AGENTS-openspec.md` §一）[必须] 走 `skip_specs`：不建 spec delta，`.openspec.yaml` 已登记 `skip_specs: true`。行为要求由规范正文本身承载（apply 阶段写入 norms 文件），下列能力面仅作规划索引。

- `concept-docs-norm`（规划索引，不建 delta）: 概念文档类型规范——落点与骨架、声明式双端刻度（不朽端/精确端）及各自纪律、附录台账规则、质量线、出处闸门本地化、变更-文档映射与默认值登记。

### Modified Capabilities

（无——主 specs/ 为空，无既有 capability 的 requirement 变更。）

## Impact

- **编辑目标**：`norms/AGENTS-docs.md`（§1.2/§1.3/§2.3/§三）、`norms/agents-defaults.yaml`（layout.docs）、`norms/AGENTS-project.md`（§6.3）
- **下游债**：mynewapi B 篇两行无锚引用的清偿不在本 change 内，仅在案例章节记为对齐义务
- **校验面**：`check_norms.py` 全量校验须通过；`and-norm-audit` 八维度审计须重跑
- **并行协调**：`add-prose-style-norm` 同样编辑 `agents-defaults.yaml`（不同段），两 change 独立可并行，合并顺序在 tasks 注明
