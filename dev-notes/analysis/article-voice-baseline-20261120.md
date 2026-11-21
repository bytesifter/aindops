# 文章人读面声音基线报告（2026-11-20）

- **判据出处**：`norms/AGENTS-article.md` §3.5「人读面声音（反 AI 模板味）」（本迭代 v4.3 新增）；参考线 = 条款原文（每千字 `——` ≥ 8 / 连续 ≥ 5 段加粗断言开场 / 「不是X而是Y」≥ 10 / 同款招呼套式 ≥ 3）。
- **计数口径**：`dash` = 全文 `——` 出现次数；`dash/k` = 每千字符密度（分母含代码与标点）；`sym` = 「不是…而是」正则计数；`run` = 最长连续「加粗断言起首段」段数；`greet` = 招呼 / 自我指涉套式正则计数。正则形态与条款指纹家族一致。
- **判定纪律**：本报告只出**计数与候选**（机器 + AI 提示位）；是否改稿由人逐篇复核终审（条款原文：机器与 AI 判定只作提示，不作终审；承重修辞不论密度豁免）。
- **校验链**：规则集 17 条（machine 5 + llm 12）已入缓存（key 含新条款哈希），声音三条判据落 `mode=llm` + `coverage_gaps`（密度类无 ISA 原语，回落记录可见）。

## 基线表（本仓 `articles/` 全量 8 篇，按破折号密度降序）

| # | 文章 | dash/k | sym | run | greet | 命中参考线 |
|---|------|-------:|----:|----:|------:|-----------|
| 1 | testing-lead-management.md | **8.1** | 2 | 2 | 0 | 模板化节奏（破折号 ≥ 8） |
| 2 | ai-native-software-engineering-shape-v3.md | 5.6 | **12** | 0 | 1 | 机械对称（对照句 ≥ 10） |
| 3 | testing-lead-map.md | 5.6 | 3 | 0 | 0 | — |
| 4 | ai-native-software-engineering-shape-v2.md | 5.3 | 6 | 0 | 1 | — |
| 5 | testing-lead-test-layers.md | 5.1 | 2 | 3 | 0 | — |
| 6 | ai-native-software-engineering-shape.md | 4.6 | 4 | 0 | 1 | — |
| 7 | testing-lead-test-design.md | 3.7 | 0 | **6** | 0 | 模板化节奏（连续加粗开场 ≥ 5） |
| 8 | ai-native-skill-development-survey.md | 3.5 | 1 | 4 | 0 | — |

**命中 3/8**。与台账 D-21 首评实测对照：shape-v3 对照句 12 处 = 台账 12 处；三篇密度 5.6 / 8.1 / 5.6 ≈ 台账 5.7 / 8.3 / 5.7（分母口径差 ≤ 3%）。

## 抽样双验证（L1 + L2 全链）

- 高密度样本 `testing-lead-management.md`：L1 machine findings = 1；L2 声音判定 = **命中**「模板化节奏」，结论附计数（dash/k=8.1 ≥ 8）。
- 低密度对照 `ai-native-skill-development-survey.md`：L2 判定 = **未超参考线**（dash/k=3.5），无误判。
- 两篇报告 `coverage_gaps` 均显式列出声音三条回落（`voice-template-rhythm` / `voice-mechanical-symmetry` / `voice-reader-address`），无静默丢弃。

## 范围偏差注记（如实记录）

台账 D-21 证据列的「跨 5 项目 42 篇实测」为**跨仓**总量；本仓 `articles/` 全量 = **8 篇**（即本报告范围）。其余约 34 篇在 myagent / myllm-example 等其他项目仓，不在本迭代可编辑范围——跨仓基线与改稿为 follow-up（执行时另记）。

## 改稿排队建议（终审在人，仅按密度排序）

1. `testing-lead-management.md`（破折号 8.1/千字，超标最重）；
2. `ai-native-software-engineering-shape-v3.md`（对照句 12 处，台账实测 v1→v3 反强化样本）；
3. `testing-lead-test-design.md`（连续 6 段加粗开场）。

复核时先看命中的指纹家族段落，改写为节奏有起伏的人读面表达；单处修辞与承重修辞（对偶 / 排比 / 引用）一律不动（§10.4 豁免）。

---

**生成**：and-feature-apply `add-article-human-voice-clause` 任务 3.1；计数脚本与计数原值见会话临时目录（TEMP，不入库）。
**最后更新**：2026-11-20
