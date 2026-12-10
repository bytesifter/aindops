# Proposal

## Why

host 端口策略与生态事实脱节（D-30）：

1. `docs/architecture/compatibility.md` §3.2 / §4 把「Claude Code / Codex / 其他宿主」标为 adapter 的**下一候选**，但 Agent Skills 已成跨宿主事实标准（2026-10-22 由 Anthropic 捐入 Linux Foundation 旗下 AAIF，70+ 平台集成）；原生加载 `SKILL.md` 的宿主不需要 adapter，按现文评估会重复造分发机制。
2. frontmatter 兼容：AAIF 规范字段集 = `name` / `description` / `license` / `compatibility` / `metadata`，**不含 `version`**；本仓 `AGENTS-skill.md` 把 `version` 定为行为契约唯一版本锚，跨宿主容忍度未验证，规范未记录该扩展字段的风险与回退路径。
3. 外部锚：`AGENTS-skill.md` 仍写「2025-12-18 起为跨平台开放标准」，且规范链接用 `skill.md/`（重定向域名），未按 2026-10-22 AAIF 公告更新。

## What Changes

- `compatibility.md` §3.2：区分两类宿主——**adapter 宿主**（需要命令面 / skill 副本：`.opencode` / `.dsh`）与**原生加载宿主**（实现 Agent Skills 标准、原生读 `SKILL.md`：Claude Code / Codex 等）。原生宿主 `aind init` 只装规范指针 + 声明面，不复制 skill、不建命令面。
- `compatibility.md` §4 矩阵「宿主」行同步（下一候选列改为「原生加载 SKILL.md；其他 adapter」，现状列「已裁定：原生宿主不造 adapter」）。
- `AGENTS-skill.md` §一：
  - 标准事实更新为「2025-10 发布；2026-10-22 捐入 AAIF，成跨宿主事实标准」；
  - 官方规范链接改 `https://agentskills.io/specification`（`skill.md/` 为重定向域名）；
  - 新增 frontmatter 兼容裁决：顶层 `version` 为扩展字段，保留为版本锚；若宿主拒收，迁入 `metadata.version` 并同步 checker（复议触发点 = 新接入宿主报拒收）。
- 两文件页脚刷新。

## Capabilities

### New Capabilities

（无——`.openspec.yaml` 声明 `skip_specs: true`；文档与规范事实修订，依据根 `AGENTS.md` §六.9「openspec 不设 specs」。）

### Modified Capabilities

（无——同上，无系统行为变化；adapter 实现未动。）

## Impact

- `docs/architecture/compatibility.md`、`norms/core/AGENTS-skill.md` §一。
- 无 CLI / skill / 部署实现改动；下游项目迁移策略不变（原生宿主只装指针 + 声明面，待实际接入时按此裁决实施）。

## 触碰路径

```text
docs/architecture/compatibility.md
norms/core/AGENTS-skill.md
```
