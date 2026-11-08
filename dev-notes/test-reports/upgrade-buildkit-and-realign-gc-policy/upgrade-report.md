# 升级与重校报告：buildkit v0.20.0 → v0.33.1 + GC 策略（task 2.3 / 3.1 / 3.2 / 3.3 / 3.4 / 4.1 / 4.5）

- 时间：2026-10-23 14:01 ~ 14:08
- 目标机：`101`（`192.168.56.101`，多项目共享）
- 判据报告：`./judgment-report.md`（结论 **A**：`keepDuration` 保护期架空上限）
- 目标版本：**`v0.33.1`**（`8c91502cf280bd70a0c50912ce251c46a8881d9f`）

## 一、版本推进（task 2.3）

| 项 | 结果 |
|----|------|
| `baseline.env` buildkit 版本 | `v0.20.0` → `v0.33.1` |
| `norms/agents-defaults.yaml` `machine.versions.buildkit` | `v0.20.0` → `v0.33.1`（configure 的 `BUILDKIT_VERSION` 注入源） |
| 制品缓存 | `/var/cache/andops-prep/buildkit-v0.33.1.linux.amd64.tar.gz`（93,348,488 B） |
| 升级后版本 | `buildkitd github.com/moby/buildkit v0.33.1 8c91502cf280…` |
| `bash -n prepare-buildkit.sh` / `baseline.env` | 通过 |

### 过程中发现并修复的缺陷：缓存键不含版本

首次 `prepare-buildkit` 报「完成」但缓存里只有旧版本 tarball——`bl_cache_has` 的"同名变体"兜底用
`${1%%[-_.]*}*${1##*.}` 只比首段与扩展名，**丢掉版本段**，导致 `v0.33.1` 被 `v0.20.0` 静默命中，
"缓存键含版本"不成立；`configure` 的 `from_cache` 若沿用同一匹配，会把旧版本 tarball 当新版本安装。

修复（`lib/baseline.env` + `configure-buildkit.sh`）：变体容忍**限定在同一版本内**——分隔符 `- . _`
可互换、版本段参与匹配：

```bash
pat="$(printf '%s' "${want}" | sed 's/[-._]/[-._]/g')"   # 版本段保持字面
```

验证（4/4）：旧版本不命中新版本键 / 旧版本自身命中 / 同版本分隔符变体命中 / 缺版本不命中。

> 遗留同类缺陷（**不在本 change 范围**）：`configure-helm.sh` / `configure-k8s.sh` / `configure-monitor.sh` /
> `configure-runtime.sh` 各自的 `from_cache` 仍是版本盲匹配，下次这些组件换版本时会被旧缓存命中。

## 二、GC 策略重校（task 3.1 / 3.3）

### 代码依据（v0.33.1 源码）

`cache/manager.go`：

- `calculateKeepBytes`：`keepBytes = max(maxUsedSpace, reservedSpace)`；
- `pruneOnce`：`if keepDuration != 0 && lastUsedAt.After(cutOff) { continue }` —— **保护期内记录直接跳过**，
  不受 `keepBytes` 支配。故 `keepDuration=336h` 时，5 天内用过的记录永远不可回收，`maxUsedSpace` 被架空。

### 策略变更

```toml
[[worker.oci.gcpolicy]]
  maxUsedSpace = "10GB"
  reservedSpace = "512MB"
```

- **不再写 `keepDuration`**（声明面 `machine.buildkit_gc.keep_duration` 置空，脚本按空值省略该行）；
- 机器声明面要设保护期时，[必须] 同时证明上限仍能在一个 GC 周期内收敛（已写入 `machine-standards.md` §4.6）。

### 启动验证

`buildkitd` 以新配置启动成功、`systemctl is-active = active`、10 分钟内日志无 `panic` / `misconfig`。

## 三、收敛判据（task 3.2）

| 时刻 | 事件 | `buildctl du` Total |
|------|------|---------------------|
| 14:01:56 | 供给开始（D6 空闲检查：`STARTED=0`、`buildkit_ps=0`） | `25.92GB`（基线） |
| 14:02:06~08 | `buildkitd` 重启为 v0.33.1，启动后约 1 秒触发 GC（`control.go`：`time.AfterFunc(time.Second, throttledGC)`） | — |
| 14:02:28 | 首次观测（同一 GC 周期内） | **`10.48GB`** |

- 判定：`10.48GB`（十进制 `10.48e9 B`）**≤** 声明上限 `10GB`（buildkit 以 `go-units RAMInBytes` 解析 = `10 GiB` = `10,737,418,240 B`）→ **收敛成立**。
- 交叉验证：以策略等价参数执行 `buildctl prune --keep-storage 10737418240`（10 GiB）返回 `Total: 0B`（无可回收）→ 现存量确实在字节上限之内。
- 稳定性：连续两次重启（14:02 / 14:04）后均稳定在 `10.48GB`，**未随使用增长**；145 条记录全部 `Reclaimable: true`（无 in-use 泄漏）。
- **字节口径**：`buildctl du` 显示为十进制单位（`GB=1e9`），声明面 `GB=1024^3`；判定 [必须] 各自换算后比较（已写入 `check.sh` 与 §4.6）。

## 四、就绪判定项（task 3.4）

`check.sh` 新增两项（只读，无写动作）：

| 判定项 | 结果 |
|--------|------|
| `GC收敛:buildkitd` | PASS（`Total=10.48GB ≤ 上限 10GB（10480000000 ≤ 10737418240 字节）`） |
| `构建指标:buildkitd` | PASS（`127.0.0.1:6060/metrics 可达（仅回环）`） |

- 非回环的 `debugAddress` 直接判 FAIL（[禁止] 监听公网）。
- 全量 `check.sh` 在本轮供给后为**全 PASS**（含此前因未重启而失败的「算力限额:buildkitd」）。

## 五、构建级指标（task 4.1 / 4.5）

### 端点

- daemon 级开关是 `--debugaddr`（等价 `BUILDKITD_DEBUGADDR`），由 `cmd/buildkitd/debug.go` 的
  `m.Handle("/metrics", promhttp.Handler())` 提供。
- **实现期纠错**：先按 `[worker.oci] debugAddress` 写入 `buildkitd.toml`，实测 6060 不监听 → 确认该键
  不是 daemon 指标开关，改为 unit `ExecStart` 加 `--debugaddr=${BUILDKIT_DEBUG_ADDR}` 后生效。
- 监听验证：`ss -ltn` → `127.0.0.1:6060`（仅回环）；`curl /metrics` → HTTP 200，14,821 B（Go runtime 指标可见）。

### 三类 instrument（源码 `solver/llbsolver/metrics.go`，v0.33.1 已含）

| instrument | 类型 | Prometheus 名（导出后） | 语义 |
|------------|------|------------------------|------|
| `buildkit.builds` | counter | `buildkit_builds_total` | 完成构建数，按 `frontend` / `status`（失败含 `error_code`） |
| `buildkit.builds.steps` | counter | `buildkit_builds_steps_total` | 构建步数，按 `kind`（completed / cached / total / warnings） |
| `buildkit.build.duration` | histogram（`s`） | `buildkit_build_duration_seconds` | 墙钟时长，按 `status`；Base2 指数桶 → **native histogram** |

- 文档落点：`machine-standards.md` **§4.13 构建级观测（原生 OTel instrument）**。
- 说明：上游 v0.33.1 **无 `docs/metrics.md`**（已核对仓库文件树）；instrument 名以源码
  `solver/llbsolver/metrics.go` 为权威（比文档更直接）。
- 现状：`/metrics` 暂无 `buildkit_build*` 序列——指标在**完成一次构建后**才出现（刚重启、无新构建），
  属正常；4.2 的实测见后续（需要一次真实构建）。

## 六、`/var/lib/buildkit` 缓存兼容性实测（task 5.2）

- **实际行为：复用旧缓存（未重建、未拒绝启动）**。
- 证据：升级后 `buildctl du -v` 中，升级前基线里的大记录**原样保留**——`irjpiehqhzdnxc5fwujhrbb0r`
  （1.99GB，`Created at 2026-10-18 11:09:32`，bun install 层）等 145 条记录与升级前同 ID、同创建时间；
  `buildkitd` 以既有 `/var/lib/buildkit` 直接启动成功（无格式拒绝、无自建新目录）。
- 结论：跨 14 个 minor（v0.20.0 → v0.33.1）缓存格式**兼容**，无"缓存作废 + 首次构建变慢"代价；
  该项风险（design D5）按"未触发"登记。

## 七、漏洞面核对（task 6.1）

OSV（`api.osv.dev`，`github.com/moby/buildkit`，2026-10-23 查询）：

| 版本 | 命中 | 明细 |
|------|------|------|
| `0.20.0` | 4 条公告 | GO-2026-4858（CVE-2026-33747，恶意 frontend 文件逃逸）、GO-2026-4859（CVE-2026-33748，Git URL 子目录越权）、GO-2026-6255（CVE-2026-61711，自定义 frontend 绕过 Seccomp/AppArmor）、**GO-2026-6256**（CVE-2026-61712，group 解析 DoS——proposal 未列、实际也在命中之列） |
| `0.33.1` | **0 条** | 目标版本对上述全部不再命中 |

- 结论：升级消解了 3 条已知漏洞暴露面，**且额外消解一条**（GO-2026-6256）；无残留命中，无需缓解项。

## 八、监控接入：buildkitd job 与构建级面板（task 4.3 / 4.4）

### Prometheus job

`/etc/prometheus/prometheus.yml` 追加（声明面地址注入）：

```
  - job_name: 'buildkitd'
    static_configs:
      - targets: ['127.0.0.1:6060']
```

验证：`/api/v1/targets` 中 `buildkitd` 为 **up**（`scrapeUrl=http://127.0.0.1:6060/metrics`）。
指标名清单（`/api/v1/label/__name__/values`）：`buildkit_builds_total` / `buildkit_builds_steps_total` /
`buildkit_build_duration_seconds_{bucket,sum,count}`。查询 `sum by (status) (buildkit_builds_total)`
返回 `status="success" → 1`（非空）。

### 面板（命名规则见 `machine-standards.md` §4.12；看板清单权威 = `scripts/lib/monitor-dashboards.lib.sh`）

新增 `andops-buildkit.json`（uid `andops-buildkit`，标题「AndOps · 构建级指标」，6 面板，
folder `AndOps`）：构建完成数速率（按 status）、构建步数速率（按 kind）、构建耗时 p95、
构建平均耗时、累计构建总数、buildkitd 采集端点存活。

### native histogram 实测与降级（task 4.4）

- **实测结论：不可绘 → 降级为只绘计数类**。
- 证据：文本抓取下 exporter 把指数直方图转成 classic 序列，`_bucket` 仅含 `le="+Inf"`
  （无分布可绘）；Prometheus 3.14 侧查询 `buildkit_build_duration_seconds`（native 序列名）返回空
  `vector`，`__name__` 清单里只有 classic 的 `_bucket/_sum/_count` —— 即本链路未按 native histogram 入库。
- 处置：面板只绘 `builds` / `steps` 计数类（无空面板）；若未来启用 protobuf 抓取
  （Prometheus `scrape_protobuf` 一类开关）再补时长面板，属另案。

## 九、供给幂等（task 6.2）

| 对象 | 第一次供给后 | 第二次供给后 | 一致 |
|------|--------------|--------------|------|
| `/etc/systemd/system/buildkitd.service` | `0887be7c…` | `0887be7c…` | ✓ |
| `/etc/buildkit/buildkitd.toml` | `4e1a6b66…` | `4e1a6b66…` | ✓ |
| `/etc/prometheus/prometheus.yml` | `5683d65c…` | `5683d65c…` | ✓ |
| `andops-observability.json` / `andops-buildkit.json` | `8ca09616…` / `e814e90b…` | 同 | ✓ |
| `check --json` 两次 | rc=0 / rc=0，**逐字节一致** | — | ✓ |

（configure-buildkit 已跑两轮：14:02 升级、14:04 补 `--debugaddr`；configure-monitor 已跑两轮：14:19、14:2x。）

## 十、D6 执行窗口记录

| 时刻 | 检查 | 结论 |
|------|------|------|
| 14:01:40 | `buildctl debug histories` STARTED=1 | **中止**（有在跑构建，不重启） |
| 14:01:50 | 复查 STARTED=0（构建 14:01:49 完成） | — |
| 14:01:56 | STARTED=0、`nerdctl -n buildkit ps`=0 | 执行第一次 `configure-buildkit`（升级到 v0.33.1） |
| 14:03:54 | STARTED=0、buildkit_ps=0 | 执行第二次 `configure-buildkit`（补 `--debugaddr`） |

两次 `configure` 均经**作用域化能力清单**（`AM_CAPABILITIES` 仅含 `prepare-buildkit` / `configure-buildkit`），
避开 `provision` 全量 DAG 中 `configure-k8s` 的 `mt_reset_k8s`（会重建集群、破坏共享机上他人工作负载）。

## 十一、前端回归冒烟与 instrument 实测（task 4.2 输入；5.1 见「暂停待决」）

- 用最小真实构建（`FROM <REGISTRY>/library/busybox:latest` + `RUN`，经 `buildctl build --frontend dockerfile.v0`
  构建并推送 `<REGISTRY>/smoke/buildkit-frontend:v1`）验证 v0.33.1 内置 Dockerfile frontend 可用：构建成功、推送成功。
- `/metrics` 随即出现全部三类 instrument（`buildkit_builds_total=1{status=success}`、
  `buildkit_builds_steps_total{kind=completed/total}=6`、`buildkit_build_duration_seconds_{sum,count,bucket}`）。
- 副产物登记：`<REGISTRY>/smoke/buildkit-frontend:v1` 为验证用镜像（应用域，清理归入口 / 看管链）。

## 十二、部署副本同步与全量单元（task 6.3 / 6.4）

- 副本同步：`and update --yes --allow-dirty-source` → 6 个文件更新
  （machine-standards.md / check.sh / baseline.env / common.sh / configure-buildkit.sh / configure-monitor.sh）；
  `python skills/_shared/tests/check_skill_copy_sync.py` → **0 处不一致**（rc=0）。
- 全量单元（任务原命令）：`for f in skills/and-machine-manage/tests/*.test.sh; do bash "$f" || exit 1; done`
  → **15/15 套件全绿**（含依赖目标机的 `observe-readonly`），退出码 0。
