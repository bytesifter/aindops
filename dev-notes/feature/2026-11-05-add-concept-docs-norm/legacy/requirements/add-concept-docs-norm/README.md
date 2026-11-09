# 迭代需求:add-concept-docs-norm

> 本迭代把「概念文档」固化为规范体系的一等文档类型:补齐 `AGENTS-docs.md` §1.3 类型身体(落点/骨架/双端纪律/质量线)、目录表与变更-文档映射登记、`agents-defaults.yaml` 落点默认值、`AGENTS-project.md` §6.3 细化链豁免,并以案例附录记录 A/B 两篇符合性判定与 B 篇实违的下游对齐债。动机与查证证据见 openspec change `add-concept-docs-norm` 的 proposal.md(Why)。
> 本文件是**迭代层需求文档(权威)**(`norms/AGENTS-docs.md` §1.8);openspec change `add-concept-docs-norm` 引用本文档。
> 最后更新:2026-11-05

## 一、需求清单

| # | 需求 | 优先级 | 判据摘要 |
|---|------|--------|----------|
| R-1 | 概念文档类型身体(§1.3 四项 + 声明式双端) | 高 | 落点 `docs/concepts/<主题>/`(README + 按需拆篇);骨架「对象 → 模型 → 场景 → 边界」禁调查过程叙述;每篇头部声明行(单行、固定 token「真值锚：不朽端 / 真值锚：精确端」、可 grep);不朽端禁状态断言入正文、证据入台账带 as-of 戳、台账允许烂、零同步义务;精确端版本戳 + 同步义务 + 衰减率(符号 > 行号 > 取值);不朽端质量线四项(结论可复算/一名一概念/边界完备/无裸状态断言);三试金石仅作识别器 |
| R-2 | 目录表与映射登记 | 高 | `AGENTS-docs.md` §2.3 目录表补 `docs/concepts/` 行;§三 变更-文档映射补「精确端概念文档」同步触发行(上游变更影响其正文事实时随改,不朽端零义务);§1.2 按有无清单与 §1.8 层 2 枚举同步登记,目录描述单一口径 |
| R-3 | 落点默认值登记 | 中 | `agents-defaults.yaml` `layout.docs` 段补 `concepts:` 行;`user-guide` 注释让出「核心概念」占位改指 concepts 落点;YAML 可解析 + `check_no_loose_defaults.py` 通过 |
| R-4 | 细化链豁免 | 中 | `AGENTS-project.md` §6.3 补一句:概念文档不在细化链上、不产约束(防被误审计为「无下游约束的空头文档」) |
| R-5 | 案例附录与下游债 | 高 | `AGENTS-docs.md` 概念文档条目末补案例章节:A/B 两篇端别判定(litmus 演示)+ B 篇两行无锚引用实违描述(`state-ownership.md` L24/L26);清偿记为 mynewapi 侧对齐债,本仓只立法不清偿 |

## 二、非目标

- 不改 `AGENTS-article.md`(文章结构禁令权威不动)
- 不清偿 mynewapi B 篇两行实违(记为下游对齐债,属 mynewapi 侧)
- 不立词汇层文风纪律(归并行 change `add-prose-style-norm`)
- 不给概念文档引入校验 skill 或 CI 门禁(规范先行,工具化留待真实痛点)

## 三、下游承接项

- mynewapi B 篇 `state-ownership.md` L24(事实二·服务端会话形态)/L26(事实三·ZDR/HIPAA 合规姿态)两行无锚引用实违的清偿,归 mynewapi 侧对齐义务。
- 并行 change 合并复核(任务 4.1):`add-prose-style-norm` 合入 master 后,复核 `agents-defaults.yaml` 同时含 `layout.docs` concepts 行与 `prose:` 段且互不覆盖(两 change 编辑不同顶层段,合入序互不阻塞)。

## 四、引用关系

- 技术方案:`dev-notes/proposals/add-concept-docs-norm/README.md`(决策摘要,沉淀 change design D1-D10);测试计划:`dev-notes/test-plans/add-concept-docs-norm/README.md`(层表态与场景矩阵)。
- openspec change `add-concept-docs-norm` 的 proposal.md / design.md / tasks.md 引用本文档。
- 判据唯一权威:`norms/AGENTS-docs.md` §1.8「迭代三方案齐备与对齐」。
