# Spec Delta

## MODIFIED Requirements

### Requirement: CLI skill 注册清单与现行 skill 集合一致

CLI 的 skill 集合以 AndOps 仓库 `skills/` 目录为**单一权威**（该目录下**含 `SKILL.md`** 的 `and-*` 子目录集合即注册清单；`cli/src/registry.ts` 不再维护独立清单）。**仅有目录、缺 `SKILL.md` 的 `and-*` 目录 SHALL NOT 视为 skill**（如改名 / 退役后仅余被忽略产物的空壳目录），SHALL NOT 进入注册清单。CLI SHALL 按该目录集合派生 command 与 skills 副本：`and init`/`and update` SHALL 只按该目录生成 opencode command 文件，SHALL NOT 依赖任何独立维护的 skill 清单。新增 skill SHALL 只需在 `skills/` 下建立含 `SKILL.md` 的 `and-*` 目录；退役 skill 从 `skills/` 移除后，`and update` 的反向清理 SHALL 移除目标项目对应的 command 文件与 skill 副本（见「and update 幂等更新」）。已退役 skill（`and-worktree-governance` / `and-worktree-analyze` / `and-worktree-cleanup` / `and-worktree-solidify`）SHALL NOT 出现在该集合中。

#### Scenario: registry 生成现行 skill 命令

- **WHEN** 执行 `and update` 且 AndOps 仓库 `skills/` 含 `and-env-tidy`
- **THEN** 目标项目 `.opencode/commands/` SHALL 生成 `and-env-tidy.md` 命令文件

#### Scenario: registry 不生成已退役 skill 命令

- **WHEN** 执行 `and update` 且 `skills/` 不含已退役 skill `and-worktree-governance` / `and-worktree-analyze` / `and-worktree-cleanup` / `and-worktree-solidify`
- **THEN** 目标项目 `.opencode/commands/` SHALL NOT 生成对应的 `and-worktree-*.md` 命令文件

#### Scenario: and- 目录缺 SKILL.md 不视为 skill

- **WHEN** AndOps 仓库 `skills/` 下存在名为 `and-foo/` 的目录但不含 `SKILL.md`（如改名后仅余 `__pycache__` 的空壳）
- **THEN** CLI SHALL NOT 将该目录视为 skill：SHALL NOT 生成 `and-foo.md` command、SHALL NOT 拷贝 `.opencode/skills/and-foo/` 副本、SHALL NOT 将其写入部署清单

#### Scenario: 缺 SKILL.md 的 and- 目录由 update 反向清理

- **WHEN** 目标项目 `.opencode/skills/and-foo/` 与 `.opencode/commands/and-foo.md` 存在，而 AndOps 仓库 `skills/and-foo/` 不含 `SKILL.md`
- **THEN** `and update` 的反向清理 SHALL 移除目标项目的 `and-foo.md` 与 `and-foo/` 副本（含其中被忽略文件）并回收遗留空目录
