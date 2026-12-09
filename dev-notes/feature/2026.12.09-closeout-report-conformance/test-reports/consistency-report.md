# change ↔ 代码一致性核对报告

- 迭代：2026.12.09-closeout-report-conformance
- 分支：feature/closeout-report-conformance
- 档位（profile）：delivery
- 核对时点：2026-12-09（合并 master 后重取）
- 核对对象：`closeout-report-conformance`、`bind-evidence-root-to-plan`（第 3/4 门口径，本步重取；列表非空）

## 结论

- **可复核 CRITICAL 数：0**（带 `<file>:<lines>` 证据的 CRITICAL = 0，故不停下、继续闭环）
- 无位置证据的 finding：0
- WARNING：0；SUGGESTION：0

## 逐条声明核对

| change | 声明 | 代码 / 文档证据 | 结论 |
|---|---|---|---|
| closeout-report-conformance | 真实报告体例断言（profile / 节唯一 / 11 步三态 / 步骤 4 CRITICAL 数 + consistency-report） | `skills/_shared/tests/check_report_schema.py:206`（`check_report_body` 定义）、`:248`（头部与节唯一）、`:291`（步骤表断言） | 自洽 |
| closeout-report-conformance | `--evidence-root` 计数对拍（层 / e2e / checks 三类 token） | `skills/_shared/tests/check_report_schema.py:314`（`_compare_evidence_token`）、`:11`（CLI 用法含 `--evidence-root`） | 自洽 |
| closeout-report-conformance | 要点证据行固定语法（模板声明 + 示例 + 填写规则） | `skills/_shared/templates/qualify-report.md:24`（证据行语法）、`:114`（填写规则句） | 自洽 |
| closeout-report-conformance | 准出步骤 10 命令口径（`--report` + `--evidence-root`，不设隐式默认） | `skills/aind-feature-qualify/references/verify-standards.md:36` | 自洽 |
| closeout-report-conformance | F-45 冻结 test-plan 散文表与表态段一致 + 更正注记 | `dev-notes/feature/2026.11.13-closeout-chain-gaps/test-plan.md:25`（systest 列「是」）、`:28`（更正注记） | 自洽 |
| closeout-report-conformance | 单测覆盖新增断言与对拍 | `skills/_shared/tests/test_check_report_schema.py`（19 passed 实测） | 自洽 |
| bind-evidence-root-to-plan | 六检查器入 `static_checks`（每项 name/cmd/unit） | `deploy/project.yaml:52`（check-norms）、`:55`（check-norm-map）、`:58`（check-core-snapshot）、`:61`（check-skill-contracts）、`:64`（check-docs）、`:67`（check-skill-copy-sync） | 自洽 |
| bind-evidence-root-to-plan | e2e 证据补 `timing` 与逐动词 `steps` | `deploy/deploy.sh:1647`（e2e 分支局部变量）、`:1657`/`:1660`（逐动词 rc 记录）、`:1678`/`:1680`（entry-contract 步）、`:1696`/`:1698`（steps JSON 传参） | 自洽 |
| bind-evidence-root-to-plan | `evidence_emit` 可选第 10 参写 `summary["steps"]` | `deploy/deploy.sh:562`（第 10 参捕获）、`:572`（python argv 传参）、`:619`（`summary["steps"]` 落盘） | 自洽 |
| bind-evidence-root-to-plan | 通过标准以证据根判据陈述（规范新增） | `norms/flow/AGENTS-test-flow.md:19`（§1.1 判据句）、`:44`（§1.2 e2e steps 落点句） | 自洽 |
| bind-evidence-root-to-plan | 旧计划（2026.11.26）两处更正注记、正文不改 | `dev-notes/feature/2026.11.26-align-norm-four-layers/test-plan.md:32`、`:35` | 自洽 |
| bind-evidence-root-to-plan | 既有红修复（退役词注记指台账，`check_skill_contracts` rc=0） | `norms/core/AGENTS-glossary.md:63`、`skills/aind-workitem-register/references/ledger-standards.md:51`（实测 0 命中） | 自洽 |
| bind-evidence-root-to-plan | 门禁四态批量用例 | `skills/_shared/tests/test_worktree_merge_check.py`（`-k static` 11 passed） | 自洽 |

## 记账

- 本步只读核对，未修改代码或 change 产物。
- 合并 master 后重取（不复用前置门禁时刻快照）。
- 本报告 [禁止] 作为 `aind-feature-admit` 合并门禁输入（门禁只消费 `summary.json`）。
