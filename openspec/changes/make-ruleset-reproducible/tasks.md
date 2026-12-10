# Tasks

## 1. 缓存版本化与哈希（F-57）

- [x] 1.1 编写测试：`tests/test_cache.py` 增「同源两份规则集各留副本且按哈希取回」「expected_hash 不符按未命中」
- [x] 1.2 实现：`skill_cache.py` 增 `ruleset_hash` / `versioned_entry_path`；`put` 双写；`get` 支持 `expected_hash`；CLI 增 `--ruleset-hash`
- [x] 1.3 实现：`skills/aind-article-validate/cache.py` 与共享模块逐字节同步（diff 0）

## 2. 报告溯源

- [x] 2.1 实现：`engine.py` 输出 `source_hash` / `ruleset_hash`（sha256 of ruleset bytes）
- [x] 2.2 实现：`SKILL.md` 缓存与报告义务句更新（版本化条目、两哈希、按哈希复跑）
- [x] 2.3 手工验证：`engine.py --format json` 输出含 `source_hash` / `ruleset_hash`

## 3. 回归与文档影响

- [x] 3.1 回归：`pytest skills/aind-article-validate/tests/test_cache.py test_engine.py` 33 项全绿
- [x] 3.2 文档影响分析：改动在 `skills/_shared/` 与 `skills/aind-article-validate/`；`docs/` 无对应文档；无 norms 改动
