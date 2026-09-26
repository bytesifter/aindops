## 1. 共享缓存模块 `skill_cache.py`（先测试后实现）

- [x] 1.1 新增 `skills/validate-article/tests/test_cache.py`，覆盖：同内容同 key / 规范内容变则 key 变 / `SKILL.md` 变则 key 变 / `ISA_VERSION` 变则 key 变 / `put`→`get` 往返命中 / 损坏条目判 MISS / skill 名解析（`--skill` 与目录名）；运行确认**失败**（尚未实现）
- [x] 1.2 实现 `skills/_shared/skill_cache.py`：`key`/`get`/`put` 子命令、`$XDG_CACHE_HOME ?? ~/.cache` + `/opencode/skill-cache/<skill>/`、原子写（`.tmp` + `os.replace`）、版本自动（`sha256(SKILL.md)` + 同目录 `engine.py` 的 `ISA_VERSION`）；运行测试确认**通过**

## 2. `SKILL.md` 集成

- [x] 2.1 改写 `skills/validate-article/SKILL.md` Step 1 的缓存段：由散文改为 `cache.py get <规范...>`（命中直接用其输出路径）与 `cache.py put <规范...> <tmp>`（未命中时）；验证：Step 1 指令可直接执行，不再要求 LLM 手工算 key

## 3. 部署

- [x] 3.1 修改 `skills/validate-article/sync.sh`：部署时 `cp skills/_shared/skill_cache.py` 为 `$DEST/cache.py`；执行同步并确认 `~/.config/opencode/skills/validate-article/cache.py` 存在且可运行

## 4. 验证

- [x] 4.1 端到端：以临时规范文件与临时 ruleset 运行 `cache.py put`（未命中→写入）→ `cache.py get`（命中→打印路径）→ 改动规范内容 → `get` 变 MISS；验证三条行为符合
- [x] 4.2 运行 `bash .githooks/check-spec-consistency.sh`，确认输出 `OK: 规范自一致性校验通过`
- [x] 4.3 运行 `openspec validate implement-validate-article-cache`，确认 change 通过校验
