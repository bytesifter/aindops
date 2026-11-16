# 迭代测试计划：wire-session-ops

```markdown
# 迭代测试计划：wire-session-ops

- 分支：feature/wire-session-ops
- 批次：2026.11.16

## 覆盖取舍

- 本轮是契约 / skill 标准 / 报告模板 / 文档投影迭代：改动面全部可用文本断言与既有守卫在 unit 层覆盖（新增 `test_session_ops_wiring.py` 12 条 + 既有 438 套件回归 + 四个 checker），覆盖 R-1 / R-2 / R-3 / R-4 / R-5 / R-6。
- 不触及 `deploy/deploy.sh`、目标机对象或集群派生面，故 systest / e2e not_needed；不新增运行时产物。
- 插件自身行为（工具参数 / 拒绝分支）由 dsh-plugins 仓自测，不在本迭代重复。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "契约文本断言、生命周期 A/B 闭包、报告模板与既有 438 套件全部本地可判定"
  - layer: systest
    stance: not_needed
    reason: "无入口 runtime / 集群依赖改动；本轮不触及 deploy 与目标机对象"
  - layer: e2e
    stance: not_needed
    reason: "不部署目标环境；无跨服务行为变化"
```

## 通过标准

- R-1 / R-2：`test_session_ops_wiring.py` 中能力槽位、A/B 表与两个 skill 标准断言通过
- R-3 / R-4：治理报告取值与 tidy「只归档」断言通过
- R-5 / R-6：`python -m pytest skills/_shared/tests -q` ≥438 passed / 0 failed；`check_contracts.py` / `check_lifecycle_object_list.py` / `check_skill_contracts.py` / `check_skill_copy_sync.py` 全部 rc=0
```
