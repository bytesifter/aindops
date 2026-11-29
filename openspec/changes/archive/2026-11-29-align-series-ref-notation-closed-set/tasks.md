# Tasks

## 1. 规范条款修订

- [x] 1.1 重写 `norms/team/AGENTS-article.md` §3.9 三段为单一闭集（两种合法形态 + 可寻址经系列索引反查 + 跨系列内联篇名 / 链接），验证：`python skills/_shared/tests/check_norms.py .` rc=0 且 §3.9 内不再出现「合法形态必然违另一条」的表述
- [x] 1.2 机器条款改为「机械只抓非法裸 `§中文数字`（同行无篇号式）；两合法形态落 `llm`；外部 `§` 放行」，验证：条款含该口径与外部放行例；本仓 `articles/` 外部 `§` 全部落放行侧
- [x] 1.3 §4.2 检查清单「跨篇引用核对」改指统一闭集，补两合法 / 两非法示例，验证：清单行与 §3.9 锚互相可达；`check_norms.py` rc=0
- [x] 1.4 更新页脚「最后更新 / 版本」，验证：`check_norms.py` 元数据断言 rc=0

## 2. 校验侧接线与回归

- [x] 2.1 按 `and-article-validate` 流程重抽取规则集：单条机械规则抓裸 `§中文数字`（同行无篇号式）+ 完整性与可寻址 `mode=llm`，验证：规则集 JSON 含 1 条机械规则与 2 条 llm 规则，`coverage_gaps` 如实记录（同行合法 + 裸 § 跳过、描述式需索引）
- [x] 2.2 两向样本验证——合法两形态零误报；非法裸 `§` / 错误节号 / 挂名各一例命中，验证：finding 附「篇 + 节 + 原句」定位
- [x] 2.3 本仓 `articles/` 8 篇全量跑校验，验证：外部文献 `§` 零误报
- [x] 2.4 全量 checker 回归，验证：`check_norms.py` / `check_docs.py` / `check_skill_contracts.py` 均 rc=0

## Workflow follow-up

- 他仓存量系列引用复校（若有），执行时按台账受理语义另记。
- 三件套由 and-iteration-draft 派生；收口走 and-feature-qualify。
