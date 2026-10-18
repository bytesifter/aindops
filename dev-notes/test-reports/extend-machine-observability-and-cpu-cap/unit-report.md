# 单元测试报告 extend-machine-observability-and-cpu-cap

- 时间：2026-10-18 17:31:13
- 应用：andops
- 分支：feature/extend-machine-observability-and-cpu-cap
- 档位（profile）：delivery
- 标准版本：references/verify-standards.md 1.7

## 摘要

- 用例数：14（`skills/and-machine-manage/tests/*.test.sh`）
- 通过：14
- 失败：0
- 覆盖率：不适用（bash 断言式测试，未接覆盖率工具）
- 结论：通过（含机器域只读取证）

### 收口轮复跑（2026-10-18 17:26–17:31）

- 全量一条命令跑完：`pass=14 fail=0`（逐项计时见下，最长为 `observe-readonly` 283 s——它会对 `101` 连做两次真实观测）。
- 本轮修掉一处**测试自身**的偶发假红：`provision-dag.test.sh` 原用 `provision.sh --plan | grep -q`，`grep -q` 命中即退出会让写端收 `SIGPIPE`，在 `set -o pipefail` 下被判失败（本会话内出现过 2 次）。改为「命令替换后匹配」，并**连续 30 次复跑 30/30 通过**作反证。
- 该修复只动测试断言的写法，不改被测行为；`check_skill_copy_sync` 仍 0 处不一致。

## 前置：声明面注入

本 change 的单测与 `check` 均需机器声明面在场。`skills/and-machine-manage/references/machine-standards.md` §三规定：缺省值唯一点是 `./norms/agents-defaults.yaml` 的 `machine` 段，**调用方（AI）[必须] 读该段并经 env 注入**；脚本侧只做 `${X:?}` 强校验，不提供字面兜底。

- **裸跑（不注入）：11/14**。3 项失败同源——`scripts/lib/common.sh:17`（`DNS_SERVERS`）与 `:70`（`LOCAL_PATH_DIR`）在 source 期即触发 `:?`，`provision.sh --plan` / `machine.sh` 入口在任何动作之前退出。
- **注入后：14/14**。

> 易用性观察（不属本 change 判据）：`SKILL.md` 未显式写「运行前先注入」，该前置只出现在 `references/` 下，容易被裸跑踩到。

## 明细

| 用例 | 结果 | 备注 |
|------|------|------|
| addressing | PASS | |
| cpu-quota-default | PASS | 断言「键缺省取标准值 / 键存在取声明值」，含负向反证 |
| floor | PASS | |
| image-name-align | PASS | |
| invariants | PASS | 依赖 `LOCAL_PATH_DIR` 注入（缺失时按设计「不归类」） |
| machine-env-prefix | PASS | |
| observe-consistency | PASS | |
| observe-readonly | PASS | 两法：静态无变更动词 + 连续两次观测的候选集一致；目标机 `101` 可达 |
| owner-coverage | PASS | |
| prepare-configure-contract | PASS | |
| provision-dag | PASS | 依赖 `DNS_SERVERS` 注入；收口轮修掉 `grep -q` + `pipefail` 的假红（改命令替换后匹配），30 次复跑 30/30 |
| registry-ui-surface | PASS | 四闭合守卫 |
| storage-class | PASS | |
| version-defaults | PASS | |

## 机器域只读取证（`101`）

以下证据均为**只读探测**（无写动作、未占用维护窗口）。

### 3.2 `container_*` 的采集前提：cgroup v2

| 探针 | 输出 |
|------|------|
| `stat -fc %T /sys/fs/cgroup` | `cgroup2fs` |
| `cat /sys/fs/cgroup/cgroup.controllers` | `cpuset cpu io memory hugetlb pids rdma misc dmem` |
| `grep SystemdCgroup /etc/containerd/config.toml` | `139:            SystemdCgroup = true` |

结论：**cgroup v2 成立**（`cpu` 控制器在场、containerd 走 systemd cgroup 驱动），`container_*` 的采集前提满足；非 v2 的后果（指标为空）不适用。

### 3.3 unit 级 CPU 不可得

| 探针 | 输出 |
|------|------|
| `curl -s -o /dev/null -w %{http_code} 127.0.0.1:9100/metrics` | `200`（端点可达，排除假阴性） |
| metrics 总行数 | `2168` |
| `^node_` 匹配行数 | `1514` |
| `^node_systemd_` 匹配行数 | **`0`** |
| `node_systemd_unit_cpu` 计数 | **`0`** |

结论：`101` 上 `node_exporter` **未启用 `systemd` collector**（`ExecStart` 无 collector 开关），因此 `node_systemd_*` 一条都没有；即使启用，该 collector 也只给单元状态、**不含 CPU**。故「unit 级 CPU」在本轮**不可得**，措辞已据此校准（`references/machine-standards.md` §4.12：`[禁止]` 承诺该口径，非容器进程仅见于整机总量）。

### 6.3 基线：`check --json`（改动前后对照的 before）

`bash skills/and-machine-manage/scripts/checks/check.sh --machine 101 --json`（只读）：

| 判定项 | 结果 | 说明 |
|--------|------|------|
| 算力限额:buildkitd | FAIL | 未设 `CPUQuota`（供给尚未写入） |
| 自证:containerd指标 | FAIL | `[metrics]` 未开启或未监听回环 |
| 自证:registry指标 | FAIL | `debug.prometheus` 未启用 |
| 其余 21 项 | PASS | 含 containerd / nerdctl / registry / registry-ui / k8s 节点 / ingressclass / storageclass / 基线镜像 / helm / buildkit / 监控三件套与三个端口 |
| 外部入口泛解析 | FAIL | **存量问题**（`andops-probe.m101.lo` 未解析到 `192.168.56.101`），与本 change 无关 |

## 维护窗口内取证（供给 + 构建，2026-10-18 15:41–16:25）

### 窗口与影响面

| 项 | 事实 |
|----|------|
| 上机前只读检查 | 无在跑构建（仅 `buildkitd` 守护进程）；21 个 Pod 全 `Running`；load 1.07；`registry` / `registry-ui` 两容器 `Up` |
| 供给范围 | 用 `AM_CAPABILITIES` 换窄化清单，只跑 `ensure-network` / `ensure-artifacts` / `ensure-runtime` / `ensure-registry-ui` / `ensure-buildkit` / `ensure-monitor`；不碰 `ensure-k8s` / `ensure-helm` / `ensure-logging` / `ensure-addressing` |
| 连续供给 | 3 次（run2 修缺陷、run3 补回 UI、run4 幂等对照），每次重启 `containerd` / `registry` / `prometheus` / `grafana-server` / `buildkitd` |
| 构建实验 | 5 次（2 次失败无副作用：`dockerfile.v1` 名错误、`docker.io` 不可达；3 次成功） |

### 2.1 containerd 自证指标

| 探针 | 输出 |
|------|------|
| `curl -s 127.0.0.1:1338/v1/metrics` | `200`，`5367` 行 |
| `ss -ltnp \| grep 1338` | `LISTEN 127.0.0.1:1338 … users:(("containerd",…))` |
| 外部连接（Windows 宿主 → `192.168.56.101:1338`） | **`False`（不可达）** |

结论：端点可读、**仅回环**；`[metrics]` 写入生效。

### 2.2 registry 自证指标（含一处实现缺陷的修复）

| 探针 | 输出 |
|------|------|
| `curl -s 127.0.0.1:5002/metrics` | `200` |
| 外部连接（`5002`） | **`False`（不可达）** |
| 对照：外部连接 `5000` / `3000` | `True` / `True`（证明外部探测本身有效） |
| `check` 既有 `registry` 项 | PASS（无回归） |

**修复的缺陷**：首轮供给失败于 `registry 指标端点不可达（127.0.0.1:5002/metrics）`。定位为配置层级错误——`debug` 写在**顶层**，而 registry 官方 schema 要求它是 **`http` 的子段**；registry 对未知顶层键**静默忽略**，表现为「容器正常启动、`5000` 可用、但 `5001` 无监听」。

| 证据 | 修复前 | 修复后 |
|------|--------|--------|
| 容器日志 | 仅 `listening on [::]:5000`，无 5001 | 5002 可达、`check` PASS |
| 配置位置 | 顶层 `debug:` | `http.debug:`（并加注释写明该陷阱） |

结论：2.2 实现成立（走配置文件、不降级），且该缺陷已被 2.2 自身的验证捕获。

### 2.3 Prometheus 抓取

| 探针 | 输出 |
|------|------|
| `promtool check config /etc/prometheus/prometheus.yml` | `SUCCESS: … valid prometheus config file syntax` |
| `/api/v1/targets` 中 `job=containerd` | `health = up` |
| `/api/v1/targets` 中 `job=registry` | `health = up` |

结论：两个新增 job 均被成功抓取。

### 3.1 L3 覆盖实测（构建进行中）

构建中采集 `container_cpu_usage_usec_microseconds`（按 `namespace` 聚合，单位秒）：

| 时刻 | `default` | `k8s.io` | 同刻 `/buildkit` cgroup 累计 |
|------|-----------|----------|------------------------------|
| 构建前 | 1.485 | 30145.069 | 1267.95 |
| 构建中 T+10s | 1.485 | 30151.205 | 1342.72 |
| 构建后 | 1.499 | 30160.448 | 1465.84 |

- `namespace` 取值集合 = **`{default, k8s.io}`**，**无 `buildkit`**。
- 构建期间 `/buildkit` 子树消耗 `197.9` 秒 CPU，同期 containerd 视图内 `k8s.io` 仅增 `15.4` 秒（属既有 Pod 的常态波动，无法与构建区分）、`default` 增 `0.014` 秒。

结论：**L3 不完整**——`buildkit` executor 完全不在 containerd 自证指标视图内。

### 4.1 / 4.2 监控面板

| 项 | 证据 |
|----|------|
| 面板文件 | `/var/lib/grafana/dashboards/andops-observability.json` **仅 1 份**（目录共 4 个面板文件，无重复） |
| 二次供给后 sha256 | `21d9c0b1…44de54`，与首次一致（无漂移） |
| 供给方式 | `provisioning/dashboards/dashboards.yaml`：`type: file`、`path: /var/lib/grafana/dashboards`、`updateIntervalSeconds: 10` |
| Grafana 是否真的载入 | `strings /var/lib/grafana/grafana.db \| grep -c andops-observability` = **16**（库内已有该面板记录） |
| Grafana API（口令已知后复验） | `/api/search?query=andops` → **恰好 1 条**：`uid=andops-observability`、`title=AndOps · 消费者占用与端点`、`url=/d/andops-observability/cf40d8c` |
| Grafana API（内容） | `/api/dashboards/uid/andops-observability` → `panels=7`、`targets(expr)=8`，7 个标题与生成物逐一对应（含两个新增执行器面板）；`meta.provisionedExternalId=andops-observability.json` |
| 判定力对照 | 错误口令 → **HTTP 401**（排除"任何口令都通"） |

4.2 逐表达式查询（Prometheus `/api/v1/query`）**全部非空**（7 个面板 / 8 条表达式）：

| 面板 | 序列数 | 表达式 |
|------|--------|--------|
| 整机 CPU 使用率 (%) | 1 | `100 - (avg(rate(node_cpu_seconds_total{mode="idle"}[5m])) * 100)` |
| 消费者 CPU（按命名空间，核） | 2 | `sum by (namespace) (rate(container_cpu_usage_usec_microseconds[5m])) / 1e6` |
| 消费者 CPU（Top10 容器，核） | 10 | `topk(10, sum by (namespace, container_id) (rate(container_cpu_usage_usec_microseconds[5m])) / 1e6)` |
| CPU 限流（配额在咬，次/秒） | 2 | `sum by (namespace) (rate(container_cpu_nr_throttled_total[5m]))` |
| 构建执行器 CPU（核）与声明上限 | 1 / 1 | `rate(andops_buildkit_executor_cpu_seconds_total[1m])`；`andops_buildkit_executor_cpu_quota_cores` |
| 构建执行器限流（次/秒） | 1 | `rate(andops_buildkit_executor_cpu_throttled_periods_total[1m])` |
| 采集端点存活 | 4 | `up{job=~"containerd\|registry\|node_exporter\|prometheus"}` |

结论：**4.1 完整成立**——无重复、被 Grafana 载入、API 可列举，且 API 返回的 7 面板 / 8 表达式与供给生成物一致。4.2 完整通过（8/8 非空）。

### 5.1 算力限额（unit + 执行器两层）

| 探针 | 输出 |
|------|------|
| `systemctl show buildkitd -p CPUQuotaPerSecUSec` | `4s`（= 声明的 `400%`） |
| `/sys/fs/cgroup/buildkit/cpu.max` | `400000 100000` |
| `systemctl show buildkit-exec-cpu-quota.service -p ActiveState -p Result` | `active` / `success` |
| `bash -n configure-buildkit.sh` | 通过 |

结论：两层都成立。初版只设了 unit `CPUQuota`，实测对执行器**无效**（见 7.3），已补执行器层并修正标准与 `check` 判据。

### 6.2 / 6.3 就绪判定与回归

对 `101` 跑 `check --json`，**26 项 / 25 PASS / 1 FAIL**：

| 判定项 | before | after | detail |
|--------|--------|-------|--------|
| 算力限额:buildkitd | FAIL | **PASS** | `unit=4s executor=/buildkit 400000 100000` |
| 自证:containerd指标 | FAIL | **PASS** | `127.0.0.1:1338/v1/metrics 可达` |
| 自证:registry指标 | FAIL | **PASS** | `127.0.0.1:5002/metrics 可达` |
| 自证:执行器指标（D6 新增） | — | **PASS** | `9100 暴露 andops_buildkit_executor_*（quota=4核）` |
| 外部入口泛解析 | FAIL | FAIL | **存量**（`andops-probe.m101.lo` 未解析到 `192.168.56.101`），与本 change 无关 |
| 其余 22 项 | PASS | PASS | 判定与 detail 口径一致 |

`--json` 现为**合法 JSON**（本次修掉 `detail` 未转义引号的既有缺陷：`OS版本` 的 `VERSION_ID="26.04"` 会让解析失败），项数与 PASS/FAIL 统计改由 `json.loads` 直接得出。

> 一次中间态：run2 因窄化清单漏 `ensure-registry-ui`，`registry-ui` 短暂 FAIL（`configure-runtime` 会先删 UI 容器）；run3 补回后恢复 PASS，非回归。

### 7.1 幂等（同一清单连续两次供给）

D6 落地后重测，10 项指纹（含新增的采样脚本 / 两个单元）+ 面板数量：

| 文件 / 项 | 供给前 sha256 | 供给后 |
|-----------|---------------|--------|
| `/etc/systemd/system/node_exporter.service` | `5213df56…9a209b66` | 同 |
| `/usr/local/lib/andops/buildkit-exec-cpu-metrics.sh` | `03b945f1…d65ac1778` | 同 |
| `/etc/systemd/system/buildkit-exec-metrics.service` | `e29d0400…453599c` | 同 |
| `/etc/systemd/system/buildkit-exec-metrics.timer` | `821b3697…8f0601d` | 同 |
| `/etc/prometheus/prometheus.yml` | `deef904f…c13982e` | 同 |
| `/var/lib/grafana/dashboards/andops-observability.json` | `faf5fea1…47e2392` | 同 |
| `/etc/systemd/system/buildkitd.service` | `54ed1cb5…6303ca1` | 同 |
| `/etc/systemd/system/buildkit-exec-cpu-quota.service` | `a78e9a2e…3806a66a` | 同 |
| `/sys/fs/cgroup/buildkit/cpu.max` | `400000 100000` | 同 |
| `/var/lib/grafana/dashboards/*.json` 数量 | 4 | 4 |

`CPUQuotaPerSecUSec` 保持 `4s`。结论：**幂等成立**。

> 附带观察（既有行为，非本 change 引入）：`configure-monitor.sh` 的 `[1/9] 清理历史残留` 会 `rm -rf /var/lib/prometheus`，即**每次供给都会清空监控历史**。因此供给后 `rate()` 类面板需等 ~1 分钟攒样本才非空；这不影响就绪判定，但"每次配置都丢历史"值得后续单独裁决。

### 7.2 / 7.3 端到端（暴露设计缺陷）

处置环境事实：

| 探针 | 输出 |
|------|------|
| 构建中 `sh` 工作进程的 cgroup | `0::/buildkit/<随机id>`（**根级**） |
| `buildkitd` 自身 cgroup | `0::/system.slice/buildkitd.service` |
| `systemctl show buildkitd -p Delegate` | `no` |
| `/sys/fs/cgroup/buildkit/cpu.max` | `max 100000`（无限制） |
| `/sys/fs/cgroup/system.slice/buildkitd.service/cpu.stat` | 构建期间仅增 ~1.6 秒（只是守护进程自身） |
| `buildkitd --help` 是否有 `--oci-worker-cgroup-parent` | **无此 flag**（v0.20.0） |

受控 A/B 实验（同一构建、8 路压 40 秒；B 组结束后已还原）：

| 组 | `/buildkit/cpu.max` | 耗时 | CPU 消耗 | `nr_throttled` / `nr_periods` | `throttled_usec` |
|----|---------------------|------|----------|-------------------------------|------------------|
| A（现状） | `max 100000` | 41s | 317 秒 ≈ **7.7 核** | 0 / 2 | 0 |
| B（设配额） | `400000 100000` | 41s | 159 秒 ≈ **3.9 核** | **400 / 407** | 157.4s |

结论：

- **7.2 不成立**：构建的 CPU 峰值无法归因到任何消费者——它既不在 `k8s.io` 也不在 `default`，containerd 视图里根本没有这一类。
- **7.3 初版不成立**：`cpu.max` 的「读数与声明值一致」只对 `buildkitd.service` 成立，而真正干活的 executor 在 `/buildkit` 下，声明的 `400%` 对构建**零约束**（实测跑到 7.7 核）。`configure-buildkit.sh` 里「CPUQuota 作用于整个 unit 子树（含 buildkit 的 executor 子 cgroup）」的注释与实测矛盾。

#### 7.3 修复后复验（A 方案：配额落到执行器 cgroup）

供给新增 `buildkit-exec-cpu-quota.service`（oneshot，`After=buildkitd.service`），把声明值换算后写入 `/buildkit/cpu.max`；`check` 的判定项同步改为看两层。

| 探针 | 输出 |
|------|------|
| `systemctl show buildkit-exec-cpu-quota.service` | `ActiveState=active`、`Result=success` |
| `/buildkit/cpu.max`（供给后 / `buildkitd` 重启后） | `400000 100000`（两次一致） |
| 构建 8 路 × 40s | 墙钟 41s、CPU **160 秒 ≈ 3.9 核**（声明 4 核） |
| `/buildkit/cpu.stat` | `nr_throttled` 400 → 801（**增量 401**） |
| 对照：`buildkitd.service/cpu.stat` | 仅 1.03 秒（守护进程自身） |

结论：**7.3 成立**——同一构建的 CPU 消耗由 317 秒降到 160 秒并出现持续限流；`/buildkit` 配额在 `buildkitd` 重启后保持（cgroup 持久 + 单元重放）。

#### 7.2 复验（D6：执行器级采样）

同一次构建（8 路 × 30s 忙等），两侧同时取增量：

| 口径 | 构建前 | 构建后 | Δ |
|------|--------|--------|---|
| 执行器（`andops_buildkit_executor_cpu_seconds_total`） | 1626.3 s | 1743.9 s | **+117.7 s** |
| 执行器限流周期 | 801 | 1094 | **+293** |
| `container_*` · `namespace=default` | 5.0 s | 5.1 s | +0.1 s |
| `container_*` · `namespace=k8s.io` | 32779.7 s | 32809.1 s | +29.4 s（集群背景，非本次构建） |

墙钟 31 s ⇒ 执行器侧 117.7 s ≈ **3.75 核**（声明上限 4 核，同一次构建内 `nr_throttled` 增 293）。

Prometheus 侧同口径可查（证明不是"只看文件"）：

| 查询 | 结果 |
|------|------|
| `increase(andops_buildkit_executor_cpu_seconds_total[5m])` | `131.36` |
| `rate(andops_buildkit_executor_cpu_seconds_total[1m])` | `2.61` |
| `sum by (namespace) (increase(container_cpu_usage_usec_microseconds[5m]))/1e6` | `k8s.io 111.08`、`default 0.23` |

结论：**7.2 成立**——构建的 CPU 峰值被定位到「执行器（构建这一类）」，而 containerd 视图在同一时段只看到集群背景噪声（这正好是"答不了什么"的镜像证据：**容器口径答不了构建**）。该粒度仍答不了"哪一次构建 / 哪一个 step"，也做不了秒级归因（采样 15s，已写入 §4.12）。

### 3.4 缺口记录与裁决结果（已按 design D6 落地）

缺口 = **executor 级 + unit 级**，两者同源：`buildkit` 自建根级 cgroup，既逃出 containerd 的 namespace 视图，也逃出 systemd unit 的子树。

裁决结果：**executor 级**上「自建 cgroup 采样 + `node_exporter` textfile」（零新组件）；**unit 级不做**（`node_exporter` 的 systemd collector 根本不提供 CPU，见 3.3）。

落地形态（`configure-monitor.sh`）：

| 件 | 作用 |
|----|------|
| `/usr/local/lib/andops/buildkit-exec-cpu-metrics.sh` | 只读 `/sys/fs/cgroup/buildkit/{cpu.stat,cpu.max}`，输出 `andops_buildkit_executor_*` |
| `buildkit-exec-metrics.service`（oneshot）/ `.timer`（15s） | 周期刷新；临时文件先写 `.tmp/` 子目录，再同盘原子替换 |
| `node_exporter --collector.textfile.directory=…` | 由既有抓取面带出指标（无新组件、无新端口） |

落地过程中实测到并修掉的两个点：

- textfile collector **会读 `.` 开头的文件**（写入 `.probe.prom` 后 9100 上出现 3 次），临时文件不能与目标同级；改放 `.tmp/` 子目录（collector 不下钻，实测出现 0 次）。
- `systemctl enable --now` **不重启已运行单元**，node_exporter 会带旧参数继续跑；供给补 `restart`，保证"跑着的进程 = 声明的单元"。

## 尚未完成

无（24/24）。

## 关键风险

- 声明面注入是**调用方（人 / AI）义务**，仓库内无自动注入器；裸跑入口会直接退出。该问题非本 change 引入，但影响可复现性与上手体验。
- `configure-monitor.sh` 的完成日志打印 `Grafana: … admin/admin`，但脚本**从未设置该口令**（目标机的实际口令不同）。属既有缺陷：输出会误导自动化/人；建议后续改为"口令由声明面/运维给定，脚本只打印地址"。
- `外部入口泛解析` FAIL 为存量；若后续以 `check` 全 PASS 作为「机器就绪」判据，需另行处理。
- `configure-monitor.sh` 每次供给都会 `rm -rf /var/lib/prometheus`（既有行为）：监控历史不跨供给保留，`rate()` 面板在供给后约 1 分钟内为空。建议后续单独裁决是否保留 TSDB。
- `buildkit` 的 CPU 上限必须落在**根级** `/buildkit`（systemd 覆盖不到），由供给的 oneshot 单元应用；若该单元被人为停用，构建会重新失去约束——由 `check` 的两层判据兜住。
- 执行器指标依赖 textfile 链（timer → 文件 → node_exporter）。任一环断掉都会让「构建执行器」两个面板变空；已由 `check` 的 `自证:执行器指标` 判定项兜住（`present != 1` 即 FAIL）。
- 采样周期 15s ⇒ 执行器口径只看趋势与量级，不做秒级归因（标准 §4.12 已写明）。
