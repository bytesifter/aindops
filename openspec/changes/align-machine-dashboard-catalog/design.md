# Design

> 动机见 `proposal.md`；行为正文的唯一权威是 `skills/and-machine-manage/references/machine-standards.md`（§4.12 / §4.13），本文件只记录**技术取舍**。

## Context

塑造本设计的现状（2026-11-07 实测 101 / 115）：

- **下载面**：`prepare-monitor.sh` 用 `https://grafana.com/api/dashboards/<id>/revisions/latest/download`，缓存到 `${CACHE_DIR}/dashboards/<id>-<slug>.json`；三张上游看板的 id 与 slug 硬编码在下载循环里。
- **provisioning 面**：`configure-monitor.sh` 固定 provider `folder: ''`（General），`cp -f` 缓存 JSON 到 `/var/lib/grafana/dashboards/`，再以 heredoc 生成两张自产看板（`andops-observability` / `andops-buildkit`）。
- **流转面**：机器域值经 `AM_MACHINE_ENV_KEYS`（`scripts/lib/common.sh`）→ `am_machine_env_prefix` → `provision.sh` 的 `AM_EXPORT` 到达目标机；新键只需在 `AM_MACHINE_ENV_KEYS` 登记一次（两条转发链共用同一键表）。
- **载荷面**：`provision.sh` 已用前置 lib 的方式拼 payload（`<(cat "${SCRIPT_DIR}/../lib/teardown.lib.sh"; …)`），可复用同一手法给两个 monitor payload 前置共享清单表。
- **漂移证据**：101 的 `1860` 为 31 面板 / version 101，115 为 28 面板 / version 105，上游 r46；两台 uid 与标题完全相同、folder 相同、均无机器标识。
- **约束**：供给脚本必须幂等、零下载（configure 段）；值来源唯一（`agents-defaults.yaml`）；[禁止] 在脚本内写死可迭代版本默认值。

## Goals / Non-Goals

**Goals**

- 5 张看板在**任何机器**上得到同一套：folder、uid、标题、tags、文件名、上游 revision。
- 上游 revision 成为**可迭代默认值**（单一来源），不再随下载时刻漂移。
- 看板自带机器维度与来源标识，使导出 JSON / 截图 / 报告可辨识归属。
- 迁移不需要 Grafana admin API（实测 `admin/admin` 401，不可依赖）。

**Non-Goals**

- 不改任何面板查询、指标口径与采集面（数据为何空白属 `rebuild-machine-monitoring-data`）。
- 不决定看板**成员资格**（如 `16367` 依赖 kube-prometheus recording rules，是否下线由数据面变更决定）。
- 不改 Grafana 版本、数据源、`check.sh` 就绪判定。
- 不引入 Grafana HTTP API 写路径。

## Decisions

### D1 · 命名面单一定义：folder `AndOps` + `andops-*` uid + 中文标题

| 来源 | grafana.com id | uid | 标题 |
|---|---|---|---|
| 上游 | 1860 | `andops-node` | `AndOps · 节点资源总览` |
| 上游 | 13332 | `andops-kube-state` | `AndOps · 集群对象与配额` |
| 上游 | 16367 | `andops-kube-compute` | `AndOps · 节点容器资源` |
| 自产 | — | `andops-observability` | `AndOps · 算力占用（整机 / 容器 / 执行器）` |
| 自产 | — | `andops-buildkit` | `AndOps · 构建级指标` |

- 文件名 = `<uid>.json`，不再携带 grafana.com id / slug。
- tags 固定五项：`andops`、`machine`、`source:<upstream|generated>`、`domain:<node|kube|compute|usage|build>`、`machine:<HOST>`。
- `description` 承载人可读溯源：上游件写 `机器 <HOST> · 上游 grafana.com <id>（<原名>）r<rev>`；自产件写 `机器 <HOST> · 供给生成（采集项: …）`。上游英文原名保留在 description，不从界面消失。

**替代**：保留上游 uid、只改标题 —— 迁移零成本，但 uid 仍三套制式，与「统一 uid」诉求冲突。**替代**：按机器分 folder（`AndOps/<HOST>`）—— 每台机器各自一个 Grafana 实例，folder 内不会出现两台机器，分机器反而制造无意义的层级。

**理由**：机器维度用 tag + description 表达即可辨识导出物；folder 只承担「AndOps 自有监控」这一个语义。

### D2 · 上游 revision 固定为机器域默认值

新增 `machine.grafana_dashboard_revisions`，值形如 `1860:46,13332:12,16367:1`，并入 `AM_MACHINE_ENV_KEYS`（→ `GRAFANA_DASHBOARD_REVISIONS`）。`prepare-monitor.sh` 依此拼 `/revisions/<rev>/download`，缓存文件改为 `<id>-r<rev>.json`（revision 进缓存键，升 revision 不会命中旧缓存）。id 在键串里缺失时 fail-fast，提示指向该默认值键。

**替代**：继续 `latest` —— 正是本变更要消除的漂移源。**替代**：把 revision 写进清单表 —— 会让「可迭代默认值」出现第二处来源，违反 `AGENTS.md` §六.5。

### D3 · 清单表随 payload 分发，避免两处硬编码

新增 `scripts/lib/monitor-dashboards.lib.sh`，内容为一张 `source|id|slug|uid|title` 表；`provision.sh` 在 `prepare-monitor` / `configure-monitor` 两个 payload 前统一前置该 lib（与 `teardown.lib.sh` 同法）。`prepare` 只消费 `source=upstream` 行；`configure` 消费全部行。

**替代**：两张表分别写在两个脚本里 —— 现状正是如此，id/slug 在 prepare、uid/title 在 configure，靠人同步。**替代**：新增独立清单文件再单独传输 —— 需要扩展 payload 机制，收益与前置 lib 相同。

### D4 · 迁移用「清空 → 等一个 provisioning 周期 → 重写」

`configure-monitor.sh` 写入前 `rm -f "${GRAFANA_DASHBOARDS_DIR}"/*.json`，等待 `updateIntervalSeconds`（10s）加余量（≥12s），再写入新集合。依据：provider `disableDeletion: false`，文件移除即删除对应 dashboard；uid 变更则必须让旧记录先消失，否则 DB 里会留下无法被任何文件管理的孤儿。

**替代**：Grafana HTTP API 删除旧 uid —— 实测 admin 凭据不可用（401），且引入凭据依赖。**替代**：保留旧文件名、只改内容 —— uid 变更后 Grafana 会当成新 dashboard，旧记录照样残留。

**代价**：每次供给看板有约 12 秒不可见窗口。供给是断点续跑的基础设施动作，可接受；写入完成后以文件清单 + 人工打开复核验收。

### D5 · 上游 JSON 改写用 `jq`，不手工拼 JSON

下载件在写入前执行 `jq` 改写 `uid` / `title` / `tags` / `description`（保留其余字段原样），`configure` 段 apt 依赖追加 `jq`。

**替代**：`sed` 替换字段 —— 面板 JSON 里同名键可能重复出现，字符串级替换易误伤。**替代**：Python —— 目标机无保证。

### D6 · 自产看板只改标题，不改查询

`andops-observability` 原标题「消费者占用与端点」漏掉面板 1 的整机 CPU，改为「算力占用（整机 / 容器 / 执行器）」；`andops-buildkit` 标题收敛为「构建级指标」（「buildkitd 原生」移入 description）。面板级命名（如「采集端点存活」只查 5 个 job，掩盖 6 个已死 K8s target）与查询覆盖面[禁止]在本变更内改 —— 它们会改变红绿语义，属数据面变更。

### D7 · 一致性由测试守住，而不是靠文档

新增 `tests/dashboard-catalog.test.sh`，断言：清单表 5 行且 uid 唯一、uid 全部 `andops-` 前缀、标题全部 `AndOps · ` 前缀、上游每行 id 在 `grafana_dashboard_revisions` 中有 revision、两个脚本与 lib 中不出现 `revisions/latest`、provider `folder` 为 `AndOps`。

**理由**：A 类问题的本质是「同一语义存在多个事实来源」；测试是唯一能阻止它再次分裂的机制。

## Risks / Trade-offs

| 风险 | 缓解 |
|---|---|
| uid 变更后旧 dashboard 残留为孤儿 | D4 清空 + 等一个周期；验收时比对 Grafana 文件清单与 5 个预期 uid |
| 每次供给约 12 秒看板不可见，被误判为「监控坏了」 | 在 `configure-monitor` 日志中明确打印「迁移窗口」；供给后复核，不纳入就绪判定 |
| 上游 revision 固定后，上游新版本不再自动跟进 | 这是有意取舍：升级 revision 是一次显式改动（改默认值键 + 回归），不是静默漂移 |
| `jq` 缺失导致上游件未被改写 | `configure` 段 apt 安装 `jq`，缺失即 die（与现有依赖同一处理） |
| 上游看板内部引用自身 uid（如面板链接） | 本次 5 件无跨看板 uid 引用；改写后用 Grafana 打开复核 |
| 清单表与自产 heredoc 的 uid/title 再次漂移 | D7 测试断言；self-generated 两件的 uid/title 也须落在清单行上 |

## Migration Plan

1. 落 `machine.grafana_dashboard_revisions` 与 `AM_MACHINE_ENV_KEYS` 新键。
2. 落清单 lib + `provision.sh` 前置；改 `prepare-monitor.sh` 为固定 revision。
3. 改 `configure-monitor.sh`：folder / jq 改写 / 清空重写 / 自产标题。
4. 更新 `upgrade-report.md` 面板清单为「6 面板」并注明清单表权威。
5. 分发副本（`and update`）→ 真机 101 / 115 重跑监控供给。
6. 验收：两台 Grafana 的 folder 均为 `AndOps`、5 个 uid 与标题一致、上游件 description 含正确 revision、缓存中仅 `-r46` / `-r12` / `-r1`。
7. 回滚：退代码 + 重跑供给，看板恢复旧 uid（旧 dashboard 记录已删，需重新出现，属可接受回滚面）。

## Open Questions

- `16367` 是否应留在清单：它依赖 kube-prometheus recording rules（如 `node_namespace_pod_container:container_cpu_usage_seconds_total:sum_irate`），即使补 cAdvisor 也无法出图。**成员资格决定权归 `rebuild-machine-monitoring-data`**；本变更先对其定名与固定 revision，删除只需删清单行。
