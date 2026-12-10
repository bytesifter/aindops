# Proposal

## Why

文章校验的规则集不可复现（F-57）：缓存 key 只含抽取输入 + `SKILL.md` 哈希 + `ISA_VERSION`，不含抽出的规则集本身；同一规范在另一台机器 / 缓存未命中时可由 LLM 抽出不同规则，报告却不记所用规则集，跨机复查无法对齐首轮 findings。根因有二：

1. **缓存条目不可区分**：同一输入 key 只有一份 `<key>.json`，第二次抽取直接覆盖第一次，差异不可见；
2. **报告无溯源**：`engine.py` 输出只有 `schema_version`，`source_hash` 字段从未校验 / 输出，报告不记规则集哈希。
3. 下游 `engine.py:12` 声明的 `source_hash` 字段形同虚设。

## What Changes

- `skill_cache.py`（共享 + skill 副本 `cache.py`）：
  - 增 `ruleset_hash(data)` 与版本化条目 `<source-key>-<ruleset-hash>.json`；
  - `put` 同时写版本化副本与 latest 指针（同源不同抽取不再互相覆盖）；
  - `get` 支持 `expected_hash`：先查版本化副本、再回退 latest，哈希不符按未命中；CLI 增 `--ruleset-hash`。
- `engine.py`：读规则集字节并输出 `source_hash`（来自规则集）与 `ruleset_hash`（sha256 of bytes），供报告对拍。
- `SKILL.md`：缓存 / 溯源义务句更新（版本化条目、`source_hash` / `ruleset_hash`、复跑按哈希命中）；报告头 [必须] 记两哈希。
- 测试：`tests/test_cache.py` 增「两份规则集保留且可按哈希取回」「哈希不符回退未命中」；既有 33 项保持绿。

## Capabilities

### New Capabilities

（无——`.openspec.yaml` 声明 `skip_specs: true`；skill 私有脚本与文本修订，依据根 `AGENTS.md` §六.9「openspec 不设 specs」。）

### Modified Capabilities

（无——同上，skill 对外行为不变，只增溯源字段与缓存副本。）

## Impact

- `skills/_shared/skill_cache.py`、`skills/aind-article-validate/cache.py`、`engine.py`、`SKILL.md`、`tests/test_cache.py`。
- 缓存目录多出 `<key>-<hash>.json` 副本；旧 `<key>.json` 仍作 latest 指针，向后兼容。
- 无 norms / docs 改动；无下游迁移。

## 触碰路径

```text
skills/_shared/skill_cache.py
skills/aind-article-validate/cache.py
skills/aind-article-validate/engine.py
skills/aind-article-validate/SKILL.md
skills/aind-article-validate/tests/test_cache.py
```
