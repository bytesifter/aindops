# 一致性核对报告：issue-ledger

- **核对日期**：2026-11-11
- **核对对象**：`issue-ledger` 工件声明 ↔ 实现侧（台账文件、norms、roadmap、两个收口 skill 标准、checker）
- **工作树**：`issue-ledger-redesign`；判定时 HEAD = `55acc01a`（含未提交的 design D7 修正）
- **档位留痕**：`delivery`；判定按证据强度——仅带 `<file>:<lines>` 的 CRITICAL 才阻断闭环
- **结论字段**：**可复核 CRITICAL 数：0**

## Verification Report

### Summary

| 维度 | 结论 |
|---|---|
| Completeness | `issue-ledger` 12/12（`worktree_merge_check.py --completeness-only` 判 `complete`） |
| Correctness | Spec Coverage **Not applicable**（`skip_specs: true`，`openspec validate --strict` 通过并留 INFO） |
| Coherence | Design Adherence **通过**（逐条对照见下；1 处设计文字修正，见 Findings） |

### Design Adherence（逐条对照）

| 声明 | 实现证据（file:lines） | 判定 |
|---|---|---|
| D1 落点 = `dev-notes/issues.md` 单文件 | `dev-notes/issues.md:1`（定位与纪律）、`:10`（开放问题）、`:40`（已关闭索引） | 一致 |
| D2 单写者：qualify 只交待登记清单，admit 汇总登记 | `skills/and-feature-qualify/references/verify-standards.md:176`；`skills/and-feature-admit/references/integration-standards.md:124` | 一致 |
| D3 开放表 + 已关闭索引；领域 / 优先级 / 状态闭集 | `dev-notes/issues.md:12-13`（开放表列头）、`:42-43`（已关闭列头）；checker `skills/_shared/tests/check_issue_ledger.py:20-22` | 一致 |
| D4 生命周期与关闭复核（归档时关闭派发项） | `dev-notes/issues.md:3-8`（纪律）；admit 标准 `:124`（关闭义务） | 一致 |
| D5 规则三分：位置进 norms / schema 进文件头 / 义务进 skill 标准 | `norms/AGENTS-docs.md:138`；`norms/agents-defaults.yaml:133`；`dev-notes/README.md:17`；`dev-notes/issues.md:3-8` | 一致 |
| D6 roadmap 只留指针、版本递增 | `docs/roadmap.md:138`（§7.1 指针）、`:163`（版本 1.5） | 一致 |
| D7 最小 checker + 测试 | `skills/_shared/tests/check_issue_ledger.py:44-101`；`skills/_shared/tests/test_check_issue_ledger.py:1-86`（7 用例） | 一致（设计文字已修正） |
| 存量迁移 28 条、F 号保留 | `dev-notes/issues.md:14-38`（开放 25 行）、`:44-46`（已关闭 3 行）；`check_issue_ledger.py .` rc=0 | 一致 |

### Findings

- **WARNING（无位置证据类已消解）**：`design.md` D7 原写「由 `and-norm-audit` / 收口套件按绝对路径调用」，而 `and-norm-audit` 边界明确「守卫与收口套件非本 skill 编排对象」（`.dsh/skills/and-norm-audit/SKILL.md` 协作边界段）。实现为**独立 checker**（人工 / 收口复核按需运行），并已同步修正 `openspec/changes/issue-ledger/design.md` D7 文字。判定依据：`openspec/changes/issue-ledger/design.md` D7 现文与 `skills/_shared/tests/check_issue_ledger.py:101` 一致；不构成 CRITICAL。
- **SUGGESTION**：台账文件尾 `最后更新 / 版本` 采用「结构变更递增版本、登记改状态只改最后更新」；当前 `1.0` 与实现一致，后续按文件头纪律维护。

### 判定

- 无引用了具体 `<file>:<lines>` 的 CRITICAL → **不停下**，继续验证闭环。
- 两条 finding（1 WARNING 已消解、1 SUGGESTION）记账继续，不作为 admit G3 输入。

- **追加（2026-11-11）**：核对后分支全 ref 由 `issue-ledger-redesign` 对齐为 `feature/issue-ledger-redesign`（`ea51ab7c`，feat_dir 不变）；除迭代 README 页脚 `**分支**` 外实现文件内容未变，原核对结论不变。

- **追加（2026-11-12）**：master 前进 19 提交（`ec0ffa68`），与分支在 roadmap 旧表上语义冲突；经人工确认保留 roadmap 指针，并把 F-01/F-03/F-05/F-19/F-20 关闭状态与 F-29/F-30/F-31 迁入 `dev-notes/issues.md`（合并提交 `97e6f592`）。实现声明与文件结构未变；`check_issue_ledger.py .` rc=0，CRITICAL 数仍为 **0**。
