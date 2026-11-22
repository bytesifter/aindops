# change↔代码一致性核对报告

- 迭代：2026.11.22-skill-evidence-engine
- 分支：feature/skill-evidence-engine
- 档位（profile）：delivery
- 核对时刻：2026-11-22（分支 `8fef4f48` + 本轮补修）
- 结论字段：**可复核 CRITICAL 数：1（已修复）**
- 入参：前置门禁口径的 change 列表（重取）——`make-fingerprint-scheme-comparable`、`closeout-evidence-chain`、`ledger-write-chain`、`make-copy-sync-visible`、`fix-completeness-named-phantom`

> 本报告不是 `and-feature-admit` 门禁输入（门禁只消费 `summary.json`）。

## 一、逐 change 核对

| change | 声明改动面 | 实际改动 | 判定 |
|---|---|---|---|
| make-fingerprint-scheme-comparable | `worktree_merge_check.py`、`deploy.sh`、`evidence-contract`、`gate-rubric`、`verify-standards`、`skill-map:157`、`test_worktree_merge_check`、`bootstrap-judgement.json` | 全部命中 | 自洽 |
| closeout-evidence-chain | `verify-standards`、`integration-standards`、`report-contract`、`templates/qualify-report.md`、`templates/reports/qualify.md`、`check_report_schema.py`（新增）、`test_closeout_standards`、`deploy/README.md` | 全部命中；`check_lifecycle_object_list.py` **未改**（本 change 只把它挂到前置门，不改其断言） | 自洽（声明偏宽，已在 design 备注） |
| ledger-write-chain | `ledger.py`、`check_issue_ledger.py`、`check_demand_backlog.py`、`test_workitem_ledger`、四 skill `SKILL.md`、`ledger-standards.md` §九、`issues.md` 头部 | **缺口**：`ledger-standards.md` §九 未改（tasks 1.3 已勾但未落）；`issues.md` 头部无需改（其模板已声称「由 `ledger.py render` 生成」，本 change 让该动词真实存在） | **CRITICAL（已修）**：见 §二 |
| make-copy-sync-visible | `local_copy_sync.py`、`verify-standards` §三 第 12 门、`test_local_copy_sync` | 全部命中 | 自洽 |
| fix-completeness-named-phantom | `worktree_branch_changes.py`、`verify-standards` §三 第 3 门、`test_worktree_branch_changes` | 全部命中 | 自洽 |

## 二、CRITICAL 明细与处置

**CRITICAL-1** `skills/and-workitem-register/references/ledger-standards.md:98`（§9.1 第 2 条）
- 偏差：标准仍写「append 成功即自动提交」，未表达「提交前先重渲染投影」——与本轮 `commit_event` 的实现（`ledger.py:723` 先 `render_to_files` 再 add）不一致。
- 证据可指认：`ledger-standards.md:98` vs `skills/_shared/scripts/ledger/ledger.py:723`。
- 处置：**已修**——§9.1 第 2 条改为「append 即渲染（投影与事件同事务，渲染失败同退）」，版本 0.4.0 → 0.5.0。

## 三、记账项（非 CRITICAL，继续）

- WARNING-1 `closeout-evidence-chain` proposal 的 Impact 列了 `check_lifecycle_object_list.py` 为「改断言口径」，实际只做「前置接线」——声明偏宽，已在 design D1 写明「checker 能力已在，缺的只是挂闸门」，不影响验收。
- WARNING-2 `make-fingerprint-scheme-comparable` 的 `deploy.sh` 改动是「新增 `fp_scheme()` 与写入口径字段」，proposal 早期写成「import 路径守卫」；已在 update-change 阶段修正为实际落点。
- SUGGESTION-1 迭代 README 首次建立（原目录只有证据），页脚 `**change 清单**` 现由 `worktree_branch_changes` 消费为携带集补充来源——建议后续批次沿用该写法。

## 四、结论

- 带 `<file>:<lines>` 证据的 CRITICAL：1 条，已在本轮修复；修复后无未决 CRITICAL。
- 其余 finding 均为声明偏宽 / 措辞类，记账继续。
