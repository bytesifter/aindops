# change↔代码一致性核对报告 —— extract-verification-pipeline-contract

> 日期：2026-10-19；档位（profile）：`delivery`；核对对象：`extract-verification-pipeline-contract`（1 个）；只读核对，不修改代码或 change 产物。
> 本报告**不是** `and-feature-admit` 合并门禁 G3 的输入；G3 只消费分层证据的 `summary.json`。

## 结论

**可复核 CRITICAL 数：0**

判定：可继续准出闭环；无目标塌，无 WARNING，2 条 SUGGESTION 记账。

## 合并与冲突

- 从 master 落 `feature/extract-verification-pipeline-contract`。
- `git merge master --no-edit` → `Already up to date.`；**无冲突**，无冲突解决产物。

## 核对范围

- change 产物：`proposal.md` / `design.md` / `tasks.md`；`specs` 由 `.openspec.yaml` 的 `skip_specs: true` 声明为 skipped。
- 代码 / 文档：`skills/_shared/references/verification-pipeline.md`、`skills/_shared/tests/check_verification_pipeline.py`、`test_check_verification_pipeline.py`、`skills/and-feature-qualify/**`、`skills/and-feature-admit/**`、`norms/AGENTS-test.md`、`norms/AGENTS-deploy.md`、引用声明相关 skill 文件。
- 核对口径：OpenSpec 自带 change 核对能力（Completeness / Correctness / Coherence），按 finding 的**证据强度**判定。

## 维度判定

### Completeness

| 项 | 结果 |
|----|------|
| 任务完成度 | 21/21；`worktree_merge_check.py --completeness-only` 判 `complete` |
| spec 覆盖 | **Not applicable**：`skip_specs: true`，本 change 无 spec delta |

### Correctness

| 项 | 结果 |
|----|------|
| ADDED / MODIFIED requirement 实现映射 | **Not applicable**：无 spec delta |
| Scenario 覆盖 | **Not applicable**：无 spec delta |
| 设计决策落地 | 通过：D1 契约只写约束；D2 前置绑 `code_fingerprint`；D3 语义全指针；D4 档位归 skill 且 admit `smoke` → `unit-only`；D5 规范只留约束 / 接口；D6 引用基准声明并被检查；D7 检查器防回归；D8 未先删规范唯一正确源 |

### Coherence

| 项 | 结果 |
|----|------|
| 设计遵循 | 通过：实现与 `design.md` 的 D1-D8 一致 |
| 代码模式一致性 | 通过：新检查器沿用既有 `check_*.py` 的 `ROOT` / `scan()` / `main()` / 退出码模式；单测沿用 `sys.path.insert` + pytest；契约沿用共享 `references/` 的指针 + 元数据风格 |

## Findings

### CRITICAL

无。

### WARNING

无。

### SUGGESTION

1. **qualify 的 `smoke` 档位名仍与入口 `smoke` 动词同名** —— 证据：`skills/and-feature-qualify/references/verify-standards.md:158`（档位表头 `| 检查项 | delivery（默认） | smoke |`）。本 change 按 design D4 只改 admit 的 `smoke` → `unit-only`；qualify 的 `smoke` 是「unit + 系统内关键路径」的范围档，不是入口动词。建议后续命名收敛时改为范围型名称（如 `quick`），入口 `smoke` 动词保持不变。
2. **旧顺序回归断言是短语式的** —— 证据：`skills/_shared/tests/check_verification_pipeline.py:42`（`QUALIFY_OLD_ORDER`）与 `:43`（`ADMIT_OLD_ORDER`）。它能锁定当前旧句，但未来若换措辞，需同步更新常量。建议保留 `pipeline-review.md` 的步骤顺序人工复核作为语义兜底；本次已执行。

## 档位与适用性

- `profile=delivery`；`.opencode/andops.yaml` 的 `env: skip` → 环境层不适用，unit 仍须执行。
- 部署 / 系统内 / 端到端不运行；环境层证据按「不适用（已声明 skip）」处理，不阻断闭环。

**最后更新**：2026-10-19
**版本**：1.0
