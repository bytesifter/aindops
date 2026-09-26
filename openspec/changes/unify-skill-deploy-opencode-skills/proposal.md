# Proposal

## Why

团队规范中心的 skill 部署方式过度重复：5 个 skill 各带一个几乎相同的 `sync.sh`（复制到 `~/.config/opencode/skills/<名>`），维护成本高、新增 skill 容易漏写、且 opencode 原生支持直接以 `skills` 数组把仓库 `skills/` 目录注册为 skill 源（零复制、改源码即生效）。同时 worktree-manage 是高使用频次 skill，需要能通过 `/` 直接触发。本次统一为 opencode 原生部署机制，去掉手工 sync.sh。

## What Changes

- **删除 5 个 `skills/*/sync.sh`**：audit-norms、audit-design-system、audit-implementation、audit-openspec、validate-article（部署职责移交给 opencode `skills` 数组）
- **迁移 validate-article 共享缓存**：将 `skills/_shared/skill_cache.py` 复制为 `skills/validate-article/cache.py`（原 sync.sh 部署时才做此拷贝；改为源码自带），`_shared/skill_cache.py` **保留**（`tests/test_cache.py` 仍 `import skill_cache`）
- **worktree-manage 加 `slash: true`**：SKILL.md frontmatter 声明，使其出现在 `/` 交互命令目录，可斜杠直接触发
- **配置 opencode skill 源**：在 `~/.config/opencode/opencode.json` 全局配置加 `"skills": ["D:/code/myagents.md/skills"]`，opencode 直接扫描仓库 skills 目录（各子目录含 SKILL.md，自动发现；`_shared/` 无 SKILL.md 自动忽略）

## Capabilities

<!-- skip_specs: true —— 纯工具化/部署重构，不改任何 skill 行为契约。
     validate-article cache.py 为内部实现来源变化（_shared → 自带），运行行为不变；
     worktree-manage slash 为前端触发入口，不改变其行为契约（见 openspec/specs/worktree-manage）。 -->

### New Capabilities

<!-- 无 -->

### Modified Capabilities

<!-- 无：不改变任何既有 skill 的行为契约 -->

## Impact

- 删除：`skills/{audit-norms,audit-design-system,audit-implementation,audit-openspec,validate-article}/sync.sh`（5 个）
- 新增：`skills/validate-article/cache.py`（自 `_shared/skill_cache.py` 复制）
- 修改：`skills/worktree-manage/SKILL.md`（frontmatter 加 `slash: true`）
- 配置（仓库外）：`~/.config/opencode/opencode.json` 加 `skills` 数组
- 保留：`skills/_shared/skill_cache.py`（validate-article 测试依赖）
- 不受影响：各 skill 的 SKILL.md 行为内容、engine.py、references/、sources.yaml
