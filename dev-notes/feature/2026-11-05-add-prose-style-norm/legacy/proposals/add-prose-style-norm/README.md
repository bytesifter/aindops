# 迭代技术方案:add-prose-style-norm

> 方案总览(决策摘要)。完整决策与取舍、风险与回滚见 openspec change `add-prose-style-norm` 的 design.md(D1-D8),本文件不复制其正文。
> 本文件是**迭代层技术方案文档(权威)**(`norms/AGENTS-docs.md` §1.8);openspec change `add-prose-style-norm` 引用本文档。
> 最后更新:2026-11-05

## 一、决策摘要

- **法理定位(D1/D2)**:词汇纪律是出处闸门在声音层的推论,判据一刀(删词信息不丢 → 删)可复演、无审美争议;不立新审美、不引开源指南正文。
- **防误伤(D3/D4)**:豁免面五项(代码块 / 日志诊断 / RFC2119 对照表 / 引号提及 / 语境实义词)+ 明文不猎杀承重修辞。
- **黑名单落 defaults(D5)**:`agents-defaults.yaml` 新 `prose:` 段承载词表(§六.5 默认值分离),规范只立判据、不复述词表(§六.7)。
- **改名与立法捆绑(D6)**:scope 变更时机 = 改名时机,一次 change 付一次审计成本;迁移顺序 D7——台账先入账,中途态即受扫描器守护,校验收尾一次跑全。
- **新节落位(D8)**:writing.md 末尾追加,不打乱既有 § 锚(节号实施时按既有编号定)。

## 二、引用关系

- 需求文档:`dev-notes/requirements/add-prose-style-norm/README.md`(R-1/R-2);测试计划:`dev-notes/test-plans/add-prose-style-norm/README.md`。
- openspec change `add-prose-style-norm` 的 design.md 是决策明细权威,本文件是其迭代层摘要面。
