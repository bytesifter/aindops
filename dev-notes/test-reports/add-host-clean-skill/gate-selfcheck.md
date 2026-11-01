# 门禁自证与分层证据（rekey-test-evidence-and-retire-tier）

本文件记录 `and-feature-qualify` 步骤 7-10 的产物事实：分层测试证据、门禁对新语义的自证结果、以及任务 2.6 要求的判定耗时实测值。

## 一、分层证据（目标机 192.168.56.101，经入口 `deploy/deploy.sh test --layer`）

- **代码指纹**：`5c4b8002841dace0759314f5056d824ee94a3e9bcaba593d82e56bbf603ccfd2`
- **证据目录**：`dev-notes/test-reports/add-host-clean-skill/latest/`

| 层 | 被测单位 | 结果 | 用例 | 载体 |
|----|----------|------|------|------|
| unit | andops | pass | 172/172 | shared-runner |
| unit | cli | pass | 98 passed + 2 skipped | shared-runner |
| systest | andops | pass | 17/17 | shared-runner |
| e2e | （项目一份） | pass | — | — |

义务覆盖 = Σ 各单位层标志数（andops 2 + cli 1）+ 1 份 e2e = **4/4**，与 `deploy/project.yaml` 的 `test_units` 声明一致。

## 二、门禁自证（新语义的关键验证点）

```text
python skills/_shared/worktree_merge_check.py --dir . --change rekey-test-evidence-and-retire-tier
→ allowed: true / reasons: []
  per_layer: unit=pass, systest=pass, e2e=pass
  task_completeness: 20/20
  evidence_source: {unit/andops, unit/cli, systest/andops, e2e} → 全部 "add-host-clean-skill"
  plan_source: "rekey-test-evidence-and-retire-tier"
```

- **自证意义**：证据目录名（`add-host-clean-skill`，由分支名派生）与 change 名（`rekey-test-evidence-and-retire-tier`）**不一致**，新门禁仍按 `code_fingerprint` 采信全部四份证据——这正是本 change 要证明的行为（旧语义要求目录名即 change 名）。
- **计划来源**：`dev-notes/test-plans/rekey-test-evidence-and-retire-tier/README.md` 三层 `needed`，`plan_source` 回填 change 名。

## 三、判定耗时（任务 2.6）

| 次序 | 耗时 |
|------|------|
| 1 | 162 ms |
| 2 | 183 ms |
| 3 | 161 ms |

扫描 75 个 feature 目录；全部 < 1 秒阈值，**无需**按 `design.md` D5 的风险条加索引缓存。

## 四、仓库自检（执行机，非分层证据计数）

- `python -m pytest skills/_shared/tests -q` → 146 passed
- `check_skill_contracts.py` / `check_norms.py .` / `check_verification_pipeline.py` / `check_skill_copy_sync.py` → 均 exit=0
- `skills/and-host-govern/tests/*.test.ps1`（10 个文件，Windows-only 补充套件）→ 613 断言 0 失败
- `openspec validate add-host-govern-skill --strict` → valid

> 本机 PowerShell 套件无合法 `carrier` 声明，按 `deploy/project.yaml` 不进 `summary.json` 计数，仅作附加产物记录。

## 五、场景覆盖核对（归档前）

本 change 声明 `skip_specs: true`，无可行为契约（无 delta specs）→ 按 `norms/AGENTS-test.md` §4.2「无行为契约的单位记不适用」，**不适用**。其余携带 change 的场景覆盖核对归 `and-feature-admit` 归档时执行。

**最后更新**：2026-11-01
**版本**：1.0
