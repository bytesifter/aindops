# 测试计划：align-machine-dashboard-catalog

- 时间：2026-11-08
- 应用：andops（声明面 `deploy/project.yaml` 的 `test_units`：`andops`(unit+systest) / `cli`(unit)，测试义务 4 份；e2e 恒项目一份；另有静态检查 `shell-syntax`）
- 分支：`feature/align-machine-dashboard-catalog`
- 档位（profile）：delivery

## 决策摘要

本 change 的改动面全在**供给链**：清单表（新增 lib）→ 下载面（固定 revision + 缓存键）→ provisioning 面（folder / jq 改写 / 迁移窗口 / 自产标题）→ 规范与报告。判定风险集中在三处：

1. **清单漂移**——同一语义存在多个事实来源（prepare 的 id/slug 与 configure 的 uid/title）是本次要消除的病根；须用测试断言「单表被两端消费」，而不是靠文档纪律。
2. **版本漂移**——`revisions/latest` 一旦回潮，看板又随时间与机器漂移；须以词级断言（全仓无 `latest`）+ 缓存键形状（`-r<rev>`）双锁。
3. **迁移孤儿**——uid 全变后旧 dashboard 记录若不清空，会在 Grafana 统一存储里留下无文件管理的孤儿；须在真机上以文件清单 + `resource` 表核对。

清单表与脚本行为由 `skills/and-machine-manage/tests/dashboard-catalog.test.sh` 覆盖；真机一致性由 101 / 115 的 `ensure-monitor` 重跑覆盖；分层证据经标准入口在目标机产出。

```test-stances
layer_stances:
  - layer: unit
    stance: needed
  - layer: systest
    stance: needed
  - layer: e2e
    stance: needed
```

## 需求覆盖（R 项 → 层）

需求清单见 `../../requirements/align-machine-dashboard-catalog/README.md`；技术决策见 `../../proposals/align-machine-dashboard-catalog/README.md`（D1–D7）。

| 需求 | 覆盖层 | 覆盖点 |
|------|--------|--------|
| R-1 命名七要素 | unit / systest | `dashboard-catalog.test.sh` 断言 uid 唯一且全 `andops-` 前缀、标题全 `AndOps · ` 前缀、tags 五项、`<uid>.json` 文件名；`machine-standards.md` §4.12 七要素 + §4.13 指针化 |
| R-2 revision 固定 | unit / systest | `dashboard-catalog.test.sh` 断言 revision 键可解析、缓存键 `-r<rev>`、全仓无 `revisions/latest`、缺键 fail-fast；`machine-env-prefix.test.sh` 断言 `GRAFANA_DASHBOARD_REVISIONS` 已登记 |
| R-3 清单单一定义 | unit / systest | `dashboard-catalog.test.sh` 断言 5 行、两端消费同一 lib；`prepare-configure-contract.test.sh` 断言 payload 前置 lib 一次且仅一次 |
| R-4 provisioning 归一 | unit / systest | `dashboard-catalog.test.sh` 断言 provider `folder: 'AndOps'`、`jq` 依赖、真实形状样本改写后四字段正确且 `panels[].targets[].expr` 不变；自产两件 uid/title 与清单行一致 |
| R-5 迁移无孤儿 | unit / systest / e2e | 测试断言「清空 + ≥12s + 迁移窗口日志」；真机核对 `/var/lib/grafana/dashboards` 恰 5 个 `<uid>.json`、`resource` 表恰 5 条看板且无旧 uid |
| R-6 报告互证 | unit / systest | `dashboard-catalog.test.sh` 断言 `upgrade-report.md` 不再出现「4 面板」与「AndOps · 构建级观测」，且含清单表权威指针 |
| R-7 双机一致性 | systest / e2e | 101 / 115 的 `ensure-monitor` 重跑：uid / 标题 / folder / tags 一致（仅 `machine:<HOST>` 不同）、上游 description revision 46 / 12 / 1、缓存仅 `-r46` / `-r12` / `-r1`；`check` 的监控四项与三端口 PASS |
| R-8 三方案与证据纪律 | 全程 | 三方案先于取证提交；`local_copy_sync.py` 同步、副本 0 处不一致；证据指纹与提交后的树一致 |

## 分层映射与通过标准

| 层 × 被测单位 | stance | 通过标准 |
|---------------|--------|---------|
| 单元 × andops | needed | `skills/_shared/tests` 与 `skills/and-article-validate/tests` 的 pytest 全过（本轮不改其源码，回归锁）；零失败、无空理由跳过 |
| 单元 × cli | needed | `cli` 侧 `node --test` 全过（`npm ci` → `npm run build` 前置失败记 `not_executed`；本轮不改 `cli/` 源码，回归锁） |
| 系统内 × andops | needed | 共享 pytest 全过 + `skills/*/tests/*.test.sh` **全部套件 rc=0**（计数口径：套件）；其中本 change 新增/改写的套件：`dashboard-catalog.test.sh`（清单 / revision / 下载桩 / folder / jq / 迁移 / 自产 uid 与标题 / 真实形状改写）、`machine-env-prefix.test.sh`（新键登记）、`prepare-configure-contract.test.sh`（payload 前置 lib） |
| 端到端 × 项目 | needed | 经标准入口在目标机（`active` = 115）完成 `build → up → check → smoke → recycle` 全动词演练（幂等重入）+ 宿主侧入口契约测试；证据落 `latest/e2e/` |

## 覆盖取舍

- **数据面空白不在本 change 验证范围**：`16367` 依赖 kube-prometheus recording rules，即使 cAdvisor 修复也无法出图；其判定属 `rebuild-machine-monitoring-data`，本迭代只验命名与 revision 固定。
- **迁移孤儿不以 UI 截图取证**：以文件清单 + Grafana 统一存储（`resource` 表）逐条核对，两者都是机器可读证据；Grafana admin API 实测 401，不做 HTTP 取证。
- **101 的 3 项存量 FAIL 不属本 change**：`算力限额:buildkitd` / `GC策略:收敛`（10.72GB > 10GB）/ `自证:执行器指标` 为 101 自身债务，`--only ensure-monitor` 仍以非零退出；本 change 只判「监控四项与三端口 PASS」与看板集合一致，不以存量债务判红。
- **迁移窗口的 12 秒不可见**：属设计取舍（D4），不纳入就绪判定；以日志 + 写后复核验收。
- **静态检查不计入测试计数**：`bash -n`、`openspec validate`、`check_*.py` 按 `norms/AGENTS-test.md` §4.4 记附加检查（`latest/checks/`），不进 `summary.json` 的计数桶。

## 用例数变化

- 首轮（本 change 新增 `dashboard-catalog.test.sh`；`machine-env-prefix.test.sh` 增该键断言；其余 `skills/*/tests/*.test.sh` 为既有回归）。精确套件数与断言数由取证时 `summary.json` / `report.md` 记录。

**最后更新**：2026-11-08
**版本**：1.0
