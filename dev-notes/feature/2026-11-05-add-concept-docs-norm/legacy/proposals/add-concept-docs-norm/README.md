# 迭代技术方案:add-concept-docs-norm

> 方案总览(决策摘要)。完整决策与备选取舍、风险与回滚见 openspec change `add-concept-docs-norm` 的 design.md(D1-D10),本文件不复制其正文。
> 本文件是**迭代层技术方案文档(权威)**(`norms/AGENTS-docs.md` §1.8);openspec change `add-concept-docs-norm` 引用本文档。
> 最后更新:2026-11-05

## 一、决策摘要

- **声明式双端(D1/D5/D7)**:每篇头部声明行锚定不朽端或精确端,规范按端执法;端别判据 = litmus 一句话(删台账具体值,结论仍立 → 不朽端);声明行单行 + 固定 token「真值锚：不朽端 / 真值锚：精确端」+ 位置固定,可 grep 可审计。备选「全仓统一不朽端 / 新增第三类型 / 复用化石态」均被否。
- **禁令刻度 = 状态断言(D2)**:会烂的不止数字,ZDR/HIPAA 类第三方事实同样失效;禁状态断言而非禁数字,依据 B 篇两行实违教训。
- **识别器与质量线分立(D3/D4)**:三试金石只判端不判优;不朽端质量线独立四项;附录台账 = 化石区,吸收二维刻度上「精确 + 零同步」空集象限。
- **出处闸门本地化(D6)**:三类归属闸门在概念文档条目内自带完整表述,不跨层引用 article.md(触发层文件未加载即断链);语源重叠成本低于断链风险,article.md 结构禁令权威不动。
- **衰减率与豁免(D8/D9)**:精确端失效顺序「符号 > 行号 > 取值」;概念文档不入细化链(讲机制理解不产约束)。
- **案例与债(D10)**:案例章节记 A/B 端别判定与 B 篇实违;清偿归 mynewapi,本仓只立法。

## 二、并行协调

与 `add-prose-style-norm` 均编辑 `agents-defaults.yaml` 不同顶层段(`layout.docs` vs `prose:`),合入序互不阻塞;两 change 均合入后按各自 tasks 复核两段齐全。

## 三、引用关系

- 需求文档:`dev-notes/requirements/add-concept-docs-norm/README.md`(R-1–R-5);测试计划:`dev-notes/test-plans/add-concept-docs-norm/README.md`。
- openspec change `add-concept-docs-norm` 的 design.md 是决策明细权威,本文件是其迭代层摘要面。
