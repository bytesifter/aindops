# 迭代需求：align-machine-dashboard-catalog（整机看板命名与目录归一）

## 背景

101 与 115 由**同一套供给脚本**产出监控展示面，实测却给出不一致的看板集合与不可辨识的命名：

- `1860-node-exporter-full` 在 101 为 31 面板 / version 101、在 115 为 28 面板 / version 105，而上游已到 r46——`prepare-monitor.sh` 取 `revisions/latest`，同一脚本随时间与机器漂移。
- 5 张看板全部落在 Grafana 空 folder（`configure-monitor.sh` 写 `folder: ''`），标题混排上游英文与自产中文；uid 三套制式（grafana.com 数字 id、`garysdevil-…`、哈希）；标题不含机器维度，两台机器同名同 uid。
- 报告 `dev-notes/test-reports/upgrade-buildkit-and-realign-gc-policy/upgrade-report.md` 写「4 面板」，代码实为 6 面板。

后果：人无法从界面判断一张看板属于谁、来自哪里、对应上游哪个版本、是哪台机器的；同一脚本不可复现同一展示面；报告与产物不能互证。数据面为何空白属另一变更（`rebuild-machine-monitoring-data`），本迭代只解决**命名与目录体系**的可辨识性与可复现性。

## 需求清单

| 编号 | 需求 |
|------|------|
| R-1 | 整机看板命名与归属七要素 |
| R-2 | 上游 revision 固定为可迭代默认值 |
| R-3 | 看板清单单一定义 |
| R-4 | provisioning 归一与上游件改写 |
| R-5 | 迁移不留孤儿 |
| R-6 | 报告与产物互证 |
| R-7 | 双机一致性与监控就绪回归 |
| R-8 | 三方案与证据纪律 |

## 优先级

| 编号 | 优先级 |
|------|--------|
| R-1 | 高 |
| R-2 | 高 |
| R-3 | 高 |
| R-4 | 高 |
| R-5 | 高 |
| R-6 | 中 |
| R-7 | 高 |
| R-8 | 中 |

## 判据摘要

- R-1：folder 统一 `AndOps`；uid 统一 `andops-*`；标题统一 `AndOps · <中文主题>`；tags 固定 `andops` / `machine` / `source:<upstream|generated>` / `domain:<域>` / `machine:<HOST>`；`description` 承载人可读溯源（上游 id、英文原名、revision、机器）；文件名 `<uid>.json`。规则正文只落 `skills/and-machine-manage/references/machine-standards.md` §4.12，§4.13 只作指针
- R-2：`norms/agents-defaults.yaml` 的 `machine.grafana_dashboard_revisions`（`1860:46,13332:12,16367:1`）为唯一来源；`AM_MACHINE_ENV_KEYS` 登记 `GRAFANA_DASHBOARD_REVISIONS`；下载走 `/revisions/<rev>/download`，缓存键 `<id>-r<rev>.json`；全仓 [禁止] 出现 `revisions/latest`；键串缺 id 时 fail-fast 并提示该键
- R-3：新增 `scripts/lib/monitor-dashboards.lib.sh` 一张表定义 5 行（`source|id|slug|uid|title`）；`prepare-monitor` 只消费上游行、`configure-monitor` 消费全部行；两脚本共表，[禁止] 各自硬编码 id/slug/uid/title
- R-4：provider `folder: 'AndOps'`；apt 依赖含 `jq` 且缺失即 die；上游 JSON 写入前用 `jq` 改写 `uid` / `title` / `tags` / `description` 并落 `<uid>.json`；面板查询 `panels[].targets[].expr` 零改动；自产两件 uid 不变、标题改为「AndOps · 算力占用（整机 / 容器 / 执行器）」「AndOps · 构建级指标」
- R-5：写前清空 `GRAFANA_DASHBOARDS_DIR` 的旧 JSON，等 ≥12s（provider `updateIntervalSeconds` 10s + 余量）再写新集合；日志明示迁移窗口；验收时 Grafana 统一存储（`resource` 表）恰含 5 条看板、无旧 uid 残留
- R-6：`upgrade-report.md` 改正为「AndOps · 构建级指标」/6 面板，并注明看板清单权威 = `scripts/lib/monitor-dashboards.lib.sh`；此后报告引用清单表结论而非手写面板数
- R-7：101 与 115 重跑 `ensure-monitor` 后 5 个 uid / 标题 / folder / tags 一致（仅 `machine:<HOST>` 按设计不同）；上游件 description 的 revision 分别为 46 / 12 / 1；缓存目录仅含 `-r46` / `-r12` / `-r1`；`check.sh` 的 prometheus / node_exporter / grafana-server 与 9090 / 9100 / 3000 端口项仍 PASS
- R-8：三方案（本目录 / proposals / test-plans）在准出时刻齐备且互引（本条为补课落盘）；改动命中 `skills/` → `local_copy_sync.py` 同步副本且 `check_skill_copy_sync.py` 0 处不一致；分层证据 `code_fingerprint` 与提交后的树一致
**可判定性自检（拒绝判据）**：

1. 清单漂移（同语义多来源）：`dashboard-catalog.test.sh` 断言 5 行 / uid 唯一 / uid 与标题前缀 / 上游 revision 可查 → 拒绝「两脚本各写一份表」。
2. 版本漂移：全仓 grep 不到 `revisions/latest`，缓存键带 `-r<rev>` → 拒绝「时间一漂看板就变」。
3. 迁移孤儿：真机文件清单 + Grafana `resource` 表逐条核对 → 拒绝「改了 uid 但旧记录还留着」。
4. 产物与报告矛盾：`upgrade-report.md` 不再出现「4 面板」与「AndOps · 构建级观测」→ 拒绝「报告手抄面板数」。

## 非目标

- 不改任何面板查询、指标口径与采集面（数据面空白属 `rebuild-machine-monitoring-data`）。
- 不决定看板成员资格（`16367` 依赖 kube-prometheus recording rules，去留由数据面变更决定）。
- 不改 Grafana 版本、数据源与 `check.sh` 就绪判定口径。
- 不引入 Grafana HTTP API 写路径（实测 `admin/admin` 401，不可依赖）。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属 |
|----------|----------|---------------|------|
| 使用 `and-machine-manage`（经 `and update` 分发）的项目 | 全部看板 uid 与标题变更、folder 由 General 变为 `AndOps`；已手工保存的同名看板不会被自动合并，须按迁移步骤清空后重建 | 是 | 由使用方项目自建 change 处置其存量看板；本迭代只负责供给面与迁移语义 |

后续数据面变更（`rebuild-machine-monitoring-data`）不在本迭代承接项内，另立 change。

## 引用关系

- 技术方案：`design.md`（D1–D7 决策摘要）
- 测试计划：`test-plan.md`（三层表态与 R 项覆盖）
- 落地层：`openspec/changes/align-machine-dashboard-catalog/`（proposal / design / tasks）
- 行为规则唯一权威：`skills/and-machine-manage/references/machine-standards.md` §4.12 / §4.13
- 三方案齐备判据：`norms/AGENTS-docs.md` §1.8

**最后更新**：2026-11-08
**版本**：1.0
