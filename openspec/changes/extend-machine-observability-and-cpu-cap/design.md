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

**未定（判据）**：`buildkitd` 跑 **`--oci-worker=true`**（runc 直管，不经过 containerd）⇒ **executor 是否落在 `namespace="buildkit"` 待实测**。该判据决定"L3 是否完整"，也决定是否需要补充采集。

**替代与取舍**：

| 替代 | 覆盖 | 不选的理由 |
|---|---|---|
| 独立 cAdvisor（daemonset） | **最全**：L2 unit 级 + L3 容器级（`id` 即 cgroup 路径，含 `system.slice/*.service`） | (a) **非 k8s 感知**——维护者明言 *"To cAdvisor, the pod cgroup is just another cgroup… we have tried not to [tie it to kubernetes]"*；pod / namespace 标签须从 cgroup 路径正则抠，格式**跨 containerd 版本不同**（upstream #3270）；(b) 与既有 `kubernetes-nodes-cadvisor` job **重复**（官方文档明示会 *duplicate or incorrect*）→ 撞规范体系的**单一权威**族；(c) 上游 KEP-2371 明确 *"avoid using cAdvisor"* 并 deprecate cAdvisor stats provider。**仅在判据显示 containerd 覆盖不足时才评估。** |
| 自建 cgroup 采样 + textfile collector | 补 containerd **看不见**的那一格（executor / 非容器进程） | 自维护采样逻辑与 cgroup → 域 的映射（可复用观测面的域判定）；**判据成立时为首选补充**（零新组件） |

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

### D4 · 算力容量策略用 systemd `CPUQuota`，值走机器声明面

**选择**：`buildkitd.service` 的 `[Service]` 增 `CPUQuota`（可选 `CPUWeight`）；键为机器声明面项，可由 `.opencode/machines/<machine>.env` 覆盖。

**替代一**：buildkit 自有并发参数——限的是**并行步数**而非算力，且不同版本参数面不同（与 change-2 的版本演进耦合）。
**替代二**：cgroup 直写——绕过机制闭集（[禁止]）。

**理由**：`buildkitd` 是 systemd unit，`CPUQuota` 对**整个 unit 子树**（含 executor 子 cgroup）生效；机制属闭集内的 `service`；写入幂等（unit 每次重写）。

**与既有 §4.6 对称**：磁盘容量策略（用量上限 + 保留龄期）↔ 算力容量策略（CPU 上限）。

**可验证性**：限额是否真的在咬，由 `container_cpu_nr_throttled_total` / `container_cpu_throttled_usec_microseconds` 直接给出（比读 `cpu.max` 更硬）。

### D5 · `ensure-monitor` 的前置取「真依赖」

**选择**：`pre` 由 `ensure-k8s` 改为 `ensure-artifacts`（制品缓存；k8s seed 仍是可选路径）。

**替代**：保留 `ensure-k8s` 而放宽降级分支——治标：**拓扑仍把监控排在 k8s 之后**。

**理由**：`configure-monitor` 的硬依赖是**缓存制品**，k8s 仅在"顺带监控集群"时使用；兑现 recast D5（"监控与 k8s 本无依赖却被迫排队"）。

## Risks / Trade-offs

| 风险 | 缓解 |
|------|------|
| `--oci-worker` 使 executor 不在 containerd 视角内 → L3 不完整 | 判据先行（构建中采集 `namespace` 取值集合）；缺口**显式记录**并交用户裁决是否上自建 cgroup 采样；[禁止] 静默上组件、[禁止] 静默放弃 |
| `container_*` 需 cgroup v2，非 v2 则指标为空 | 实现期断言 cgroup 版本与 `SystemdCgroup`；非 v2 须显式记录后果 |
| 新增监听端口扩大暴露面 | 全部绑回环（containerd 监听**无鉴权**，尤其 [必须]）；`check` 断言仅本地可达 |
| 生成的 panel 与用户手改冲突 | provider 已 `allowUiUpdates`；供给以固定 uid/title 覆盖式写入，幂等 |
| registry 配置改动面偏大 | 该项可**独立降级**，不阻塞其余部分 |
| `CPUQuota` 过紧拖慢构建 | 声明面可调 + 有缺省；`check` 只断言"限额已生效"，不断言具体值 |
| 归因粒度被误读为"能定位到具体构建 / 具体 step" | 明确写入 Non-Goals：粒度止于**消费者（容器 / 命名空间）** |

## Migration Plan

- **生效**：configure 型供给幂等，重跑即生效。顺序：先 `check` 记录改动前状态 → 重跑相应 capability → 再 `check` 验证新增判定项。
- **回滚**：各项彼此独立（unit 参数 / prometheus job / 面板文件 / registry 配置 / `capabilities.tsv` 一行 / containerd `[metrics]`），按项回退；无外部状态迁移。
- **面板回滚**：删除生成的 JSON 即可（provider 会移除）。

## Open Questions

- **executor 可见性**（D1 的判据）——由实测产出，决定是否需要自建 cgroup 采样。
- registry 指标端口在容器网络下的仅回环暴露方式——实现期确认。
