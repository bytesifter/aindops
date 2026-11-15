# 迭代测试计划：unify-lifecycle-object-list

```markdown
# 迭代测试计划：unify-lifecycle-object-list

- 分支：feature/unify-lifecycle-object-list
- 批次：2026.11.15

## 覆盖取舍

- 本轮是契约 / 检查器 / skill 标准迭代：机械面全部可用纯本地 unit 覆盖（checker 正负样例 + 契约解析 + 模板结构 + 既有 419 套件回归），不需要目标机集群与入口 runtime，故 systest / e2e not_needed。
- 报告结构回归沿用 `test_integration_report_template.py`；生命周期 checker 的负样例单测覆盖 R-5。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "checker 正/负样例、契约解析、模板结构、既有套件回归全部本地可跑"
  - layer: systest
    stance: not_needed
    reason: "无入口 runtime / 集群依赖改动；本轮不触及 deploy/deploy.sh 与目标机对象"
  - layer: e2e
    stance: not_needed
    reason: "本轮不部署目标环境；e2e 演练依赖的目标机供给与本轮改动正交"
```

## 通过标准

- unit：`python -m pytest skills/_shared/tests -q` 0 failed（≥425 passed）；`check_contracts.py` / `check_docs.py` / `check_skill_contracts.py` / `check_lifecycle_object_list.py` 全部 rc=0；`check_skill_copy_sync.py` rc=0
```

**最后更新**：2026-11-15
**版本**：0.1
