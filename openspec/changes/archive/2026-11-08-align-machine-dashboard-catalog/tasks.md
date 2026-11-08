# Tasks

## 1. 规范与默认值

- [x] 1.1 在 `skills/and-machine-manage/references/machine-standards.md` §4.12 增补「整机看板命名与归属」条款，覆盖 folder / uid / 标题 / tags / 机器维度 / 来源标注 / 文件名七要素；§4.13 现行「固定 uid / title」改为指向 §4.12 的指针。验证：`grep` 确认 §4.13 不再自述命名规则、§4.12 七要素逐条可查，且无与 §4.13 强度不一的重复表述。
- [x] 1.2 在 `norms/agents-defaults.yaml` 的 `machine:` 段新增 `grafana_dashboard_revisions: "1860:46,13332:12,16367:1"`，并在 `scripts/lib/common.sh` 的 `AM_MACHINE_ENV_KEYS` 登记 `GRAFANA_DASHBOARD_REVISIONS`。验证：`skills/and-machine-manage/tests/machine-env-prefix.test.sh` 补断言该键后通过（`bash skills/and-machine-manage/tests/machine-env-prefix.test.sh`）。

## 2. 清单表与分发

- [x] 2.1 新增 `skills/and-machine-manage/scripts/lib/monitor-dashboards.lib.sh`，用一张 `source|id|slug|uid|title` 表定义 5 张看板（上游 3 行 + 自产 2 行），并按 design D1 填入 uid 与中文标题。验证：`bash -n` 语法通过；脚本内自检输出行数为 5、uid 唯一且均以 `andops-` 开头。
- [x] 2.2 在 `scripts/provision/provision.sh` 对 `prepare-monitor` 与 `configure-monitor` 两个 payload 前置该 lib（与 `teardown.lib.sh` 同一手法），不新增第三个转发点。验证：`skills/and-machine-manage/tests/prepare-configure-contract.test.sh` 通过；本地构造 payload 拼装并确认 lib 内容出现在两个脚本之前一次且仅一次。

## 3. 下载面（固定 upstream revision）

- [x] 3.1 改 `prepare-monitor.sh`：按 `GRAFANA_DASHBOARD_REVISIONS` 拼 `/revisions/<rev>/download`，缓存键改为 `<id>-r<rev>.json`，[禁止] 出现 `revisions/latest`；上游行从清单表读取，不再硬编码 id/slug。验证：新增 `tests/dashboard-catalog.test.sh` 断言脚本与 lib 中 grep 不到 `revisions/latest`；在本地用假 `curl` 桩跑下载段，确认落盘文件名带 `-r<rev>`。
- [x] 3.2 revision 在键串中缺失时 fail-fast，并给出指向 `machine.grafana_dashboard_revisions` 的可操作提示。验证：单测中以空键运行 prepare 下载段，期望非零退出且 stderr 含该键名。

## 4. provisioning 面（归一与迁移）

- [x] 4.1 `configure-monitor.sh` 的 dashboards provider 改为 `folder: 'AndOps'`，apt 依赖追加 `jq`（缺失即 die）。验证：`grep` 确认 provider `folder` 为 `AndOps`；`tests/dashboard-catalog.test.sh` 断言 folder 与 `jq` 依赖存在。
- [x] 4.2 上游 JSON 写入前用 `jq` 改写 `uid` / `title` / `tags` / `description`（description 含机器、上游 id、原名、revision），文件名落为 `<uid>.json`。验证：对真实缓存样本跑一次 `jq` 改写，用 `jq` 回读断言四字段正确且其余面板字段未变。
- [x] 4.3 实现 D4 迁移：写前清空 `GRAFANA_DASHBOARDS_DIR` 的旧 JSON，等 ≥12s 再写新集合，并在日志中明示迁移窗口。验证：在 101 上跑供给，`/var/lib/grafana/dashboards` 只剩 5 个 `<uid>.json`；日志含迁移窗口提示。
- [x] 4.4 自产两件按 design D6 改标题：`andops-observability` → `AndOps · 算力占用（整机 / 容器 / 执行器）`，`andops-buildkit` → `AndOps · 构建级指标`（「buildkitd 原生」移入 description）；面板查询[禁止]改动。验证：`tests/dashboard-catalog.test.sh` 断言清单行与生成物 uid/title 一致；`git diff` 确认 `panels[].targets[].expr` 无变化。

## 5. 文档对齐

- [x] 5.1 修正 `dev-notes/test-reports/upgrade-buildkit-and-realign-gc-policy/upgrade-report.md` 第 147–149 行：标题改为「AndOps · 构建级指标」、面板数改为 6（含 p95 与平均耗时），并注明「看板清单权威 = `scripts/lib/monitor-dashboards.lib.sh`」。验证：`grep` 该文件不再出现「4 面板」与「AndOps · 构建级观测」。

## 6. 集成与真机验证

- [x] 6.1 运行 `and update` 刷新 `.opencode/skills/and-machine-manage/` 分发副本。验证：仓库 `skills/` 与 `.opencode/skills/` 对本次改动文件 `diff` 无差异。
- [x] 6.2 在 101 与 115 上重跑监控供给（`ensure-monitor`）。验证：两台 Grafana 的 5 个 uid、标题、folder（`AndOps`）、tags 完全一致；上游件 description 的 revision 分别为 46 / 12 / 1；`/var/cache/andops-prep/dashboards/` 仅含 `-r46` / `-r12` / `-r1` 结尾的文件。
- [x] 6.3 回归监控就绪判定：`check.sh` 的「监控:prometheus / node_exporter / grafana-server」与三个端口项仍 PASS（本变更不改判定口径）。验证：两台执行 check，监控相关项全 PASS。

## Workflow follow-up

- 按 `norms/AGENTS-test.md` 产出本变更的测试报告，落 `dev-notes/test-reports/align-machine-dashboard-catalog/`。
- 变更归档前完成 `and-feature-qualify` 的准出流程。
