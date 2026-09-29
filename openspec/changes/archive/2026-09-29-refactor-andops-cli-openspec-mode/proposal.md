# Proposal

## Why

AndOps CLI 当前把三类能力（AGENTS.md 指针、and-* command、skills 配置）耦合在一个 `and install/update` 里，且 command 与 skills 写入**个人全局** opencode 配置（`~/.config/opencode/commands/`、全局 `skills` 数组），导致三个问题：① 团队规范能力不随项目 git 走，新成员 clone 项目后 and-* skill/命令缺失，能力依赖各自机器手动配置；② 源仓库防护用 `assertNotSourceRepo` 在部署前整体 throw，在源仓库内 `and update` 时连只写全局的 command/skills 步骤也被误伤；③ 与 opencode 生态惯例（openspec 的 `openspec init/update` 把 skills/commands 部署进项目 `.opencode/`、随版本库走）不一致，AndOps 自己仓库的 `.opencode/` 也放着 openspec 的 skills/commands，却让 CLI 把 and-* 写到全局。本次按 openspec 模式重构部署目标与命令语义。

## What Changes

- **BREAKING** 命令改名：`and install` → `and init`（对齐 `openspec init` 语义），`and update` 保留。`and install` 不再提供。
- **BREAKING** 部署目标从全局改为项目级：`and init/update` 把 and-* command 与 and-* skills **拷贝副本**到目标项目 `.opencode/commands/` 与 `.opencode/skills/`（随 git 走、opencode 自动发现），不再写 `~/.config/opencode/commands/` 与全局 `skills` 数组。
- 源仓库防护改为「仅跳过 AGENTS.md 步骤」：目标目录与 AndOps 仓库根相同时，跳过 AGENTS.md 指针生成（源仓库已有权威 AGENTS.md，不生成指向自己的指针），and-* skills/commands 照常拷贝部署。
- skills 以**拷贝副本**方式部署（非符号链接），`and update` 幂等刷新覆盖旧副本。
- 移除「skills 数组配置校验/写后验证回滚」两套针对全局配置的机制（不再改全局配置）。
- 移除全局 commands 目录部署逻辑（`opencodeCommandsDir` 等）。

## Capabilities

### New Capabilities

无。

### Modified Capabilities

- `andops-cli`: 重写部署模型——命令名 `and install`→`and init`；部署位置从全局配置改为目标项目 `.opencode/`（command + skills 拷贝副本）；源仓库防护从「整体拒绝」改为「仅跳过 AGENTS.md」；移除全局 skills 数组配置与写后验证回滚 Requirement。

## Impact

- **代码**：`cli/src/index.ts`（命令分发、源仓库防护改语义）、`cli/src/opencode.ts`（deployCommands/configureSkills 改写为目标项目 `.opencode/`、新增 skills 拷贝、删除全局配置逻辑）、`cli/src/registry.ts`（skill 清单，不变）、`cli/templates/command.md`（沿用）、`cli/templates/AGENTS.md.template`（沿用）、`cli/dist/*`（重新构建）。
- **spec**：`openspec/specs/andops-cli/spec.md` 按 delta 重写对应 Requirement。
- **文档**：`cli/README.md` 使用说明更新（命令名、部署位置、源仓库场景行为）。
- **迁移**：已装环境的旧全局 command/skills 配置（`~/.config/opencode/commands/and-*.md`、全局 `skills` 数组）不再由 CLI 管理，本 change 不清理存量（由用户按需清理）；已装项目的 `.opencode/` 通过重跑 `and update` 补齐。
