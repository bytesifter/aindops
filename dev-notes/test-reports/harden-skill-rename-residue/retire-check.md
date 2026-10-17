# 幽灵 spec 退役前逐条比对（retire-check）

> 本文件为 change `harden-skill-rename-residue` 任务 1.1 的产物：在删除 `openspec/specs/and-qualify/` 与 `and-readiness/` 前，逐条确认其 requirements 已被对应 skill 的 `references/` 承载，确保删除不丢行为。
> 结论判据：每条旧 requirement 都有一条「新载体文件 + 位置 + 结论」；无"未承载"项方可删除。

## 一、`openspec/specs/and-readiness/spec.md`（旧名能力）

| 旧 requirement | 新载体 | 位置（承载证据） | 结论 |
|---|---|---|---|
| 机器底座只读转述面 | `skills/and-env-ready/references/readiness-standards.md` | L30（机器面判据表：机器底座只读转述）；L34（[必须] 只读转述、[禁止] 重新判定）；L36（[禁止] 判「机器底座就绪」）；L116（只读转述、[禁止] 重判） | 已承载 |

> 说明：新名能力 `and-env-ready` 的 spec 为**指针式**（行为正文在 skill `references/`），故该要求归位于 `readiness-standards.md`，不在 spec 正文复述。

## 二、`openspec/specs/and-qualify/spec.md`（旧名能力）

| 旧 requirement | 新载体 | 位置（承载证据） | 结论 |
|---|---|---|---|
| 一致性核对时机与对象 | `skills/and-feature-qualify/references/verify-standards.md` | L35（步骤 4）；L59–L63（§三：核对对象为前置门禁口径 change 列表、逐个喂入、空列表记「不适用」继续） | 已承载 |
| 一致性核对判定与停止 | `skills/and-feature-qualify/references/verify-standards.md` | L65（§三：按 finding 证据强度判定，仅带 `<file>:<lines>` 的 CRITICAL 停下）；L126（§七 停止纪律第 5 条） | 已承载 |
| 一致性核对报告产物 | `skills/and-feature-qualify/references/verify-standards.md` | L106–L115（§六：核对报告 `consistency-report.md`、结论字段、不进 G3 门禁） | 已承载 |

> 说明：新名能力 `and-feature-qualify` 同样为指针式；行为正文归 `verify-standards.md`。

## 三、结论

两条幽灵 spec 的全部 4 条 requirement 均已被新名 skill 的 `references/` **完整承载**，无"未承载"项。删除 `openspec/specs/and-qualify/` 与 `and-readiness/` 不丢失任何行为契约。

**佐证（为何是"幽灵"）**：二者是改名 `f2b54e3` 之后，由携带旧名 spec delta 的在飞 change 归并（`55698ab`）**按旧名写回**而复活；其内容亦内嵌旧名（如 `and-readiness`、`and-machine`、`and-admit`），使改名 change 的 R3 判据（活面零旧名）在主干上变红（8 命中）。
