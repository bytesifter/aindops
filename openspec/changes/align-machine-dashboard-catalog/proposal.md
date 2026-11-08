# Proposal

## Why

101 与 115 由**同一套供给脚本**产出展示面，实测却给出不一致的看板集合与不可辨识的命名：

- `1860-node-exporter-full` 在 101 为 31 面板 / version 101、在 115 为 28 面板 / version 105，而上游已到 r46 —— 因为 `prepare-monitor.sh` 取 `revisions/latest`，同一脚本随时间与机器漂移。
- 5 张看板全部落在 Grafana 空 folder（`configure-monitor.sh` 的 provider 写 `folder: ''`），标题混排上游英文（`Node Exporter Full` / 全小写 `kube-state-metrics-v2` / 路径式 `Kubernetes / Compute Resources / Node (Pods)`）与自产中文 `AndOps · …`；uid 三套制式（grafana.com 数字 id、`garysdevil-…`、哈希）；标题不含机器维度，两台机器同名同 uid。
- `dev-notes/test-reports/upgrade-buildkit-and-realign-gc-policy/upgrade-report.md` 写「AndOps · 构建级观测，4 面板」，代码实为「AndOps · 构建级指标（buildkitd 原生），6 面板」。

后果：人无法从界面判断一张看板属于谁、来自哪里、对应上游哪个版本、是哪台机器的；同一脚本不可复现同一展示面；报告与产物不能互证。数据面为何空白属另一变更（判据与采集面重建），本变更只解决**命名与目录体系**的可辨识性与可复现性。

## What Changes

- **规范**：`skills/and-machine-manage/references/machine-standards.md` §4.12 增补「整机看板命名与归属」条款（folder / uid / 标题 / tags / 机器维度 / 来源标注 / 文件名）；§4.13 现行「固定 uid / title」改为指针引用 §4.12，消除同一主题两处各说一半。
- **清单单一定义**：新增 `skills/and-machine-manage/scripts/lib/monitor-dashboards.lib.sh`，以一张表定义 5 张看板的 `id | slug | uid | 标题 | 来源`；`prepare-monitor.sh` 与 `configure-monitor.sh` 共用该表（由 `provision.sh` 前置到两个 monitor payload，与 `teardown.lib.sh` 同法）。
- **上游版本固定**：`machine:` 段新增 `grafana_dashboard_revisions`（`1860:46,13332:12,16367:1`），并入 `AM_MACHINE_ENV_KEYS`；`prepare-monitor.sh` 改按 `/revisions/<rev>/download` 下载，缓存键改为 `<id>-r<rev>.json`，[禁止] 再出现 `latest`。
- **provisioning 归一**：dashboards provider 的 `folder` 由 `''` 改为 `AndOps`；上游 JSON 写入前用 `jq` 统一改写 `uid` / `title` / `tags` / `description`（原名与来源、revision、机器写入 `description`）；自产两件沿用 `andops-*` uid 并统一标题。
- **迁移**：写入前清空 `GRAFANA_DASHBOARDS_DIR` 的旧 JSON，等一个 provisioning 周期后再写新集合，避免 uid 变更后旧看板成为孤儿。
- **文档**：`upgrade-report.md` 的看板清单按清单表校正；此后报告[必须]引用清单表结论而非手写面板数。

**BREAKING**：全部看板的 uid 与标题变更，Grafana folder 由 General 变为 `AndOps`；已手工保存的同名看板不会被自动合并，需按迁移步骤清空后重建。

## Capabilities

本项目 `openspec/` 仅作变更工作台、不设 specs（`AGENTS.md` §六.9），故本 change 在 `.openspec.yaml` 记 `skip_specs: true`，行为规则正文落在 `skills/and-machine-manage/references/machine-standards.md`（§4.12 / §4.13），不在 openspec 下产出 spec delta。

## Impact

- `skills/and-machine-manage/scripts/lib/monitor-dashboards.lib.sh`（新增）
- `skills/and-machine-manage/scripts/lib/common.sh`（`AM_MACHINE_ENV_KEYS` 增键）
- `skills/and-machine-manage/scripts/provision/provision.sh`（两个 monitor payload 前置清单表）
- `skills/and-machine-manage/scripts/provision/prepare-monitor.sh`（固定 revision）
- `skills/and-machine-manage/scripts/provision/configure-monitor.sh`（folder / uid / title / tags / 迁移）
- `skills/and-machine-manage/references/machine-standards.md`（§4.12 增补、§4.13 指针化）
- `norms/agents-defaults.yaml`（`machine.grafana_dashboard_revisions`）
- `skills/and-machine-manage/tests/dashboard-catalog.test.sh`（新增）
- `dev-notes/test-reports/upgrade-buildkit-and-realign-gc-policy/upgrade-report.md`
- `.opencode/skills/and-machine-manage/`（`and update` 分发副本）
- 目标机：`/etc/grafana/provisioning/dashboards/dashboards.yaml`、`/var/lib/grafana/dashboards/*.json`、`/var/cache/andops-prep/dashboards/`
