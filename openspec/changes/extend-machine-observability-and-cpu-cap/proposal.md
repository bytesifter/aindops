# Proposal

## Why

机器域供给的「监控」目前只能回答三件事：**组件活着吗**（`prometheus` / `node_exporter` / `grafana-server` 存活 + 端口）、**整机总量**（`node_exporter` 聚合）、**k8s pod 用量**（kubelet cadvisor）。但**打满机器的两类消费者**恰好都在这个采集面之外：`buildkitd` 的构建 executor 与 `nerdctl run` 的容器**都不是 k8s pod**，cadvisor 看不见；而 `node_exporter` 未启用 systemd collector，**连"哪个 unit 占了多少"都判不出**——只能看到"整机 100%"。现场证据（`101`，2026-10-18）：8 核被打满时只能靠 `ps` 抓包；`observe` 面（以**写地点**为锚）结构上看不见"只烧算力、不写盘"的对象。

同一次排查还暴露两件事：

- 供给的 `buildkitd` **没有任何算力上限**（`configure-buildkit.sh` 写的 `buildkitd.service` 不含 `CPUQuota` / `CPUWeight`），构建可无限争用 CPU。这与已有的 §4.6「无界增长对象策略自管理」（磁盘侧：buildkit GC + journald）**不对称**——磁盘有容量策略，算力没有。
- `ensure-monitor` 的前置被写成 `ensure-k8s`（`capabilities.tsv`），但 `configure-monitor.sh` 自身具备**无 k8s 的降级分支**（"仅本机三件套"）。监控被无谓地绑在 k8s 健康之上；`recast-and-machine-into-ai-native-capability` 的 D5 已裁决"**监控与 k8s 本无依赖却被迫排队**"，但未落地。

## What Changes

- **监控供给解耦**：`ensure-monitor` 的 `pre` 由 `ensure-k8s` 改为其**真依赖**（制品缓存），使 k8s 不可用时监控仍能供给（走既有降级分支）。
- **归因采集**：容器消费者经 **containerd 自证指标**（`container_*`，按命名空间分面）；构建执行器不在 containerd 视野内（实测 `namespace` 无 `buildkit`），经**自建 cgroup 采样 + `node_exporter` textfile**补这一格（零新组件，见 design D6）。unit 级 CPU 不可得（`node_exporter` 的 systemd collector 不含 CPU），不作为承诺。
- **组件自证端点与拉取**：为被供给组件开放并拉取其**自证指标端点**——containerd `[metrics] address`、registry `debug: prometheus`——并写入 `prometheus.yml` 对应 job。
- **监控面板**：为新增指标提供 Grafana 面板。面板**由供给以配置方式生成**（与既有 `prometheus.yml` / datasource / dashboard provider 同构），**不引入外置面板资产**。
- **算力容量策略**：供给为 `buildkitd` 写入 **CPU 限额**——unit `CPUQuota`（守护进程）+ 执行器 cgroup `/buildkit/cpu.max`（真正执行构建的那一层），与 §4.6 形成「磁盘容量策略 / 算力容量策略」对称；策略值以**机器声明面**为准，可覆盖。
- **就绪判定扩展**：`check` 增判定项（新采集端点可达、CPU 限额已生效），**只判定不改配置**。
- **行为标准同步**：`references/machine-standards.md` §四 能力面补「**运行期观测（消费者 / 占用归因）**」与「**算力容量策略自管理**」。

**非目标（Non-goals）**：

- 不引入消费者级（cgroup / 容器）统一归因采集组件（cAdvisor / Grafana Alloy）——本轮 = **组件自证端点 + 一条只读自建采样**，不铺统一归因层。
- **不动 buildkit 版本**（归 `upgrade-buildkit-and-realign-gc-policy`）；因此 `buildkitd --debugaddr` 的**构建级**指标不在本轮（`v0.20.0` 上该端点只有进程 / API 指标）。
- 不补 k8s 侧 `metrics-server`（独立的集群缺口）。
- 不改回收面 / 执行面 / 应用域边界；不引入机器 → 项目的写通道。

## Capabilities

### New Capabilities

无。

### Modified Capabilities

无。本次为 skill 内部**行为标准 + 供给实现**变更，**不改变采用声明的范围枚举**——`监控` 与 `buildkit` 本已在供给枚举内（新增的拉取目标 / 面板 / CPU 限额是其**内容**），运行期归因属**监控供给**内容而非分析层（分析层「以写地点为锚判定可清理候选」的锚与用途均未变）。按 `openspec/specs/and-machine-manage/spec.md` 的 `Scenario: 行为标准变更不同步 spec`，本变更 SHALL NOT 产生 spec delta；`.openspec.yaml` 声明 `skip_specs: true`。

> 若希望把「算力容量策略」与「运行期观测」像 `buildkit GC 策略自管理` 那样**升为 spec 级 requirement**，需另行裁决——本 change 不默认这么做（避免以 delta 迁就校验）。

## Impact

**改动面（源仓库 `skills/`，须同步部署副本 `.opencode/`）**

| 文件 | 改动 |
|------|------|
| `skills/and-machine-manage/scripts/provision/capabilities.tsv` | `ensure-monitor` 的 `pre`：`ensure-k8s` → `ensure-artifacts` |
| `skills/and-machine-manage/scripts/provision/configure-monitor.sh` | `node_exporter.service` 开 textfile 采集面；执行器 cgroup 采样脚本 + 15s timer；`prometheus.yml` 加组件自证 job；新增**面板生成段**（幂等） |
| `skills/and-machine-manage/scripts/provision/configure-runtime.sh` | containerd `[metrics] address` 指向受控回环；registry 以配置文件启用 `debug: prometheus` 并暴露指标端口 |
| `skills/and-machine-manage/scripts/provision/configure-buildkit.sh` | `buildkitd.service` `[Service]` 加 CPU 限额 |
| `skills/and-machine-manage/scripts/checks/check.sh` | 新增只读判定项（采集端点可达 / 限额生效） |
| `skills/and-machine-manage/references/machine-standards.md` | §四 能力面：补运行期观测面、算力容量策略自管理 |
| `.opencode/machines/101.env` | 声明面新增算力上限键（缺省沿用标准值，可覆盖） |
| `skills/and-machine-manage/tests/` | 新增供给 DAG / 判定用例 |
| `.opencode/skills/and-machine-manage/**` | 部署副本同步（`check_skill_copy_sync.py` 守护） |

**不改**：CLI（`cli/`）、`openspec/specs/**`、其他 skill、`scripts/lib/baseline.env` 的 buildkit 版本（归 change-2）。

**风险**：

- **新增监听端口**（containerd metrics 默认 `:1338`、registry debug 端口、node_exporter systemd 走 dbus）——[必须] 只监听回环 / 受控接口，不得暴露到共享网络。
- `node_exporter` 现以 `User=node_exporter` 运行，读 systemd 需 dbus 权限——**待实测**，必要时调整 unit 的权限模型（不引入 root 之外的新信任）。
- 面板由供给生成须**幂等**（重跑不产生重复 / 不覆盖用户改动）。
- CPU 限额过紧会拖慢构建——故**必须**为声明面可调，且有缺省值。
