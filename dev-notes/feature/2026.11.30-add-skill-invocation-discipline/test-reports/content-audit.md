# 内容面审计：add-skill-invocation-discipline（2026.11.30）

- 迭代：`2026.11.30-add-skill-invocation-discipline`
- 内容面：`mixed`（norm + article）
- 审计时间：2026-12-01 10:35（Asia/Shanghai）
- 判定档位：`delivery`

## norm 面（and-norm-audit 八维度口径）

| 维度 | 结论 | 依据 |
|---|---|---|
| 归属与加载 | 通过 | §七 落流程层 `norms/flow/AGENTS-openspec.md`；加载条件「执行 openspec 操作」覆盖本文件，准出 / 准入经指针消费（`skills/and-feature-qualify/references/verify-standards.md` §三、`skills/and-feature-admit/references/integration-standards.md` §三） |
| 交叉引用 | 通过 | §7.7 指向 §三，锚点存在；对 analysis 报告与文章的引用是导航注记，不承载义务（`AGENTS.md` §六.4 引用方向条件不触发） |
| 边界与重复 | 通过（1 建议） | §7.1 机制叙述与文章 §二 同源，属「规范 / 宣导」分工；建议后续瘦身时把机制段压成一句 + 指针 |
| 内部一致性 | 通过 | 三维迁移表 / 三类合法重注 / 同状态禁止三处口径一致，无互斥条款 |
| 可执行性 | 通过（1 建议） | 判定依赖人 / AI 自检，无机械面（设计 D6 已声明）；建议 D-44 账本落地后补度量 |
| 元数据 | 通过 | 最后更新 `2026-12-01`、版本 `2.20`；`check_norms.py` 元数据断言 rc=0 |
| 语言政策 | 通过 | 简体中文；模态全为 `[必须]` / `[禁止]` / `[推荐]` 三档；无 `SHALL` / `MUST` |
| 时效性 | 通过 | 机制事实按 DSH 会话日志实测（2026-12-01）；工具侧 openspec 1.14.3 |

- 阻断项：0；建议项：3（机制段瘦身、机械面缺失、命名与触发面错位——后者已作实施发现登记去向）。
- 机械检查：`python skills/_shared/tests/check_norms.py .` rc=0，11 条 warning 全为既存项（`norms/core/AGENTS-test.md` / `closeout-orchestration.md` / `safety-redlines.md` / `verification-pipeline.md` / `governance-standards.md` / `discard-standards.md`），无本次引入。

## article 面（and-article-validate 本地规范口径）

- 机械规则（自 `norms/team/AGENTS-article.md` 运行时抽取 9 条）：`heading_sequence` / `meta-block` / `code_fence_info` / `filename_pattern` / `bytes_fact`（encoding / eol / bom）/ `wordlist_match` / `paragraph_stat`。
- 结果：**0 错误、0 警告**；3 个 `coverage_gaps`（系列跨篇引用闭合集、模板化指纹密度、事实三类归属）经人工判定通过。
- 结构：H2 一至七连续编号，标题内容化；无「你将掌握 / 前置知识 / 总结 / 延伸思考」类独立非正文块。
- 事实纪律：机制类给日志字段（`source.kind = skill-invocation`）；实测类给样本与日期（`b04e8bb3` / `8a43722c`，2026-12-01）；无出处群体断言 0 处。
- 指纹计数：`——` 每千字 1.9（参考线 8）；「不是…而是」1 处（参考线 10）；读者招呼套式 0 处。
- 阻断：0。

## 结论

| 面 | 结论 | 编号 |
|---|---|---|
| norm | pass（0 阻断 / 3 建议） | 本报告 |
| article | pass（机械 0 错，3 缺口人工通过） | 本报告 |

**最后更新**：2026-12-01
**版本**：0.1
