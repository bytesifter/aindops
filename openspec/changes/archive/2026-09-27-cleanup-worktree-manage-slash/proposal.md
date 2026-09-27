# Proposal

## Why

`skills/and-worktree-manage/SKILL.md` 的 frontmatter 含 `slash: true`，意图是让 skill 出现在 opencode `/` 交互命令目录。但经核实，opencode V2（当前 v2.0.18）的 skill slash 触发**官方明确 not_planned**（issue #51427：slash frontmatter 未实现且决定不做），`slash: true` 在 V2 下被忽略、无任何效果。该标记是 unify-skill-deploy-opencode-skills change 时引入的死标记，且造成 6 个 skill 中仅此一个带 slash（不一致、误导读者以为 `/and-worktree-manage` 靠它触发——实际靠 andops-cli 部署的 command 触发）。需要清理。

## What Changes

- 删除 `skills/and-worktree-manage/SKILL.md` frontmatter 的 `slash: true` 行
- 不改其他内容（name/description/metadata 保持）
- 效果：6 个 skill frontmatter 统一（均无 slash 标记），不再有误导性死标记

## Capabilities

<!-- skip_specs: true —— 纯配置清理，删一行无效 frontmatter，不改任何 skill 行为契约 -->

### New Capabilities

<!-- 无 -->

### Modified Capabilities

<!-- 无：不改变 and-worktree-manage 的行为契约（slash 在 V2 无效果，删除不改变任何运行行为） -->

## Impact

- 修改：`skills/and-worktree-manage/SKILL.md`（删除 1 行 frontmatter）
- 不修改：skill 行为内容、其他 skill、openspec spec、CLI
- 无运行时影响：`/and-worktree-manage` 触发由 command（andops-cli 部署）承载，与 slash 标记无关
