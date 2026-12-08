# change ↔ 代码一致性核对报告

- 迭代：`2026.12.05-converge-inventory-engine`
- 分支：`feature/converge-inventory-engine`
- 核对时刻：2026-12-08 17:26（Asia/Shanghai）
- 档位（profile）：`delivery`
- 核对对象：本迭代携带的 10 个 change（`worktree_branch_changes.py` 口径）
- 核对方式：`openspec validate` 逐 change 结构校验 + 关键实现点抽查（只读）
- 结论：**可复核 CRITICAL 数：0**；无带 `<file>:<lines>` 证据的 CRITICAL，继续准出闭环

## CRITICAL

无。

## WARNING

1. `fix-target-face-probe-path` 3.3：master 侧 `aind-env-tidy` 只读跑未在本轮执行；属跨域交接，已在准出报告记 `not_executed`，由 admit 后 master 侧收口。
2. `volume-runs-budget-trim` 4.2 / 4.3：master 合流后复测与治理报告体积小节未在本轮执行；属跨域交接，由 admit 后 master 侧收口。
3. `relocate-runs-volume` 3.4：下一轮 `aind-feature-admit` T2 收证后执行 externalize；本轮只完成 3.3，未越位执行 admit 动作。
4. `stale-sample-machine-capability` 4.1–4.5：真机样本窗口需机主 G7 确认单 + 回执与租户冻结，本轮未执行；`115.env` 未改，`not_executed` 如实记录。
5. `F-137` 0.2 为历史基线补记：预清理值 20,608,177 / 2,627 / 12,582,912 / over=true 取自已归档治理报告 `dev-notes/governance/20261205-121620/report.md:155`；当前树不可复现该时点，属证据时点差异而非代码不一致。

## SUGGESTION

1. `check_norms.py` 的 11 条 `norm-ref-direction` 为既有 advisory（`norms/core/AGENTS-test.md:15` 等），非本轮引入；建议留待规范审计批次统一处理。
2. `runs_evidence.py` 本轮首次实仓接入外置 1 个 `2026.12.05-converge-session-lifecycle` 历史 run 目，当前迭代 5 个 run 目仍在；下一轮准入按同一窗口复核。

## 逐 change 核对明细

| change | `openspec validate` | 关键实现抽查（证据） | 结论 |
|---|---|---|---|
| `fix-target-face-probe-path` | valid | `skills/_shared/worktree_inventory.py:722`（`probe.repo_candidates` 留痕）；`:1496-1523`（`ghost`/`source` 三态） | 实现与任务一致；3.3 跨域 |
| `fix-worktree-session-attribution` | valid | `skills/_shared/dsh_sessions.py:107`（`workingDirectory` 投影）；`skills/_shared/worktree_inventory.py:1825-1826`（`ghost_sessions` / source） | 实现与任务一致 |
| `unify-andops-home-root` | valid | `deploy/deploy.sh:271-290`（`AINDOPS_HOME` / 旧名兼容 / `aindops` tmp 根） | 实现与任务一致 |
| `volume-runs-budget-trim` | valid | `skills/_shared/scripts/volume_report.py:130`（`growth_30d_bytes`）；数据提交 `89667537` | 实现与任务一致；4.2/4.3 跨域 |
| `relocate-runs-volume` | valid | `skills/_shared/scripts/runs_evidence.py:109`（`externalize`）；外置提交 `81c01a38` | 实现与任务一致；3.4 跨域 |
| `derive-context-cost-ledger` | valid | `skills/_shared/context_cost_ledger.py:56`（复用 `dsh_session_log`）；`:814`（CLI 身份） | 实现与任务一致 |
| `derive-loop-ops-metrics` | valid | `skills/_shared/loop_ops_metrics.py:43`（唯一解码入口）；`:981-999`（四段输出） | 实现与任务一致 |
| `summarize-engine-output` | valid | `skills/_shared/worktree_inventory.py:2207`（`inventory-summary/v1`）；`ledger.py:164`（`ledger-query-summary/v1`）；`volume_report.py:178`（`volume-report/v1`） | 实现与任务一致 |
| `converge-audit-value-board` | valid | `skills/_shared/templates/worktree-audit-report.md:35`（附录对账清单）；`:57`（结论页边界）；`:69`（D-10 版本记录） | 实现与任务一致 |
| `stale-sample-machine-capability` | valid | `skills/aind-machine-provision/scripts/sample/sample.sh:104`（`SAMPLE_MACHINE=on` 预检）；`:223`（样本名）；`machine.sh:38-39`（sample 参数） | 离线实现与任务一致；4.1–4.5 未执行 |

## 核对口径说明

- `openspec validate --changes --json` 对本仓 15 个 active change 全量 valid；本迭代 10 个 change 全部包含在内，无结构错误。
- 关键实现抽查只读 `git grep` / 行号定位，不修改代码与 change 产物。
- 未完成任务的处置分类（窗口 / 跨域）见 `test-reports/qualify-report.md` 的「门禁判定」与「偏差记账」；本报告不重复展开。
