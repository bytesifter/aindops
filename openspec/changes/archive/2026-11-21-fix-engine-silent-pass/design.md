# Design

## Context

- `engine.py` 是固定解释器：规则集（JSON）× 被检 markdown → findings + llm_rules + coverage_gaps。
- 现状两处静默失效（证据见 proposal）：
  - `prim_regex_line_scan`（:107）`pat.match(line)` 从行首匹配——pattern 不自锚定时行中命中漏报；
  - `main()`（:344）`raw.decode("utf-8")` 保留 BOM——BOM 文件的行首类规则全失配。
  - 对照：`:341` 读规则集文件已经用 `utf-8-sig`，被检文件没有——同一文件两种读法。
- `coverage_gaps` 机制现成（规则集字段 + `run()` 返回值 + 报告消费），「回落 mode=llm + 记 gap」是 SKILL.md 已声明的惯例。
- 测试面：`tests/test_engine.py`（标准库 unittest，直接调 `engine.run()`）。

## Goals / Non-Goals

**Goals:**

- BOM 文件的标题类规则恢复正常命中（F-56 归零）。
- 未锚定的 `regex_line_scan` pattern 从「静默 0 命中」变为「coverage_gap 可见」（F-55 归零）。
- 既有命中语义零变化：已经能命中的规则，修后命中面不变。

**Non-Goals:**

- 不改 `pat.match` → `pat.search`（执行语义保持）。
- 不动规则集抽取流程与 `cache.py`（F-57 规则集复现性暂缓，不在本 change）。
- 不清理既有规则集内容（锚定修正属规则作者侧，本 change 只让不可见变可见）。

## Decisions

**D1 · 解码改 `utf-8-sig`（一行修）**：`main()` :344 `raw.decode("utf-8")` → `raw.decode("utf-8-sig")`。无 BOM 时 `utf-8-sig` 与 `utf-8` 行为完全一致，仅剥头部 BOM；`except UnicodeDecodeError → errors="replace"` 分支保持。`raw` 原字节不动——`prim_bytes_fact`（:169）的 encoding / bom 事实继续读 `raw`，报告事实面不受影响。备选「手动判 3 字节剥除」无增益，弃。

**D2 · 未锚定 pattern 记 gap，不改语义**：在 `run()` 的机器规则分派处，对 `primitive == "regex_line_scan"` 的规则校验 `params.pattern` 是否以 `^` 开头；未锚定 → `coverage_gaps` 追加 `{"id": <规则id>, "reason": "regex_line_scan pattern 未自锚定（match 按行首匹配），行中命中不可达"}`。理由：改 `search` 会放大既有规则集的命中面（行为破坏），文档化 + gap 让失配可见且可由规则作者自行修正。备选 A（换 `search`）与备选 B（静默容忍）均弃。

**D3 · 文档与实现同轮落地**：`SKILL.md:96` 原语表 `regex_line_scan` 行补「pattern 按行首锚定解释，须自锚定 `^` 才能命中行中位置；未锚定记 coverage_gap」——规则的消费者（抽取规则的 AI）与审阅者同源可见。SKILL.md 哈希变化使规则集缓存自动失效，首轮重抽取即按新文档产规则。

**D4 · 回归用例贴合实测形态**：三组用例直接复刻台账实测——① BOM + `## 二级标题`：`^## ` 规则 1 命中、`heading_sequence` 不再 0；② 未锚定 pattern（`TODO`）+ 行中 TODO → findings 空 + gaps 含该规则 id；③ 自锚定 pattern（`^.*TODO`）→ findings 命中、gaps 无。用例进 `tests/test_engine.py` 既有 class 风格（unittest + `engine.run()` 直调）。

## Risks / Trade-offs

- **首轮 gap 数可能不为零**：既有规则集若存在未锚定 pattern，修后首轮报告会多出 gap 条目——这是可见性的目的本身，验收时人工确认 gap 均为真实未锚定即可，不是回归。
- **D2 只在 `regex_line_scan` 上校验**：`filename_pattern`（:155，`pat.match(ctx["filename"])`）语义是「全名匹配」，行首锚定即预期语义，不校验——避免误报。
- **部署副本滞后窗口**：修复合入 master 后、目标项目 `and update` 前，下游副本仍是旧引擎——与现状一致，不新增风险；收口时按 F-92 教训复跑 `check_skill_copy_sync`。
