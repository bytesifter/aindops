# Proposal

## Why

团队规范中心（现 myagents.md，规划更名为 AndOps——AI Native for DevOps）的 skill/规范分发完全靠手工：skill 靠 opencode `skills` 数组指向仓库（已配），但命令触发（`/and-xxx`）在 V2 无 slash 支持（官方 not_planned）、AGENTS.md 规范入口需要手工拷入项目、团队每台机器要重复配置。需要一个**可重复的自举安装器**——参考 openspec 的 `init`/`update` 模式，提供独立 CLI，一条命令把 skill 命令、AGENTS.md 规范入口、skills 配置部署到目标环境，并幂等更新。

## What Changes

- 新增独立 CLI 包 **`@andops/cli`**（Node/TS + npm 分发，bin `and`，参考 openspec 的 init/update 模式）
- **`and install <target-project>`**：部署到目标环境
  - 拷贝 `AGENTS.md` → `<target>/AGENTS.md`（团队规范入口装进项目）
  - 生成并部署 opencode command → `~/.config/opencode/commands/and-*.md`（解决 V2 slash 未实现；command 内容加载对应 skill 执行）
  - 配置/校验 opencode `skills` 数组指向 AndOps 仓库 `skills/`
- **`and update`**：幂等更新——重新拷贝 AGENTS.md、重新部署 command、校验 skills 配置
- 当前仅支持 opencode 目标；**预留多 agent 扩展接口**（未来像 openspec `--tools` 支持 Claude Code / Codex 等）
- skill 触发链路：`/and-<skill>` → command → 加载对应 skill → 按 skill 流程执行

## Capabilities

### New Capabilities

- `andops-cli`: AndOps 自举安装器 CLI 的行为契约——`and install`/`and update` 命令、AGENTS.md 拷贝、opencode command 部署、skills 数组配置校验、多 agent 扩展预留

### Modified Capabilities

<!-- 无：不改现有 skill 行为契约 -->

## Impact

- 新增目录：`cli/`（npm 包骨架：package.json、src/、bin/）
- 新增：`cli/templates/`（AGENTS.md 拷贝源、command 模板 `and-*.md`）
- 新增契约：`openspec/specs/andops-cli/spec.md`
- 不改现有 skill 本体（`skills/`）；skill 统一命名 `and-xxx` 属后续独立 change
- 仓库外：安装后写 `~/.config/opencode/commands/` 与目标项目 `AGENTS.md`
- 技术栈：Node/TS（参考 openspec），npm 分发
