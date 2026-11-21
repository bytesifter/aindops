# Proposal

## Why

`and-article-validate` 引擎存在两处静默失效，共性是「0 findings 的报告看起来干净，实则不可信」：

- **F-55**：`prim_regex_line_scan` 用 `pat.match`（行首锚定）执行规则，规则集作者的 `pattern` 若不自锚定（如 `TODO`），行中命中全部漏报——无 finding、无告警、无 coverage_gap（实测 `pattern=TODO` + 正文含 TODO → 0 findings，`search` 同输入命中）。
- **F-56**：被检文件用 `utf-8` 解码保留 BOM，BOM 文件的标题类规则（`^##` / `heading_sequence` / front matter 判等）永不命中，而 `bytes_fact(encoding=utf-8)` 仍报通过（实测 BOM + `## 二级标题` → `^## ` 0 findings，无 BOM 同文 1）。

两处都是 P1（61 / 63 分）：校验报告漏报且无任何迹象，「更干净」的 0 findings 不可复核。

## What Changes

- `engine.py:344`：被检文件解码 `utf-8` → `utf-8-sig`（剥 BOM）；`raw` 保持原字节，`bytes_fact` 的 bom / encoding 事实规则不受影响。
- `engine.py` 规则集载入路径：校验 `regex_line_scan` 规则的 `pattern` 是否自锚定（以 `^` 开头），未锚定记入现成的 `coverage_gaps` 机制——不静默、**不改 `match` 执行语义**（既有规则集可能依赖行首锚定，换 `search` 会放大命中面）。
- `SKILL.md` 原语表：`regex_line_scan` 行补锚定语义说明（pattern 须自锚定 `^` 才能命中行中位置，未锚定记 gap）。
- `tests/test_engine.py` 补三组回归：BOM 文件标题规则正常命中、未锚定 pattern 记 gap、自锚定 pattern 不记 gap。

## Capabilities

### New Capabilities

（无——本项目不设 specs，`AGENTS.md` §六.9；本 change 为 skill 引擎缺陷修复，无 spec 级行为。）

### Modified Capabilities

（无——同上。本 change 按契约在 `.openspec.yaml` 设 `skip_specs: true`：纯工具修复，零 spec delta。）

## Impact

- **代码**：`skills/and-article-validate/engine.py`（解码一行 + 载入期锚定校验）、`SKILL.md`（原语表一行）、`tests/test_engine.py`（新增回归用例）。
- **行为影响**：仅影响报告完整性（BOM 文件从假阴变正常命中；未锚定 pattern 从静默变 gap 可见），不改变任何既有命中语义。
- **缓存**：规则集缓存 key 含 `SKILL.md` 哈希，本 change 自动使缓存失效并重抽取，无需手工清理。
- **部署副本**：`.dsh/skills` 镜像与下游项目部署副本由 `and update` 再生；收口时末次内容提交后复跑 `check_skill_copy_sync`（F-92 教训）。
- **关联台账**：F-55、F-56（本 change 一条承载两条）；F-57（规则集复现性）暂缓不在本 change 范围。
