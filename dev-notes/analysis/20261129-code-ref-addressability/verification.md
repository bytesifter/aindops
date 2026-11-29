# 验证：§3.10 代码引用可定位规则集（2026-11-29）

## 规则集

[rule set](ruleset.json)：1 条机械候选规则（`path:line` 且同行无仓库地址）+ 1 条 llm 上下文判定 + 2 条 coverage_gap。

## 样本两向验证

| 样本 | 机械 findings | llm 判定 | 结论 |
|---|---:|---|---|
| `address.md`（URL + `src/tool_call.py:160-162` + as-of） | 0 | 地址式齐全 → 通过 | 零误报 |
| `address-short.md`（github.com + `src/tool_call.py:10`，无 as-of） | 0 | 缺 as-of → llm finding | 命中（llm） |
| `bare.md`（`tool_call.py:160-162` 裸引用） | 1 | 无仓库地址、未嵌入 → 非法 | 命中 |
| `log.md`（`runner.py:42` 堆栈） | 1 | 堆栈输出不属文章引用 → 放行 | 候选 + llm 放行 |
| `no-asof.md`（URL + `src/x.py:10`，无 as-of） | 0 | 缺 as-of → llm finding | 命中（llm） |
| `embed.md`（代码块入文） | 0 | 嵌入式 → 通过 | 零误报 |

## 本仓 articles 回归

8 篇逐篇跑机械规则：findings 均为 0（本仓无裸代码引用）。

## 覆盖缺口（规则集内已记）

1. `code-ref-cross-line-context`：仓库地址可能在上文 / 上一行，机械层只看同一行，跨行落 llm。
2. `code-ref-private-repo`：私有仓不可公开访问时改用嵌入式，机械层无法判可达性，落 llm。

**最后更新**：2026-11-29
**版本**：0.1
