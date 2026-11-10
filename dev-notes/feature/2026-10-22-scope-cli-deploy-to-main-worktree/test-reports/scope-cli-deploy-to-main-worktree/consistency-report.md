# change↔代码一致性核对 scope-cli-deploy-to-main-worktree

- 时间：2026-10-21
- 应用：andops
- 分支：feature/scope-cli-deploy-to-main-worktree
- 档位（profile）：delivery
- change 完整性（本步重取，`worktree_branch_changes.py`）：`scope-cli-deploy-to-main-worktree` = complete（16/16，incomplete 0）
- **结论：可复核 CRITICAL 数：0**

## 核对范围

前置门禁口径判定的 change 列表在本步重取，未复用门禁时刻快照：

| change | 状态 | 任务 | 来源 | 本轮处置 |
|--------|------|------|------|----------|
| scope-cli-deploy-to-main-worktree | complete | 16/16 | branch | 本轮准出对象，完整核对 |

- spec delta 存在：`specs/andops-cli/spec.md`（ADDED × 3 / MODIFIED × 1 / REMOVED × 1）。
- 核对只读：未修改代码或 change 产物。

## 维度结果

| 维度 | 结果 |
|------|------|
| Completeness | 16/16 任务完成；delta 的 4 个 ADDED/MODIFIED 需求均有实现 |
| Correctness | 4/4 ADDED/MODIFIED 需求有实现与用例；REMOVED 需求的行为已消失 |
| Coherence | 设计决策 D1–D6 均已落地；代码风格与既有 CLI 一致 |

## 需求 → 实现 → 用例

| 需求（delta 段） | 实现证据 | 用例证据 |
|---|---|---|
| linked worktree 不作部署目标（ADDED） | `cli/src/commands.ts:222`（拒绝原语）、`:328`（init）、`:397`（update）、`:713-721`（`--all` 默认跳过） | `cli/test/cli.test.mjs:390`（include 纳入）、`:415`（init/update 拒绝且零写入）、`:439`（dry-run 跳过） |
| 登记表 worktree 项迁移（ADDED） | `cli/src/commands.ts:762-763`（并入 prunable）、`:812-819`（确认后单次移除） | `cli/test/cli.test.mjs:334`（迁移后 list 不再列出）、`:474`（幂等） |
| and update --all 批量遍历与 worktree 跳过（ADDED） | `cli/src/commands.ts:713` + 既有遍历/失败隔离逻辑 | 既有批量用例 + `cli/test/cli.test.mjs:334` |
| 命令面参数校验（MODIFIED） | `cli/src/args.ts:39`（flag 表）、`:59`（ALLOWED）、`:121-125`（退役报错）、`:157-158`（赋值）、`:238-239`（仅 `--all`） | `cli/test/args.test.mjs:23`、`:27`（退役）、`:41`（合法组合）、`:118-124`（usage） |
| and update --all 批量遍历（REMOVED） | 见下「REMOVED 需求核对」 | — |

## REMOVED 需求核对

- 基线：`openspec/specs/andops-cli/spec.md:600`（`### Requirement: and update --all 批量遍历`），行为为「`--all` 默认包含登记表中的 worktree，`--skip-worktrees` 跳过」。
- 现状：`--all` 默认跳过（`cli/src/commands.ts:713`），`--skip-worktrees` 不再具有跳过语义、出现即报错（`cli/src/args.ts:121-125`）。
- 结论：基线行为已消失；其余批量遍历语义（只遍历登记项 / missing / not-installed / unreachable / 空清单 / `update all` 报错）按 delta 的 Migration 迁入新需求并保留。

## 设计决策落地

| 决策 | 证据 |
|------|------|
| D1 worktree 永久不是部署目标 | `commands.ts:222-228`（单项目拒绝）；`commands.ts:713-721`（批量跳过） |
| D2 拒绝 vs 跳过按入口区分 | `commands.ts:328`、`:397`（拒绝）；`:713-721`（批量跳过不中断） |
| D3 参数面反转、旧参数报错 | `args.ts:121-125`、`:238-239`、`:254`、`:270` |
| D4 复用 `pruned` 口径、不改 schema | `commands.ts:762-763`、`:812-819`；无新增状态字段 |
| D5 复用 `detectLinkedWorktree`、失败降级警告 | `commands.ts:223`（复用）；`project.ts:57-79`（原语未改） |
| D6 既有假夹具、不建真实 worktree | `cli/test/cli.test.mjs:57`（`markAsWorktree`） |

## 代码模式一致性

- TypeScript 风格、中文注释与既有 CLI 一致；新增逻辑集中在 `commands.ts` 的入口与批量段，参数面集中在 `args.ts`。
- 未引入新依赖，未改 registry schema。

## Findings

- **CRITICAL**：无。
- **WARNING**：无。
- **SUGGESTION**：无。
- **附注（非 finding）**：`--no-register` 下不执行 worktree 迁移。依据既有「`--no-register` 语义」（`openspec/specs/andops-cli/spec.md:507`，「不执行失效项清理」）与「批量计划与一次性确认」（同文件 `:1031`，「`--no-register` SHALL 抑制清理」），其优先级高于 delta 迁移条款；属预期行为，不改实现。

## 判定

**可复核 CRITICAL 数：0** —— 闭环继续（无停止条件命中）。
