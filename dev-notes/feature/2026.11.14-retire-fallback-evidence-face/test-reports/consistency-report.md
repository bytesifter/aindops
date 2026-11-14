# change↔代码一致性核对报告：retire-fallback-evidence-face

- 档位（profile）：delivery
- 核对时刻：2026-11-14（本机 Asia/Shanghai）
- 核对对象（本步重取，`worktree_branch_changes.py` 口径）：`retire-fallback-evidence-face`（status=complete，18/18）
- 核对方式：只读——change 工件（proposal / design / tasks）声明行为 ↔ 代码与存量数据实证（机械取证 + 逐面 grep / git 状态核对）

## 结论

**可复核 CRITICAL 数：0**

## Findings

### CRITICAL

（无）

### WARNING

| # | finding | 证据强度 | 判定与去向 |
|---|---------|----------|------------|
| W1 | `iter_dir` / `evidence_root` 六处旧「回落根路径」表述残留：行为已改拒跑（`evidence_root` else 分支 return 1），但 stderr 文案与注释仍告诉调用方「证据回落根路径」——行为与表述不一致 | `deploy/deploy.sh:275`、`deploy/deploy.sh:279`、`deploy/deploy.sh:309`、`deploy/deploy.sh:318`、`deploy/deploy.sh:322`、`deploy/deploy.sh:1071` | 核对中即补正：文案随行为对齐为拒跑语义，提交 `66f0b5bd`（本次核对唯一带位置证据的发现，属本 change 自身表述面，非设计偏差；补正后契约套件复核中） |

### SUGGESTION

（无）

## 逐面一致性取证摘要

| change 声明面 | 代码 / 数据实证 | 结论 |
|---------------|-----------------|------|
| 入口双模：默认缺迭代目录拒跑 + 报「缺迭代目录」两条合法路径（tasks 3.1） | `deploy/deploy.sh:341-345`（else 分支报缺 + return 1）；契约 (14-f) PASS（拒跑 + stderr 含指引）、(6)/(6d) 簇组段目标机复验 | 一致 |
| runs 留档闭集：白名单 `("suites.rc", "rc.txt")`、checks 归档无 `*.log`（tasks 3.2） | `deploy/deploy.sh:436`（白名单含 F-32 注记）；`:459` 归档循环仅 `.json`/`.rc`；契约 (11-g) PASS | 一致 |
| checker 证据根收窄为迭代内单路径、`_feature_label` 根布局 None（tasks 3.3） | `worktree_merge_check.py` 全文无 `roots.append` 根面项；`_feature_label`（:924）仅迭代布局；pytest 397 passed（含「根面证据不再被寻址」用例） | 一致 |
| 规范五面 + 随包 + 模板改迭代内口径（tasks 4.1-4.6） | check_norms.py errors 0；check_skill_contracts.py 0 命中；全库 grep「回落收容」仅剩史实句 / 台账 / change 自身 | 一致 |
| 存量迁移：runs 14 件归位、latest 9 件清除、159 忽略日志清除（tasks 5.1-5.3） | `git status` 分支树无 `dev-notes/test-reports/`；映射清单 `dev-notes/feature/2026.11.14-retire-fallback-evidence-face/test-reports/iter-migrate-map.tsv`（182 行）+ 守恒记录 | 一致 |

## 处置留痕

- W1 属核对发现即时补正（同 change 表述面收口），无遗留；不触发停止纪律（非 CRITICAL）。
- 本报告 [禁止] 作为 admit 合并门禁（G3）输入。
