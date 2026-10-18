# Design

> 动机见 `proposal.md`；行为正文的唯一权威是 `skills/and-machine-manage/references/machine-standards.md`，本文件只记录**技术取舍**。

## Context

见 `proposal.md`。塑造本设计的现状与约束：

- **既有采集面**（`configure-monitor.sh`）：仅 `prometheus` 自抓 + `node_exporter:9100` 两个 job；k8s 在时追加 6 个 job。`node_exporter.service` 以默认参数启动（未启用任何非默认 collector），`User=node_exporter`。
- **组件端点现状**：containerd 配置由 `containerd config default` 生成后 `sed`（`SystemdCgroup` / `config_path` / `sandbox_image`），**`[metrics] address` 为空（不监听）**；registry 是 `nerdctl run registry:2` 纯 env 启动（`REGISTRY_STORAGE_DELETE_ENABLED` + 数据卷），**无配置文件**，故无 `debug` 段。
- **buildkitd 现状**（`configure-buildkit.sh`）：systemd unit（`--oci-worker=true --addr --allow-insecure-entitlement…`，**无资源限制**）+ `buildkitd.toml`（GC 策略 + 本机 registry plain HTTP）。
- **面板现状**（`prepare-monitor.sh`）：以**写死的 grafana.com id** 循环下载 3 张到 `CACHE_DIR/dashboards`，由 configure 拷入 `/var/lib/grafana/dashboards`。
- **前置现状**（`capabilities.tsv`）：`ensure-monitor|ensure-k8s|configure-monitor`，而 `configure-monitor.sh` 内已有 `has_k8s` 的 **else 降级分支**（仅本机三件套）。

**约束**：机器域写动作 [必须] 落在**机制闭集**（`fs` / `service` / `package` / `runtime` / `cluster` / `git`）内；供给 [必须] 幂等；就绪判定只读（只判定与提示，不改配置）；策略值以**机器声明面**为准、缺省值内联于行为标准。

## Goals / Non-Goals

**Goals**

- 让"整机被打满"可归因到**消费者（容器 / 命名空间）**——经 **containerd 自证指标**，零新组件、零新端口。
- 让被供给组件的**自证指标**进入采集面（containerd 消费者统计 + registry 制品统计）。
- 为新增指标提供**幂等、可重生、无外置资产**的面板。
- 让 `buildkitd` 有**算力上限**，与既有磁盘容量策略对称。
- 解除监控对 k8s 的**无谓前置**。

**Non-Goals**

- **unit 级 CPU**：`node_exporter` 无法提供（见 D1），本轮**不作承诺**——非容器进程仅见于整机总量。
- 独立 cAdvisor / Grafana Alloy 等**新采集组件**（见 D1 的三条不选理由）。
- `buildkitd` **构建级**指标（版本相关，归 `upgrade-buildkit-and-realign-gc-policy`）。
- k8s 侧 `metrics-server`。
- 面板的丰富度：本轮只覆盖**新增采集项**。

## Decisions

### D1 · 归因来源：containerd 自证端点优先，节点侧不以 `node_exporter` 求 unit 级 CPU

**选择**：消费者级归因的主来源是 **containerd 的 `/v1/metrics`**——`container_cpu_usage_usec_microseconds` / `container_cpu_nr_throttled_total` / `container_memory_usage_bytes` / `container_pids_current` 等，标签为 `container_id` / `namespace` / `runtime`（`namespace` 是 containerd 命名空间：`k8s.io`、`default`、`buildkit`）。由既有 Prometheus 采集。

**已核实的事实约束**：

- `node_exporter` 的 **systemd collector 不提供 unit 级 CPU**：`node_systemd_unit_cpu_usage_seconds` 源自 PR #1311，该 PR **closed 且未合并**（维护者明确 *"Monitoring process CPU and memory is not really systemd-specific… out of scope… better done with process-exporter or cAdvisor"*）；现行子开关只有 task / restarts / start-time。故本 change **不以 unit 级 CPU 为承诺**。
- `--collector.cgroups`（默认 disabled）自述为 *"A summary of the number of active and enabled cgroups"*——给**数量**，不提供每 cgroup CPU。
- `container_*` 指标需 **cgroup v2**（upstream issue #10729：cgroup v1 为默认的发行版上看不到）；本机 Ubuntu + `SystemdCgroup = true` ⇒ v2（实现期仍要断言）。

**判据结论（已实测）**：`buildkitd` 跑 `--oci-worker=true`（runc 直管）⇒ 构建期 `container_cpu_usage_usec_microseconds` 的 `namespace` 仅 `{default, k8s.io}`，**无 `buildkit`**；同期 `/buildkit` cgroup 累计约 198 秒 CPU，而 containerd 视图内无可辨增量（详见 `dev-notes/test-reports/.../unit-report.md` §3.1 / §3.4）。L3 **不完整** ⇒ 按 D6 补「自建 cgroup 采样 + textfile」这一格。

**替代与取舍**：

| 替代 | 覆盖 | 不选的理由 |
|---|---|---|
| 独立 cAdvisor（daemonset） | **最全**：L2 unit 级 + L3 容器级（`id` 即 cgroup 路径，含 `system.slice/*.service`） | (a) **非 k8s 感知**——维护者明言 *"To cAdvisor, the pod cgroup is just another cgroup… we have tried not to [tie it to kubernetes]"*；pod / namespace 标签须从 cgroup 路径正则抠，格式**跨 containerd 版本不同**（upstream #3270）；(b) 与既有 `kubernetes-nodes-cadvisor` job **重复**（官方文档明示会 *duplicate or incorrect*）→ 撞规范体系的**单一权威**族；(c) 上游 KEP-2371 明确 *"avoid using cAdvisor"* 并 deprecate cAdvisor stats provider。**仅在判据显示 containerd 覆盖不足时才评估。** |
| 自建 cgroup 采样 + textfile collector | 补 containerd **看不见**的那一格（executor / 非容器进程） | 自维护采样逻辑与 cgroup → 域 的映射（可复用观测面的域判定）；**判据成立，已采用**（零新组件，见 D6） |

**理由**：containerd 端点零新组件、指标名稳定、且与上游方向（KEP-2371：统计移向 CRI 实现）一致。先把已有的榨干，再按判据决定是否为剩余缺口引入采集。

### D2 · 组件自证端点只开「本机自证」且仅监听回环

**选择**：containerd `[metrics] address` 指向 `127.0.0.1`——它是 **L3 消费者级归因的主来源**（见 D1）；registry 以**挂载配置文件**启用 `debug: prometheus`，指标端口同样只绑回环。

**替代一**：不开端点，只靠整机总量——答不了"是谁"。
**替代二**：引入上游 exporters（额外进程）——新组件，否。

**理由**：组件自证指标是"组件活着吗"的高阶形态，且端点由**我们自己的供给**产生（幂等可控）。containerd 的监听**无鉴权**，故 [必须] 绑回环。

**代价**：registry 现无配置文件（纯 `nerdctl run` env）→ 需新增一份 config 并挂载，是本变更唯一稍重的改动；故允许该项**独立降级**（不阻塞其余部分）。

**本轮取舍（已裁决，非静默跳过）**：**不降级**——以配置文件实现（`/etc/andops/registry/config.yml` 挂载 + `127.0.0.1:5002 → 容器 5001` 回环映射）。理由：制品自证指标对"谁在占 registry"有独立价值，且实现面可控——配置不当会让容器启动/指标探测**显式报错**（`configure-runtime` 在 `_reg_metrics` 处 `die`），不留静默缺口。

### D3 · 面板由供给生成（配置即代码），不引入外置资产

**选择**：在 `configure-monitor.sh` 内以 heredoc 生成面板 JSON，写入 `/var/lib/grafana/dashboards`——与既有 `prometheus.yml` / datasource / dashboard provider **同构**。

**替代一**：JSON 作为 skill 资产随 skill 分发——**已明确不接受**。
**替代二**：继续走 grafana.com 下载——本变更所需面板**上游不存在**（grafana.com 搜 buildkit 命中 Buildkite；官方仓库无面板；唯一存在的第三方面板绑定其**自有指标名**，与本次采集的指标不兼容）。

**理由**：面板内容由**我们自己声明的采集项**决定，属配置而非第三方产物；量小，以 heredoc 表达合理。

**幂等要求**：固定 `uid` + `title` 覆盖式写入；重跑不产生重复面板。
**约束**：面板 [禁止] 引用本机不存在的指标名（如 `node_systemd_unit_cpu_*`）——防"空面板"。

### D4 · 算力容量策略：unit `CPUQuota` + 执行器 cgroup 上限，值走机器声明面

**选择**：`buildkitd.service` 的 `[Service]` 增 `CPUQuota`（约束守护进程），并由**供给写入的 oneshot 单元**把同一上限写到 `/buildkit/cpu.max`（约束执行器）；键为机器声明面项，可由 `.opencode/machines/<machine>.env` 覆盖。

**替代一**：buildkit 自有并发参数——限的是**并行步数**而非算力，且不同版本参数面不同（与 change-2 的版本演进耦合）。
**替代二**：只设 unit `CPUQuota`——**实现期证伪**：`buildkit` 的 OCI executor 自建**根级** cgroup `/buildkit/<id>`（v0.20 无 cgroup-parent 开关），不在 unit 子树内；8 路压测下 unit `cpu.stat` 仅增约 1.6 秒、`/buildkit` 增约 317 秒，构建实际跑到约 7.7 核。

**理由**：实测给 `/buildkit/cpu.max` 设 `400000 100000` 后，同一构建的 CPU 消耗由约 317 秒降到约 159 秒（`nr_throttled` 400/407、限流 157 秒）——上限真正咬住。写入仍由 systemd 单元承担（幂等、可 `systemctl` 查询）；[禁止] 人工或一次性脚本直写，以免留下未声明漂移。

**与既有 §4.6 对称**：磁盘容量策略（用量上限 + 保留龄期）↔ 算力容量策略（CPU 上限）。

**可验证性**：限额是否真的在咬，由 `/buildkit/cpu.stat` 的 `nr_throttled` / `throttled_usec` 直接给出（`container_*` **不含** executor，不能作判据——见 3.1 / 7.3 的实测）；`check` 侧只断言两层参数（unit `CPUQuota` 与 `/buildkit/cpu.max`）与声明值一致。

### D5 · `ensure-monitor` 的前置取「真依赖」

**选择**：`pre` 由 `ensure-k8s` 改为 `ensure-artifacts`（制品缓存；k8s seed 仍是可选路径）。

**替代**：保留 `ensure-k8s` 而放宽降级分支——治标：**拓扑仍把监控排在 k8s 之后**。

**理由**：`configure-monitor` 的硬依赖是**缓存制品**，k8s 仅在"顺带监控集群"时使用；兑现 recast D5（"监控与 k8s 本无依赖却被迫排队"）。

### D6 · 执行器级归因：自建 cgroup 采样 + textfile collector

**背景（判据结果）**：D1 的判据实测为"不可见"——构建期 `container_*` 的 `namespace` 只有 `{default, k8s.io}`；executor 自建**根级** cgroup `/buildkit`，既不在 containerd 命名空间内，也不在 `buildkitd.service` 子树内（D4 已实测证伪"`CPUQuota` 会覆盖它"）。

**选择**：`configure-monitor` 增设**一条只读采样链**——systemd timer（15s）跑脚本读 `/sys/fs/cgroup/buildkit/{cpu.stat,cpu.max}`，写成 `node_exporter` textfile（`/var/lib/node_exporter/textfile/*.prom`），由既有 `node_exporter` 抓取面带出。

**替代**：
- 什么都不做，把执行器只留在整机总量——7.2 的"归因到构建这一类"无法取证；
- 上 cAdvisor——D1 已排除（重复、非 k8s 感知、上游 deprecate）；
- 让 buildkit 暴露自己的指标——v0.20 的 executor 无 per-cgroup CPU 导出，且 `--oci-worker-cgroup-parent` 尚不存在（详见 `upgrade-buildkit-and-realign-gc-policy`）。

**理由**：零新组件（复用 systemd + 既有 `node_exporter`）、只读、口径与"供给声明什么就观测什么"一致；指标名带 `andops_buildkit_executor_` 前缀，不与组件原生指标混淆。

**代价与边界**：
- 采样周期 15s ⇒ 只能看**趋势与量级**，不能做秒级归因（写入 §4.12）；
- 只覆盖**执行器根 cgroup**，不拆到单个 step / 单个构建——粒度仍止于"构建这一类"（Non-Goals 不变）；
- textfile 采集面成为监控链的**新依赖点**：目录不可读 ⇒ 面板空。`check` 侧以"指标是否被抓到"判定（见 tasks 6.2）。

## Risks / Trade-offs

| 风险 | 缓解 |
|------|------|
| `--oci-worker` 使 executor 不在 containerd 视角内 → L3 不完整 | 判据先行（构建中采集 `namespace` 取值集合）；缺口**显式记录**，经裁决以 D6 的**自建 cgroup 采样 + textfile** 补这一格（零新组件）；[禁止] 静默上组件、[禁止] 静默放弃 |
| `container_*` 需 cgroup v2，非 v2 则指标为空 | 实现期断言 cgroup 版本与 `SystemdCgroup`；非 v2 须显式记录后果 |
| 新增监听端口扩大暴露面 | 全部绑回环（containerd 监听**无鉴权**，尤其 [必须]）；`check` 断言仅本地可达 |
| 生成的 panel 与用户手改冲突 | provider 已 `allowUiUpdates`；供给以固定 uid/title 覆盖式写入，幂等 |
| registry 配置改动面偏大 | 该项可**独立降级**，不阻塞其余部分 |
| `CPUQuota` 过紧拖慢构建 | 声明面可调 + 有缺省；`check` 只断言"两层限额均与声明值一致"，不断言具体值 |
| 归因粒度被误读为"能定位到具体构建 / 具体 step" | 明确写入 Non-Goals：粒度止于**消费者（容器 / 命名空间）与执行器（构建这一类）**；D6 的采样周期 15s 也写进标准 §4.12 |

## Migration Plan

- **生效**：configure 型供给幂等，重跑即生效。顺序：先 `check` 记录改动前状态 → 重跑相应 capability → 再 `check` 验证新增判定项。
- **回滚**：各项彼此独立（unit 参数 / prometheus job / 面板文件 / registry 配置 / `capabilities.tsv` 一行 / containerd `[metrics]` / D6 的采样脚本与 timer），按项回退；无外部状态迁移。
- **面板回滚**：删除生成的 JSON 即可（provider 会移除）。

## Open Questions

- **executor 可见性**（D1 的判据）——**已由实测定论**：不可见，按 D6 补采样。
- registry 指标端口在容器网络下的仅回环暴露方式——实现期确认。
