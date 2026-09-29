# Proposal

## Why

AndOps 仓库根目录散落 15 个 `AGENTS-*.md` + `agents-defaults.yaml`，与 `AGENTS.md`（路由表）、README、cli/、skills/、docs/、openspec/ 混杂，结构不清晰。规范正文应从根目录收拢到独立子目录，根目录只保留 `AGENTS.md`（opencode 发现机制 + skill 规范定位的唯一入口，必须留根）。

## What Changes

- 新建 `norms/` 目录，将根目录的 `AGENTS-*.md`（15 个）与 `agents-defaults.yaml` 移入
- 根 `AGENTS.md` 路由表更新：`./AGENTS-x.md` → `./norms/AGENTS-x.md`，`./agents-defaults.yaml` → `./norms/agents-defaults.yaml`
- 15 个规范文件内部交叉引用更新：`./AGENTS-y.md` → `./norms/AGENTS-y.md`（§六.4 相对路径引用格式）
- 根目录只保留 `AGENTS.md`（路由表 + 唯一入口）
- **不改**：skill 逻辑（已验证全部以项目根 AGENTS.md 为唯一入口，不写死规范文件名/路径）；cli 模板 AGENTS.md.template（仍指向根 AGENTS.md）；历史 change 中的路径引用

## Capabilities

<!-- skip_specs: true —— 纯目录重构，移动规范文件 + 更新引用，不改任何 skill 行为契约（skill 以 AGENTS.md 为入口，与规范文件位置解耦） -->

### New Capabilities

<!-- 无 -->

### Modified Capabilities

<!-- 无：不改变任何 skill 行为契约 -->

## Impact

- 移动：15 个 `AGENTS-*.md` + `agents-defaults.yaml` → `norms/`
- 修改：根 `AGENTS.md` 路由表与各规范内部交叉引用路径
- 不修改：skill 逻辑、cli、docs、openspec spec
- 外部影响：其他项目若直接引用 `D:/code/myagents.md/AGENTS-*.md`（而非经 AGENTS.md 路由表）会失效——正常用法应经 AGENTS.md 入口，README/迁移说明提示
