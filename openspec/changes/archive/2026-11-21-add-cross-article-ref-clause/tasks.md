# Tasks

## 1. 规范条款修订

- [x] 1.1 `norms/AGENTS-article.md` 新增「系列文章跨篇引用」小节（三段：记法闭集 / 引用完整性 / 可寻址，各带正反示例），验证：`python skills/_shared/tests/check_norms.py .` rc=0
- [x] 1.2 §4.2 检查清单增「跨篇引用核对」一项（指向新小节），验证：check_norms rc=0 且清单项与新小节互相可寻址
- [x] 1.3 外部文献节号放行判据写入条款示例（`ISTQB §4.2` 形态合法、裸 `§中文数字` 悬挂引用违规），验证：示例与本仓 `articles/` 现存 4 处外部引用对照全部落合法侧

## 2. 校验侧接线

- [x] 2.1 规则集重抽取：记法闭集落 `regex_line_scan`（`A\d+\s*§` / `§中文数字` 两形态），完整性与可寻址落 `mode=llm` + coverage_gaps，验证：规则集含两形态机械规则与 llm 规则，gaps 如实记录
- [x] 2.2 两向验证——本仓存量：`articles/` 全量跑校验，验证：4 处外部文献引用零误报；构造样本：系列内节号错 / 挂名引用各一例，验证：均命中（机械 finding 或 llm finding 附被引定位）
- [x] 2.3 报告可复核性复核，验证：引用类 finding 均附「篇 + 节 + 原句」定位，无悬空结论

## 3. 收口验证

- [x] 3.1 与 D-21 条款合并后的规范全文复核（两小节边界、§4.2 两行清单），验证：check_norms rc=0、无复述冲突、`AGENTS-writing.md` 引用关系完好
- [x] 3.2 全量 checker 回归，验证：双绿

## Workflow follow-up

- 他仓修 6+2 处并全量核对存量引用（执行时按台账受理语义另记，F-90 关闭行注明余项归属）。
- 三件套由 and-iteration-draft 从 change 工件派生；收口走 and-feature-qualify。
