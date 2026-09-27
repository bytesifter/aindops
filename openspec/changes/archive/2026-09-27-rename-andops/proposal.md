# Proposal

## Why

团队规范中心当前以 `myagents.md` 命名，已无法承载其定位：项目已从"agent 规范文档仓库"扩展为 AI Native DevOps 的规范 + skill + 自举安装器（and CLI）平台。需要更名为 **AndOps**（AI Native for DevOps 缩写 A·N·D），让品牌与实际定位一致。

## What Changes

- 仓库 README 标题与描述：`MyAgents.md — 团队规范中心` → `AndOps — AI Native for DevOps`
- `docs/process-vision.md` 与相关文档中的项目自称（myagents.md）更新为 AndOps
- 仓库内文档/注释中的 `myagents.md` 引用更新（README、docs、change 文档中涉及当前项目自称的部分）
- 项目根 AGENTS.md 标题/自称更新（若含项目名）
- **不改**：本地目录名、git 远端仓库名（`bytesifter/myagents.md.git`）——目录/远端改名属环境操作，独立处理（见 design）
- **不改**：历史 change 文档中的 myagents.md 引用（保留历史真实）

## Capabilities

<!-- skip_specs: true —— 纯品牌/文档改名，不改任何 skill 行为契约 -->

### New Capabilities

<!-- 无 -->

### Modified Capabilities

<!-- 无：不改变任何 skill 行为契约 -->

## Impact

- 修改：`README.md`、`docs/process-vision.md`、根 `AGENTS.md`（如含自称）、其他含"myagents.md 仓库"自称的当前文档
- 不修改：`openspec/` 下历史 change、`skills/` 行为内容、主 spec
- 仓库外（不落 change，README 或 design 说明）：目录 `D:/code/myagents.md` 与远端 `myagents.md.git` 的改名由用户手动处理
- 团队引用方：其他项目 `AGENTS.md` 若指向 `D:/code/myagents.md/AGENTS.md`，目录改名后需同步——README 迁移说明中提示
