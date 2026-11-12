# change ↔ 代码一致性核对报告

- 档位（profile）：`delivery`
- change：`close-reclaim-chain`（`openspec/changes/close-reclaim-chain/`）
- 被测树：`feature/fix-recycle-snapshot` @ `285100b2`（指纹 `195acd9c`）
- 核对方式：逐条 R 项 → 声明（proposal / design）→ 代码 / 标准落点，读树核对（只读）

**可复核 CRITICAL 数：0**

## 汇总

| 项 | 数量 |
|---|---|
| CRITICAL（带 `<file>:<lines>` 证据 → 阻断） | 0 |
| WARNING（记账继续） | 2 |
| SUGGESTION | 1 |

## 逐条落点（R 项 → 实现）

| R | 声明（change 产物） | 代码 / 标准落点 | 判定 |
|---|---|---|---|
| R-1 | 契约：对象矩阵 / 判据 / 四态账 / 不变量 / 判据树 | `skills/_shared/references/reclaim-contract.md:8,29,48,59,67`；三消费方指针 `integration-standards.md:71`、`governance-standards.md:40`、`discard-standards.md:78` | 一致 |
| R-2 | 入口判据解耦（空候选免采 / 逐类记因 / 目标事实全停） | `deploy/deploy.sh:1183`（`_recycle_collect_into`）、`:1243`（`snap_ok/fail_type/cand_unknown`）、`:1246-1250`（三命令逐类）、`:1273,:1283`（判据不可得）、`:1293`（候选锁 tag）；规范 `norms/AGENTS-deploy.md:135`；契约测试 `deploy/tests/entry-contract.test.sh` (5-e)(5-g)(5-h)(5-i) | 一致 |
| R-3 | Job 持有期 + 收证即清 + 对象侧对账 | `deploy/deploy.sh:625-658`（`job_ttl` 下限断言 + `ttlSecondsAfterFinished`）、`:953-955`（收证后删 Job）、`:757`（`_sweep_jobs_account`）、`:959`（collect 内对账） | 一致 |
| R-4 | tidy 只读 + 报告第三小节 | `skills/and-env-tidy/SKILL.md:54`、`skills/and-env-tidy/references/governance-standards.md:42`；`skills/_shared/templates/governance-report.md` 的 `## 已合并载体残留（无主）` | 一致 |
| R-5 | discard 三档 + 乙档批量 | `skills/and-feature-discard/references/discard-standards.md:7,29,93`（档位表与乙档序列） | 一致 |
| R-6 | admit 6 件套 + 去向改 discard | `skills/and-feature-admit/SKILL.md:54`、`skills/and-feature-admit/references/integration-standards.md:66-74` | 一致 |
| R-7 | 存量归零 episode | `dev-notes/governance/20261112-142700/report.md` + `inventory/{remote-branches,remote-results,ns,local-worktrees,local-results}.txt` | 一致（证据可复核） |

## WARNING（记账继续，不阻断）

1. **`prune` 未实现属本 change 声明的 OUT 边界**，但 proposal「What Changes」未复述该边界，只出现在 Impact 表「不做」行——`openspec/changes/close-reclaim-chain/proposal.md`（无位置证据：属性为「声明完整性」问题，非代码偏差）。
2. **任务 4.4 的执行场地与实现位置分离**：`openspec/changes/close-reclaim-chain/tasks.md` 的 follow-up 段声明归档归 master 侧，代码无对应物——属流程边界而非实现缺口（依据 `AGENTS-openspec.md` §六）。

## SUGGESTION

1. `reclaim-contract.md` 的「授权三档」只有甲乙丙的形态描述，尚无机器可判定的**批量清单格式**（字段名）。若后续 admit 侧要机械核对乙档清单，建议在契约内补一节字段表；当前不阻断（清单以报告表格承载，口径一致）。

## 结论

7 项 R 全部有可定位落点，无 CRITICAL；WARNING 为文档完整性与流程边界，SUGGESTION 为后续增强。**可继续推送与准入**。

**最后更新**：2026-11-12
**版本**：1.0
