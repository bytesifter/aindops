# 迭代需求：article-quality-overhaul

- 分支：feature/article-quality-overhaul
- 批次：2026.11.20

## 需求清单

- R-1 引擎锚定校验可见性（F-55）：`regex_line_scan` 的未自锚定 pattern 在规则集载入路径记入 `coverage_gaps`，`match` 执行语义不变
- R-2 引擎 BOM 解码修复（F-56）：被检文件解码剥 BOM，BOM 文件的标题类规则正常命中，`bytes_fact` 事实不受影响
- R-3 人读面声音条款（D-21）：`AGENTS-article.md` §3.5 新增三类负向判据（模板化节奏 / 机械对称 / 读者招呼套式）带密度参考线与修辞豁免边界
- R-4 跨篇引用条款（F-90）：`AGENTS-article.md` §3.9 新增三段条款（记法闭集 / 引用完整性 / 可寻址）+ 外部文献节号放行形态
- R-5 校验接线：规则集含声音与引用规则（`mode=llm` + `coverage_gaps` 显式回落），记法机械规则两向验证通过
- R-6 声音基线报告：本仓 `articles/` 全量计数落 `dev-notes/analysis/`，按密度排序并注记范围偏差

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | P1 | 引擎 0 findings 不可信，漏报无迹象（台账 61 分） |
| R-2 | P1 | BOM 文件标题规则永久假阴（台账 63 分） |
| R-3 | P1 | 规范对 AI 味零判据，两次校验零命中（台账 51 分） |
| R-4 | P1 | 跨篇引用三面无判据，他仓 6 处 2 真错（台账 64 分） |
| R-5 | P1 | 条款不接线即不产生校验义务（规则没长眼睛） |
| R-6 | P1 | 存量复审无基线则改稿无序 |

## 判据摘要

- R-1：未锚定 pattern 样本 findings 为空且 `coverage_gaps` 含该规则 id（`test_engine.py::AnchoredPatternGapTest`）
- R-2：BOM + `## 二级` 样本 `^## ` 规则命中、`heading_sequence` 非 0（`test_engine.py::DecodeTextBomTest`）
- R-3：`check_norms.py .` rc=0 且条款含参考线与 §10.4 豁免边界
- R-4：`check_norms.py .` rc=0；本仓 4 处 ISTQB 引用落放行侧（`series-match=False`）
- R-5：违规样本命中 2（裸 `§九` / `实为 §十`）、合法 `A0x §N` 与 ISTQB 零误伤、本仓存量 0 命中
- R-6：基线报告落 `dev-notes/analysis/article-voice-baseline-20261120.md`，覆盖本仓全量 8 篇

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| myagent / myllm-example 等部署仓 | `and update` 再生 skill 副本（engine / SKILL.md） | 否 | 无（机械再生） |
| 他仓系列文章 | 6+2 处跨篇引用修复 | 否 | 无（follow-up 另记） |
| 无 | 无 | 否 | 无 |
