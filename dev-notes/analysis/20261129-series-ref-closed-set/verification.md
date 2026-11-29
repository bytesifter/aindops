# 验证：§3.9 统一闭集规则集（2026-11-29）

## 规则集

[rule set](ruleset.json)：1 条机械规则（裸 `§中文数字` 且同行无篇号式）+ 2 条 llm 规则（可寻址 / 完整性）+ 2 条 coverage_gap。

## 样本两向验证

| 样本 | 机械 findings | llm 判定 | 结论 |
|---|---:|---|---|
| `legal-number.md`（`A11 §十`） | 0 | 篇号在索引内 → 合法 | 零误报 |
| `legal-desc.md`（`见《台账模型》第十节`） | 0 | 篇名在索引内 → 合法 | 零误报 |
| `external.md`（`ISTQB §4.2`） | 0 | 外部文献 → 放行 | 零误报 |
| `bare.md`（`§十`） | 1 | 裸悬挂 → 非法 | 命中 |
| `mixed.md`（`A11 §十 与 §九`） | 0 | 同一行含裸 §，机械整行跳过（gap）→ llm 兜底 | 覆盖缺口已记 |
| `wrong-section.md`（`A13 引 A11 §九`，实为 §十） | 0 | 节号错 → llm finding | 命中（llm） |
| `no-index.md`（`A11 §十` 但索引无 A11） | 0 | 可寻址缺口 → llm finding | 命中（llm） |

## 本仓 articles 回归

8 篇逐篇跑机械规则：findings 均为 0；外部文献 `§` 零误报。

## 覆盖缺口（规则集内已记）

1. `series-ref-same-line`：同一行同时含合法篇号式与裸 § 时整行跳过，需 llm 兜底。
2. `series-ref-descriptive`：描述式篇名是否在索引内，机械层拿不到索引，落 llm。

**最后更新**：2026-11-29
**版本**：0.1
