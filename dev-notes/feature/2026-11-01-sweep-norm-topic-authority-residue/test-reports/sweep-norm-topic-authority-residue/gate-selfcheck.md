# 门禁自证与分层证据（sweep-norm-topic-authority-residue）

本文件记录 `and-feature-qualify` 步骤 7-10 的产物事实：分层测试证据、门禁自证结果、与上一轮证据的同构对照。

## 一、分层证据（目标机 192.168.56.101，经入口 `deploy/deploy.sh test --layer`）

- **代码指纹**：`07099e7e3ab3b7a2dc3fecd9b1105d5aff9d1629c000e958dda2f1e2dad687d8`
- **证据目录**：`dev-notes/test-reports/sweep-norm-topic-authority-residue/latest/`
- **runs**：`20261101-180853`（unit/andops）、`20261101-180914`（unit/cli）、`20261101-181017`（systest）、`20261101-181110`（e2e）

| 层 | 被测单位 | 结果 | 用例 | 载体 |
|----|----------|------|------|------|
| unit | andops | pass | 165/165 | shared-runner |
| unit | cli | pass | 98 passed + 2 skipped | shared-runner |
| systest | andops | pass | 17/17 | shared-runner |
| e2e | （项目一份） | pass | — | — |

义务覆盖 = Σ 各单位层标志数（andops 2 + cli 1）+ 1 份 e2e = **4/4**，与 `deploy/project.yaml` 的 `test_units` 声明一致；测试计划表态段三层全 `needed`（`dev-notes/test-plans/sweep-norm-topic-authority-residue/README.md`），证据无缺位。

## 二、与上一轮证据的同构对照

| 项 | 上一轮（2026-10-27） | 本轮（2026-11-01） | 说明 |
|----|---------------------|--------------------|------|
| 树指纹 | `6ddde48…` | `07099e7…` | 上一轮因 merge master（`7881ba3`）失效 |
| unit/andops | 148 | 165 | master 合入 `declare-test-activation-and-carrier` 的门禁表态段测试后用例数自然增长 |
| unit/cli | 98 + 2 skipped | 98 + 2 skipped | 一致 |
| systest/andops | 17 | 17 | 一致 |
| e2e | pass | pass | 同构全动词演练 |
| 测试计划 | 无（机制未存在） | 三层全 `needed` | 机制到位后补齐，`b8a1740` |

## 三、门禁自证（本分支仍为档位语义）

```text
python skills/_shared/worktree_merge_check.py --dir . --change sweep-norm-topic-authority-residue
→ allowed: true / reasons: []
  per_layer: unit=pass, systest=pass, e2e=pass
  task_completeness: 19/19（含收口补漏任务 6.1）
  tier: 2
```

- 本分支基于 master `dd92bb3`，门禁仍输出 `tier` 字段（`rekey-test-evidence-and-retire-tier` 未合入）；档位语义不影响本分支判定（计划表态段 + 指纹对账均已生效）。rekey 合入后主干语义切换，本分支证据按指纹寻址仍然可消费。
- **树指纹 = 证据指纹**（`07099e7…`）：收口补漏（`:146` 锚修正 `60e3bd1`）发生在分层测试之前，被证据指纹覆盖。

## 四、判定耗时

| 次序 | 耗时 |
|------|------|
| 1 | 108 ms |
| 2 | 133 ms |
| 3 | 105 ms |

全部 < 1 秒阈值。

## 五、仓库自检（执行机，非分层证据计数）

- `check_norms.py .` → exit=0（0 findings，含 `:146` 锚修正后复跑）
- `check_skill_contracts.py` → exit=0
- `openspec validate sweep-norm-topic-authority-residue --strict` → valid

## 六、场景覆盖核对（归档前）

本 change 声明 `skip_specs: true`，无可行为契约（零 delta specs）→ 按 `norms/AGENTS-test.md` §4.2「无行为契约的单位记不适用」，**不适用**。

**最后更新**：2026-11-01
**版本**：1.0
