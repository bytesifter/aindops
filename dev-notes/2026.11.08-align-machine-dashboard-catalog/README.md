# 迭代：align-machine-dashboard-catalog（整机看板命名与目录归一）

本迭代解决 101 / 115 两机监控展示面的可辨识性与可复现性：命名七要素（folder `AndOps` / uid `andops-*` / 标题 `AndOps · <中文主题>` / tags 五项 / description 溯源 / `<uid>.json` 文件名）、上游 revision 固定（`1860:46,13332:12,16367:1`）、看板清单单一定义（`monitor-dashboards.lib.sh` 一张表两端消费）、迁移「清空 → 等一个周期 → 重写」不留孤儿。数据面空白属另一变更（`rebuild-machine-monitoring-data`），不在本迭代范围。

## 产物索引

- 三件套：`requirements.md`（R-1~R-8 判据摘要）/ `design.md`（D1-D7 决策摘要）/ `test-plan.md`（层表态 + 通过标准）
- 测试证据：`test-reports/`（latest 四层 + runs 留档；qualify-report、consistency-report、host-verify 真机取证）
- 落地契约：`../../openspec/changes/align-machine-dashboard-catalog/`（proposal / design / tasks）
- 行为规则唯一权威：`../../skills/and-machine-manage/references/machine-standards.md` §4.12 / §4.13

> 布局迁移说明：本迭代原为旧布局（`dev-notes/{proposals,requirements,test-plans}/align-machine-dashboard-catalog/README.md`），2026-11-08 admit 迁移至新布局（迭代目录 + 三件套，受理日命名 `2026.11.08` = proposal 首次提交日），`git mv` 保留历史，内容零改写（仅互引路径同步与骨架小节对齐）。

**分支**：feature/align-machine-dashboard-catalog
**批次**：2026.11.08

**最后更新**：2026-11-08
