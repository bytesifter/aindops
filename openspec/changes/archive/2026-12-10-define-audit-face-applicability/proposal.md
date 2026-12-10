# Proposal

## Why

内容面审计的「不适用（N/A）」没有判据：准出侧曾把「`docs/` 仅为参照系」判为 N/A，并援引他条（F-14）先例作为豁免理由（F-42），而准入侧复核为「适用·不通过」。`gate-rubric.md` 只为 `code` 面立了「不适用（无 audit 面）」口径，其余各面没有适用性判据，审计义务可被静默豁免。

## What Changes

- **三态适用性判据**（`aind-design-audit/references/audit-standards.md` §适用范围）：
  - `适用`——被审计的设计文档层存在且本轮被触及；
  - `不适用`——**仅**「该设计文档层不存在（声明缺位）」可判，[必须] 引缺位依据；
  - `未命中`——该层存在但本轮 diff 未触碰，记 `skip` 并注明，[禁止] 记为 N/A。
- **豁免原则**（而非单例禁令）：豁免依据 [必须] 落本面判据；[禁止] 跨条援引他项先例作为豁免理由。
- **报告口径**（`aind-design-audit/SKILL.md`）：报告 [必须] 落「适用性结论」行（三态 + 判据依据），供准出 / 准入报告转录。
- **非目标**：不扩内容面路由闭集（`aind-implementation-audit` / `aind-upstream-audit` 纳入路由归另一 change）。

## Capabilities

### New Capabilities

- 无。本仓 `openspec/` 不设 specs（根 `AGENTS.md` §六.9），`.openspec.yaml` 已声明 `skip_specs: true`。

### Modified Capabilities

- 无。

## Impact

- `skills/aind-design-audit/references/audit-standards.md`（判定权威源，随 skill 分发）
- `skills/aind-design-audit/SKILL.md`（报告口径 + 义务）
- 不触碰 `_shared/references/closeout-orchestration.md` / `gate-rubric.md`（与另一迭代的闭集扩展隔离，避免同文件冲突）
- 准出 / 准入侧只消费审计报告结论，无接口变更

## 触碰路径

```
skills/aind-design-audit/SKILL.md
skills/aind-design-audit/references/audit-standards.md
```
