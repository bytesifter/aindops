# Design

## Context

host 端口（兼容矩阵第三端口）当前只有 `.opencode` / `.dsh` 两个 adapter；`docs/architecture/compatibility.md` 把 Claude Code / Codex 列为「下一候选」。Agent Skills 标准已于 2026-10-22 捐入 AAIF；原生加载 `SKILL.md` 的宿主无需命令面 / 副本。frontmatter `version` 是本仓行为契约的版本锚，但不在 AAIF 字段闭集内。

## Goals / Non-Goals

**Goals:**

- 把「原生加载宿主」与「需要 adapter 的宿主」分成两类，消除重复分发机制的误判。
- 记录 `version` 扩展字段的风险与回退（迁 `metadata.version`）。
- 外部锚与 AAIF 事实对齐（日期 / 组织 / 规范链接）。

**Non-Goals:**

- 不在本 change 实现 Claude Code / Codex 的接入（真正的 adapter 或原生接入是后续 change）。
- 不改 `check_skill_contracts` 的 frontmatter 字段校验（`version` 仍顶层，契约未变）。
- 不改 CLI 的 host 探测 / 分发实现。

## Decisions

### D1 原生加载宿主不造 adapter

adapter 的存在理由是「宿主需要命令面 / skill 副本 / 漂移检测」（`.opencode` / `.dsh`）。原生实现 Agent Skills 的宿主自己加载 `SKILL.md`，再复制一份 skill 副本只会漂移；`aind init` 对这类宿主只装规范指针 + 声明面（norms 送达 / 声明面仍是 AINDops 增量）。**备选**：仍按「下一候选 adapter」实现——重复机制、与标准演化对抗。

### D2 `version` 保留为扩展字段，回退路径写进规范

顶层 `version` 是本仓行为契约的版本锚（`AGENTS-skill.md` §五），迁入 `metadata.version` 会改动所有 skill 与 checker；当前跨宿主容忍度未逐家验证，保留顶层并记录风险与回退条件（宿主拒收 → 迁 `metadata.version` + 同步 checker）。**备选**：立即迁 `metadata.version`——改动面大且无宿主拒收实证。

### D3 外部锚按 AAIF 公告更新

日期改为 2026-10-22 捐赠；组织改为 Linux Foundation 旗下 AAIF；规范链接改 `agentskills.io/specification`（`skill.md/` 只是重定向域名，作为规范权威锚不稳定）。最佳实践链接保持 Claude 平台文档（它是实践指南，不是标准正文）。

## Risks / Trade-offs

- **原生宿主的能力差异**：原生加载只给 L1/L2/L3，没有命令面 / manifest 漂移检测；`aind init` 的声明面仍能记录安装状态，但「更新 / 漂移」语义弱于 adapter 宿主。本 change 只记录分类，不承诺能力等价。
- **`version` 扩展风险**：容忍度未验证；D2 的回退条件把风险显式化，避免下一轮重新争论。
- **链接稳定性**：`agentskills.io` 是 AAIF 域名；若后续改版，按 §六.6 事实纪律更新锚。
