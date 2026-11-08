# 迭代测试计划：restore-executor-quota-and-dash-idle-semantics

- 分支：feature/restore-executor-quota-and-dash-idle-semantics
- 批次：2026.11.08

## 覆盖取舍

本轮混合型迭代：供给脚本表达层（shell heredoc）+ 机器域恢复 + 验证证据。分层测试载体义务按声明面 `deploy/project.yaml` `test_units` 对账（andops：unit+systest / cli：unit，义务 = 2 unit + 1 systest + 1 e2e = 4 份）：unit 层激活（全仓回归锁 + 声明面 static_checks shell-syntax，新增 `skills/and-machine-manage/tests/dashboard-idle-semantics.test.sh` 落入其 glob）；systest / e2e 显式豁免（本轮未改 deploy 入口 / 声明面 / 运行时契约，零工作负载项目，集成回归锁由 admit master 集成验证承载，三层全跑不因单分支轮次收窄）。

变更专属验证面（R-1 至 R-5 的机侧断言、Prometheus 直查、空闲窗口实测）不属分层测试载体义务，已随 apply 阶段执行并先行落盘于迭代 `test-reports/`（report.md + raw/ 三份原始件），qualify 引用复核——本计划随迭代三件套补齐落盘（产出时机不限定，门禁只认时刻快照，`norms/AGENTS-docs.md` §1.8）。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: 本轮改供给脚本表达层（configure-monitor.sh）并新增 shell 守卫测试，单元套件是全仓回归锁（引擎与守卫随分支树复跑，防守卫契约漂移）；声明面 static_checks shell-syntax 挂 andops unit 载体必跑（新增 tests/dashboard-idle-semantics.test.sh 落入其 glob）
  - layer: systest
    stance: not_needed
    reason: 本轮未改部署入口 / 声明面 / 运行时契约（deploy 与 cli 零改动），系统内集成行为无新增风险面；集成回归锁由 admit master 集成验证承载
  - layer: e2e
    stance: not_needed
    reason: 零工作负载项目，本轮改动不触及 deploy 入口与集群契约，环境承载的用户场景无新增风险面；集成回归锁由 admit master 集成验证承载
```

## 通过标准

- unit（R-3 回归锁）：`test --layer unit --app andops` 与 `--app cli` rc=0 且 `summary.json` counts.failed=0、`code_fingerprint` 匹配本轮被测树；shell-syntax（声明面静态检查，独立于表态）rc=0，证据缺失即阻断。
- 变更专属验证面（R-1 / R-2 / R-4 / R-5，apply 已留痕、qualify 复核引用）：`dashboard-idle-semantics.test.sh` 全 PASS 且负向注入被拒；oneshot active、`cpu.max = 400000 100000`、巡检 §4.11 PASS；`sum(buildkit_builds_total)` > 0 且 executor 序列与 cgroup `usage_usec` 一致；空闲期 P3/P4 NaN、P5 显示累计值、兜底线 0 条序列。
- 豁免层：systest / e2e not_needed（理由见分层表态），不产生证据义务。

> 改名留痕：本迭代目录原为月粒度命名 `2026.11-restore-executor-quota-and-dash-idle-semantics`，2026-11-08 admit 按 `adjust-iteration-batch-granularity` 之后的日粒度规范改为受理日命名 `2026.11.08-restore-executor-quota-and-dash-idle-semantics`（proposal 首次提交日实测 84f1ae6），`git mv` 保历史，内容零改写。
