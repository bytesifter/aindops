# Design

## Context

`add-openspec-boundary-norms` 在 `AGENTS-openspec.md` 新增 §一 后，原 §二（Skill 协作规范，含归档钩子表）顺延为 §三。本 change 修正 `skills/` 与 `.opencode/skills/` 中指向旧 §二 的 3 处引用。引用指向的「归档钩子表」目标即现在的 §三。详见 `proposal.md - Why`。

## Goals / Non-Goals

**Goals:**
- `skills/` 与 `.opencode/skills/` 的 `and-worktree-governance/references/` 下 3 处 `AGENTS-openspec.md §二` → `§三`
- 保持 skill 行为标准不变（纯编号修正）

**Non-Goals:**
- 不改 `norms/` 规范正文（`add-openspec-boundary-norms` 已处理）
- 不改 `openspec/specs/` 行为契约（skill 行为无变化）
- 不追溯 `archive/` 历史产物与 `dev-notes/governance/` 历史报告（历史证据不回改）

## Decisions

### D1：只改 references 内的章节号引用，不动行为标准正文

**选择**：将 `governance-standards.md`（§54、§56 两处）与 `report-template.md`（§30 一处）中的 `AGENTS-openspec.md §二` 全部改为 `§三`；同步 `.opencode/skills/` 副本。

**理由**：这些引用指向「归档钩子表」，顺延后目标为 §三；行为标准语义未变，仅编号对齐。§六.7 主题单一权威——归档钩子表正文仍在 `AGENTS-openspec.md` §三，skill 侧只是引用，不复制正文。

### D2：同步 `.opencode/skills/` 部署副本

**选择**：对 `.opencode/skills/and-worktree-governance/references/` 下相同两个文件做同样的编号修正。

**理由**：`.opencode/skills/` 是部署副本（`and init` 分发用），引用失效会随分发带到项目；同步修正保证一致性。

## Risks / Trade-offs

- [其他文件仍引用旧编号] → 实施时全局 grep `AGENTS-openspec.md` § 引用确认无遗漏（archive 与历史报告除外）。
- [顺延编号与引用修正跨两个 change 存在窗口期] → `add-openspec-boundary-norms` 与 `fix-openspec-section-refs` 同批合入 master，窗口期不产生运行引用。

## Migration Plan

纯引用编号修正，无代码部署。改 4 个文件（2 源 + 2 副本）；不涉及回滚逻辑（git 可 revert）。

## Open Questions

无。
