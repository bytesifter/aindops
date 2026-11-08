# 迭代技术方案：align-machine-dashboard-catalog（决策摘要）

迭代 `align-machine-dashboard-catalog` 的技术方案总览。完整推演见落地层 `openspec/changes/align-machine-dashboard-catalog/design.md`（D1–D7），本文件为迭代层权威摘要；两层冲突时以迭代层为准。需求清单见 `requirements.md`。

## 决策摘要

| 决策 | 内容 | 关联需求 |
|------|------|---------|
| D1 命名面单一定义 | folder 统一 `AndOps`；uid 统一 `andops-*`（`andops-node` / `andops-kube-state` / `andops-kube-compute` / `andops-observability` / `andops-buildkit`）；标题统一 `AndOps · <中文主题>`；文件名 `<uid>.json`；tags 五项含 `machine:<HOST>` 与 `source:<upstream\|generated>`；上游英文原名保留在 `description`。**替代**「保留上游 uid 只改标题」被否——uid 仍三套制式；**替代**「按机器分 folder」被否——每台机器各自一个 Grafana 实例，分层无意义 | R-1 |
| D2 上游 revision 固定为机器域默认值 | 新增 `machine.grafana_dashboard_revisions`（`1860:46,13332:12,16367:1`）并入 `AM_MACHINE_ENV_KEYS`；下载走 `/revisions/<rev>/download`，缓存键 `<id>-r<rev>.json`，键缺 id 时 fail-fast。**替代**「继续 `latest`」被否——正是漂移源；**替代**「revision 写进清单表」被否——会让可迭代默认值出现第二处来源 | R-2 |
| D3 清单表随 payload 分发 | 新增 `scripts/lib/monitor-dashboards.lib.sh` 一张 `source\|id\|slug\|uid\|title` 表；`provision.sh` 对 `prepare-monitor` / `configure-monitor` 两个 payload 统一前置（与 `teardown.lib.sh` 同法），不新增第三个转发点。**替代**「两脚本各写一份」被否——靠人同步必然漂移；**替代**「独立清单文件单独传输」被否——收益与前置 lib 相同而需扩展 payload 机制 | R-3 |
| D4 迁移「清空 → 等一个周期 → 重写」 | 写入前 `rm -f` 旧 JSON，等 ≥12s（provider `updateIntervalSeconds` 10s + 余量）再写新集合；依据 provider `disableDeletion: false`（文件移除即删除对应 dashboard）。**替代**「Grafana HTTP API 删除旧 uid」被否——实测 admin 凭据 401；**替代**「保留旧文件名只改内容」被否——uid 变更后旧记录照样残留。代价：每次供给约 12 秒看板不可见窗口，日志明示 | R-5 |
| D5 上游 JSON 用 `jq` 改写 | 只改写 `uid` / `title` / `tags` / `description`，其余字段原样；`configure` 段 apt 装 `jq`，缺失即 die。**替代** `sed` 被否——面板 JSON 同名键可能重复，字符串级替换易误伤；**替代** Python 被否——目标机无保证 | R-4 |
| D6 自产看板只改标题 | `andops-observability` 改「算力占用（整机 / 容器 / 执行器）」（原标题漏掉整机 CPU）；`andops-buildkit` 收敛为「构建级指标」（「buildkitd 原生」移入 description）；面板查询与命名 [禁止] 在本迭代改（会改变红绿语义，属数据面变更） | R-4 |
| D7 一致性由测试守住 | 新增 `tests/dashboard-catalog.test.sh`：5 行且 uid 唯一、uid 全部 `andops-` 前缀、标题全部 `AndOps · ` 前缀、上游每行 id 在 revision 键中有值、两脚本与 lib 不出现 `revisions/latest`、provider folder 为 `AndOps`、迁移段与 jq 依赖存在、真实形状样本改写后面板表达式不变。理由：A 类问题的本质是同一语义多事实来源，测试是唯一能阻止再次分裂的机制 | R-1 / R-2 / R-3 / R-4 / R-5 |

## 背景与约束

- 供给脚本必须幂等、`configure` 段零下载；值来源唯一（`agents-defaults.yaml`），[禁止] 脚本内写死可迭代版本默认值（`AGENTS.md` §六.5）。
- 规范主题单一权威：命名七要素只落 `machine-standards.md` §4.12，§4.13 改指针，[禁止] 两处强度不一的重复表述（§六.7）。
- 面板查询 `panels[].targets[].expr` 零改动；看板成员资格不在本迭代决定（`16367` 去留归 `rebuild-machine-monitoring-data`）。
- 改动命中 `skills/` → `local_copy_sync.py` 镜像同步后再提交；`check_skill_copy_sync.py` 须 0 处不一致。

## 关键取舍

- **命名面单一定义**（D1）：**替代**「保留上游 uid 只改标题」被否——uid 仍三套制式；**替代**「按机器分 folder」被否——每台机器各自一个 Grafana 实例，分层无意义。
- **上游 revision 固定为机器域默认值**（D2）：**替代**「继续 `latest`」被否——正是漂移源；**替代**「revision 写进清单表」被否——会让可迭代默认值出现第二处来源。
- **清单表随 payload 分发**（D3）：**替代**「两脚本各写一份」被否——靠人同步必然漂移；**替代**「独立清单文件单独传输」被否——收益与前置 lib 相同而需扩展 payload 机制。
- **迁移「清空 → 等一个周期 → 重写」**（D4）：**替代**「Grafana HTTP API 删除旧 uid」被否——实测 admin 凭据 401；**替代**「保留旧文件名只改内容」被否——uid 变更后旧记录照样残留；代价：每次供给约 12 秒看板不可见窗口，日志明示。
- **上游 JSON 用 `jq` 改写**（D5）：**替代** `sed` 被否——面板 JSON 同名键可能重复，字符串级替换易误伤；**替代** Python 被否——目标机无保证。
- **自产看板只改标题**（D6）：面板查询与命名 [禁止] 在本迭代改——会改变红绿语义，属数据面变更。
- **一致性由测试守住**（D7）：A 类问题的本质是同一语义多事实来源，测试是唯一能阻止再次分裂的机制。

## 迁移计划

1. 落 `machine.grafana_dashboard_revisions` 与 `AM_MACHINE_ENV_KEYS` 新键。
2. 落清单 lib + `provision.sh` 前置；`prepare-monitor.sh` 改固定 revision。
3. `configure-monitor.sh` 改 folder / jq 改写 / 清空重写 / 自产标题。
4. 更新 `upgrade-report.md` 面板清单为 6 面板并注明清单表权威。
5. 同步分发副本 → 真机 101 / 115 重跑监控供给。
6. 验收：两台 folder 均为 `AndOps`、5 个 uid 与标题一致、上游件 description revision 正确、缓存仅 `-r46` / `-r12` / `-r1`。
7. 回滚：退代码 + 重跑供给（旧 uid 记录已删，需重新出现，属可接受回滚面）。

## 风险与取舍

| 风险 | 缓解 |
|------|------|
| uid 变更后旧 dashboard 残留为孤儿 | D4 清空 + 等一个周期；验收比对文件清单与 5 个预期 uid，并核对 Grafana 统一存储无旧 uid |
| 约 12 秒看板不可见被误判「监控坏了」 | `configure-monitor` 日志明确打印迁移窗口；不纳入就绪判定 |
| 上游 revision 固定后不再自动跟进 | 有意取舍：升级 revision 是显式改动（改默认值键 + 回归），不是静默漂移 |
| `jq` 缺失导致上游件未改写 | `configure` 段 apt 安装 `jq`，缺失即 die |
| 上游看板内部引用自身 uid | 本次 5 件无跨看板 uid 引用；改写后以 Grafana 打开复核 |
| 清单表与自产 heredoc 再次漂移 | D7 测试断言（自产两件的 uid/title 也须落在清单行上） |

**最后更新**：2026-11-08
**版本**：1.0

## 下游承接项

- 使用 `and-machine-manage`（经 `and update` 分发）的项目受 BREAKING（全部看板 uid 与标题变更、folder 由 General 变为 `AndOps`），明细见 requirements.md §下游承接项；归使用方项目自建 change 处置其存量看板，本迭代只负责供给面与迁移语义。
- 后续数据面变更（`rebuild-machine-monitoring-data`）不在本迭代承接项内，另立 change。
