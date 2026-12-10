# Design

## Context

`skill_cache.py` 是共享模块，`skills/aind-article-validate/cache.py` 是它的 skill 内副本（当前逐字节相同）。缓存布局：`~/.cache/opencode/skill-cache/<skill>/<source-key>.json`。`engine.py` 从规则集文件读入、输出 findings；规则集 schema 声明 `source_hash` 但引擎只透传 `schema_version`。

## Goals / Non-Goals

**Goals:**

- 同源不同抽取的规则集各留一份，报告可写明用了哪份。
- `engine.py` 输出 `source_hash` / `ruleset_hash`，报告头可对拍。
- `cache.py get --ruleset-hash <h>` 可取回指定版本（复跑对拍）。
- 旧 `<key>.json` 仍是 latest，老流程不破。

**Non-Goals:**

- 不让 LLM 抽取变确定性（本 change 只保证「差异可见、可复跑」，不保证两次抽取相同）。
- 不改 `compute_key` 的既有输入面（抽取前无法知道规则集哈希，key 保持 source key 无环）。
- 不做规则集规范化（raw bytes 哈希；空白差异会算不同版本，属可接受代价）。

## Decisions

### D1 lookup key 保持 source key，版本化哈希只作条目身份

抽取前不知道规则集，若把 ruleset hash 并入 lookup key 会形成「先有鸡还是先有蛋」的循环。保持 `compute_key` 为 source key 用于定位「这一组输入的最新条目」，另用 `ruleset_hash` 作为版本化副本身份与报告溯源。**备选**：两级索引（source key → hash 列表）——需额外索引文件与并发写，收益与版本化文件名相同，放弃。

### D2 `put` 双写：版本化副本 + latest 指针

`put` 同时写 `<key>-<hash>.json`（保留）与 `<key>.json`（latest）。旧流程 `get` 无 hash 时读 latest，行为不变；新流程给 `--ruleset-hash` 时先读版本化副本，可回取历史抽取。**备选**：只写版本化副本 + 索引——老流程要改，破坏兼容。

### D3 engine 哈希取 raw bytes

`ruleset_hash = sha256(读取的规则集文件字节)`。选 raw 而非 canonical JSON：实现简单、与缓存条目字节一致；代价是空白 / 键序变化也算新版本（对「溯源」而言是保守正确）。`source_hash` 来自规则集字段，缺失输出 `null`，不阻断。

### D4 共享与 skill 副本逐字节一致

`skills/_shared/skill_cache.py` 与 `skills/aind-article-validate/cache.py` 必须同内容；改共享后 `Copy-Item` 到 skill 并 `git diff --no-index` 校验 0 差异（与 `.dsh` 镜像同款纪律）。

## Risks / Trade-offs

- **缓存体积**：每次新抽取多一份副本；条目为 JSON 文本，单份 KB 级，可接受。需要清理时按目录年龄手工删（本 change 不加自动清理）。
- **报告新增字段**：下游报告模板未声明这两个字段，旧报告不追溯；本 change 只约束新报告。
- **source_hash 语义未校验**：引擎只透传，不验证其是否等于 source key；SKILL 义务句要求抽取时写入，机械校验留待后续（避免本 change 波及 ruleset schema）。
