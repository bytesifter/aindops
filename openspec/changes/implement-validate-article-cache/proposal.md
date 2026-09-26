## Why

`validate-article` 的 JIT 缓存目前**只是 SKILL.md 里的一段散文约定**：算 key、查命中、写缓存全靠 LLM 每次照做，无代码强制，容易漏。需把它落成真代码；且下一个 JIT skill 即将开发，缓存实现应抽成**可复用的共享模块**，避免每 skill 复制一份、各自漂移。

## What Changes

- 新增 `skills/_shared/skill_cache.py`：**skill 无关**的通用缓存模块（唯一权威），提供 `key` / `get` / `put` 子命令。
- 新增 `skills/validate-article/tests/test_cache.py`：覆盖 key 稳定性与敏感性、命中/未命中、原子写、损坏容错。
- 修改 `skills/validate-article/SKILL.md` Step 1：缓存部分从散文改为调用 `cache.py get/put`。
- 修改 `skills/validate-article/sync.sh`：部署时把 `_shared/skill_cache.py` 拷贝为该 skill 目录下的 `cache.py`（部署产物自包含）。
- 缓存根：`$XDG_CACHE_HOME ?? ~/.cache` + `/opencode/skill-cache/<skill>/`，按 skill 分子目录，供后续 JIT skill 直接复用。
- `cache_key = sha256(各适用规范文件内容 + extractor_version + isa_version)`；版本来源**自动**（`extractor_version = sha256(SKILL.md)`，`isa_version = 同目录 engine.py 的 ISA_VERSION`）。
- 纯**实现补全**：行为契约（"按 hash 缓存、规范未变跳过抽取"）已在 `refactor-validate-article-norm-driven` 的 spec delta 声明 → 本变更 `skip_specs: true`。

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

（无——实现补全，行为契约不变；按 `AGENTS.md` §六.9 设 `skip_specs: true`）

## Impact

- 新增：`skills/_shared/skill_cache.py`、`skills/validate-article/tests/test_cache.py`
- 修改：`skills/validate-article/SKILL.md`、`skills/validate-article/sync.sh`
- 部署产物：`~/.config/opencode/skills/validate-article/cache.py`（由 sync 生成）
- 运行时缓存：`~/.cache/opencode/skill-cache/validate-article/<key>.json`
- 不修改主 spec、不修改 `.githooks`
- 依赖：`refactor-validate-article-norm-driven` 的 spec delta（缓存行为契约）需在其归档后进入主 spec
