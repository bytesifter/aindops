# Tasks

## 1. 规范条款

- [x] 1.1 新增 `norms/team/AGENTS-article.md` §3.10「代码引用可定位」：地址式 / 嵌入式两形态 + 锚（行号 / commit）+ [禁止] 裸 `file:line` + 正反例，验证：`check_norms.py` rc=0 且条款含两形态与禁则
- [x] 1.2 §4.2 检查清单增「代码引用可定位」一行，验证：清单行可寻址 §3.10；`check_norms.py` rc=0
- [x] 1.3 更新页脚版本，验证：`check_norms.py` 元数据断言 rc=0

## 2. 校验侧接线与回归

- [x] 2.1 按 `and-article-validate` 流程重抽取规则集：`regex_line_scan`（`path:line` 且同行无 URL）+ `mode=llm`（引用块上下文）+ coverage_gaps，验证：规则集含两规则，gap 记录跨行上下文不可判
- [x] 2.2 两向样本验证——地址式 / 嵌入式放行；裸 `tool_call.py:160-162` 命中；日志 / 堆栈含 `file:line` 由 llm 放行，验证：finding 逐条附引用块定位
- [x] 2.3 本仓 `articles/` 8 篇回归，验证：裸代码引用 0 误报
- [x] 2.4 全量 checker 回归，验证：`check_norms.py` / `check_docs.py` / `check_skill_contracts.py` rc=0

## Workflow follow-up

- 他仓 `myllm-example` 8 处裸代码引用复校与改文，执行时按台账受理语义另记。
- 三件套由 and-iteration-draft 派生；收口走 and-feature-qualify。
