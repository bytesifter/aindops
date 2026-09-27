# Tasks

## 1. validate-article 缓存迁移

- [x] 1.1 复制 `skills/_shared/skill_cache.py` 为 `skills/validate-article/cache.py`；验证：文件存在且内容与 `_shared/skill_cache.py` 一致（字节对比）
- [x] 1.2 保留 `skills/_shared/skill_cache.py` 不动；验证：`tests/test_cache.py` 第 13 行 `import skill_cache` 仍可解析（运行 `python3 tests/test_cache.py` 通过或确认 sys.path 指向的 `_shared` 存在）

## 2. worktree-manage slash 触发

- [x] 2.1 在 `skills/worktree-manage/SKILL.md` frontmatter 加 `slash: true`；验证：frontmatter 合法（opencode 解析不报错），description 不变

## 3. 删除 sync.sh

- [x] 3.1 删除 `skills/validate-article/sync.sh`；验证：文件不存在，且 `skills/validate-article/` 下 SKILL.md 引用的 `cache.py` 存在（不因删脚本断链）
- [x] 3.2 删除 `skills/audit-norms/sync.sh`、`skills/audit-design-system/sync.sh`、`skills/audit-implementation/sync.sh`、`skills/audit-openspec/sync.sh`；验证：4 个文件均不存在，各 skill 的 SKILL.md 无 `sync.sh` 引用

## 4. 配置 opencode skills 源（仓库外）

- [x] 4.1 在 `~/.config/opencode/opencode.json` 顶层加 `"skills": ["D:/code/myagents.md/skills"]`；验证：JSON 合法（可解析），字段存在
- [x] 4.2 确认仓库 `skills/` 下各 skill 子目录（audit-*、validate-article、worktree-manage）均有 SKILL.md，`_shared/` 无 SKILL.md；验证：opencode 下一模型步骤可发现各 skill（无重启），`_shared` 不产生 skill ID

## 5. 集成验证

- [x] 5.1 端到端确认：opencode 从 `skills` 数组源发现全部 6 个 skill（含新 worktree-manage），`/` 目录可见 worktree-manage（slash: true 生效），validate-article 运行时 `cache.py` 可用；验证：在新会话中 skill 列表含全部 6 个、`/worktree-manage` 可触发
