# change↔代码一致性核对报告（2026-11-20）

- **核对对象**：`fix-engine-silent-pass` / `add-article-human-voice-clause` / `add-cross-article-ref-clause`（前置门禁口径的携带集，本步重取）
- **profile**：delivery
- **机械面**：`openspec validate` 三 change 全部 valid（skip_specs 零 delta 声明被接受）

## 语义面对账（tasks 完成态 ↔ diff 实况）

| change | tasks | diff 实况 | 判定 |
|--------|-------|-----------|------|
| fix-engine-silent-pass | 7/7 | `engine.py` `decode_text()`（utf-8-sig）+ `run()` 锚定校验、SKILL.md 原语表、`test_engine.py` 两类回归（21 用例） | 一致 |
| add-article-human-voice-clause | 8/8 | `norms/AGENTS-article.md` §3.5 声音条款（v4.3）+ §4.2 清单、SKILL.md L2 计数义务、基线报告 `dev-notes/analysis/article-voice-baseline-20261120.md` | 一致 |
| add-cross-article-ref-clause | 8/8 | `norms/AGENTS-article.md` §3.9 引用条款（v4.4）+ §4.2 清单、SKILL.md 定位义务、规则集 20 条（5 machine + 15 llm / 5 gaps） | 一致 |

## findings

- **WARNING（无位置证据）**：规则集存于用户缓存根（`~/.cache/opencode/skill-cache/and-article-validate/`），不入库——规则集内容以生成脚本留痕与会话报告为证，跨机复现依赖 F-57（规则集复现性，暂缓）。记账继续。
- 无 CRITICAL。

**可复核 CRITICAL 数：0**

（本报告 [禁止] 作为 and-feature-admit 门禁输入——门禁只消费 summary.json。）
