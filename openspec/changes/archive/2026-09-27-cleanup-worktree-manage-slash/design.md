# Design

## Context

本 change 删除 `skills/and-worktree-manage/SKILL.md` 的 `slash: true` 死标记。动机见 proposal.md - Why。核心事实（已核实）：opencode V2（v2.0.18）skill slash 触发官方 not_planned（issue #51427，closed + not_planned），`slash: true` 被忽略无效果；`/and-worktree-manage` 的实际触发由 andops-cli 部署的 command（`~/.config/opencode/commands/and-worktree-manage.md`）承载。

## Goals / Non-Goals

**Goals:**
- 删除无效 frontmatter，消除误导
- 6 个 skill frontmatter 统一

**Non-Goals:**
- 不改 skill 行为、不改 command 触发机制（那是 andops-cli 的职责）
- 不处理 and-validate-article 账目（非本 worktree 责任）

## Decisions

### D1 删除而非保留

**决策**：直接删除 `slash: true` 行。

**理由**：官方 not_planned（决定不做，非推迟），"将来生效"的可能性为零；保留只有误导价值（让读者以为 `/and-worktree-manage` 靠它触发）。删除后 6 个 skill frontmatter 统一，无残留死标记。

**备选**：保留并加注释说明"未来 V2 若实现则生效"——官方已明确不做，注释也是误导，否决。

### D2 不改触发机制

**决策**：本 change 只删标记，不动 command 触发链路。

**理由**：`/and-worktree-manage` 已由 andops-cli 部署的 command 正常触发（官方 commands 机制，V2 支持），与 slash 标记无关；删除标记不影响任何运行行为。

## Risks / Trade-offs

- [未来 V2 意外实现 slash] → 概率为零（not_planned），即便发生，skill 未带 slash 也不破坏 command 触发（两机制独立）
- [其他 5 个 skill 是否也该加/删 slash] → 本 change 只清理已有死标记；统一为"均无 slash"是目标状态

## Migration Plan

1. apply：删除 `skills/and-worktree-manage/SKILL.md` 的 `slash: true` 行
2. 验证：frontmatter 合法、grep 无 slash 残留、6 个 skill frontmatter 均无 slash
3. 回滚：git 历史可恢复该行

## Open Questions

无。
