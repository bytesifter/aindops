# Tasks

## 1. registry 收敛为 skills/ 目录单一权威

- [x] 1.1 修改 `cli/src/opencode.ts` 的 `deployCommands`：清单从 `SKILLS` 数组改为读取 AndOps 仓库 `skills/` 目录下的 `and-*` 子目录名；description 从各 `SKILL.md` frontmatter 读取（无 description 时回退空串）；无 SKILL.md 的目录（如 `_shared/`）不生成 command。验证：`cd cli && npm run build` 通过
- [x] 1.2 删除 `cli/src/registry.ts` 的 `SKILLS` 数组与 `SkillEntry` 接口（保留文件，注释说明"skill 集合单一权威在仓库 `skills/` 目录"），并确认 `opencode.ts` 不再 import registry。验证：`npm run build` 通过且 `git grep "from \"./registry"` 无结果

## 2. update 反向清理（prune）

- [x] 2.1 在 `cli/src/opencode.ts` 新增 prune 逻辑（并入 `deploy`，仅 `mode === "update"` 时执行）：对比目标 `.opencode/commands/` 中 `and-*.md` 与源 skill 清单，删除不在清单的文件；对比目标 `.opencode/skills/` 中 `and-*/` 目录与源清单，删除不在清单的目录；`_shared/` 源无则删。仅作用于 `and-` 前缀，其余一律跳过。验证：`npm run build` 通过
- [x] 2.2 清理写操作纳入现有确认门禁：无 `--yes` 时列出将删项请求确认，未确认不删；`--yes` 直接执行。验证：`npm run build` 通过
- [x] 2.3 清理结果逐项报告（`✓ 已清理 and-<id>` 风格），与现有 command/skills 报告一致。验证：`npm run build` 通过

## 3. 文档更新

- [x] 3.1 更新 `cli/README.md` 注意区：`and update` 说明改为"同步到源的最新状态（含清理已退役 and-* 项）"；新增 `and-` 前缀为 AndOps 保留命名空间的说明。验证：README 文本与行为一致

## 4. 集成验证

- [x] 4.1 在临时目标目录跑 `and update --yes --repo <本仓库>`：确认现行 skill 的 command 全部生成、`_shared/` 不生成 command、无清理项时报无删除。验证：临时目录 `.opencode/commands/` 与 `.opencode/skills/` 与源清单一致
- [x] 4.2 模拟退役残留：在临时目标 `.opencode/commands/` 与 `.opencode/skills/` 手工放置 `and-worktree-analyze.md` / `and-worktree-analyze/`，跑 `and update --yes`，确认被删除；再放置用户自建 `my-tool/` 与 `opsx-*.md`，确认保留。验证：清理后仅退役项消失、命名空间外文件原样
- [x] 4.3 在源仓库自身执行 `and update --yes`，确认源 `.opencode/` 收敛无残留（现有 6 个 skill 命令生成、无旧三项）。验证：`git status` 仅预期变更
