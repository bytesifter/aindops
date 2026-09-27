# Tasks

## 1. 清理

- [x] 1.1 删除 `skills/and-worktree-manage/SKILL.md` frontmatter 的 `slash: true` 行；验证：frontmatter 其余字段（name/description/metadata）不变，删除后 YAML 仍合法

## 2. 验证

- [x] 2.1 grep 确认 `skills/and-worktree-manage/SKILL.md` 无 `slash` 残留，且 6 个 skill（and-*）frontmatter 均无 `slash: true`；验证：grep 六个 SKILL.md 无 slash 标记
- [x] 2.2 `openspec validate --all` 通过（skip_specs 不建 spec）；验证：validate 全绿
- [x] 2.3 归档本 change：`openspec archive` 后 `openspec validate --all` 通过；验证：validate 全绿
