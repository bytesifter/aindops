# Tasks

> 执行机 POSIX shell 取 `.opencode/exec-env.local.env` 的 `POSIX_SHELL`（本机为 Git Bash）；下述命令以 `$SH` 代指。
> 单元测试约定：`tests/*.test.sh` 自包含、失败=0 方为通过。
> 供给目标机为 `101`（`.opencode/machines/active`）；写动作一律经 `and-machine-manage` 的供给面（[禁止] 手工改机器，以免留下未声明的漂移）。
> **验证执行环境**：形如 `$SH …` 与"对 `101` 重跑后 …"的验证需要**具备 POSIX shell 的执行机与可达的目标机**。若当前执行机不具备（如无可用 bash），这些验证由收口步骤（`and-feature-qualify`）在合格环境执行，本 change 不留空白校验项。
> 归因口径以 `design.md` **D1 / D6** 为准：消费者级（容器 / 命名空间）经 containerd 自证指标；**执行器级**（buildkit 根 cgroup）经自建 cgroup 采样 + node_exporter textfile；**unit 级 CPU 不在本轮**。

## 1. 监控供给解耦

- [x] 1.1 把 `skills/and-machine-manage/scripts/provision/capabilities.tsv` 中 `ensure-monitor` 的 `pre` 由 `ensure-k8s` 改为 `ensure-artifacts`（[禁止] 顺手改其他单元的前置）。验证：`$SH skills/and-machine-manage/tests/provision-dag.test.sh` 失败=0。
- [x] 1.2 在供给 DAG 测试中新增断言：**移除 k8s 单元后仍能排出 `ensure-monitor`**，且 `ensure-monitor` 不再直接依赖 `ensure-k8s`。验证：新增用例通过；把 `pre` 改回 `ensure-k8s` 时该用例失败（反证有效）。

## 2. 组件自证端点与拉取

- [x] 2.1 在 `scripts/provision/configure-runtime.sh` 为 containerd 写 `[metrics] address`（仅回环）——它是 **L3 消费者级归因的主来源**（`container_*`）。验证：`$SH -n skills/and-machine-manage/scripts/provision/configure-runtime.sh` 通过；重跑后 `curl -s 127.0.0.1:1338/v1/metrics` 可读，且 `ss -ltn` 显示该端口不监听公网地址。（实测 200 / 5367 行、`127.0.0.1:1338`、外部连接不可达；证据见 `dev-notes/test-reports/extend-machine-observability-and-cpu-cap/unit-report.md` §2.1）
- [x] 2.2 为 registry 增加配置文件以启用 `debug: prometheus`，指标端口仅回环（现为纯 `nerdctl run` env 启动，需新增挂载）。验证：registry 指标端点可读且仅本地可达；`check` 的既有 registry PASS 项不回归。（实测 5002 可达、外部不可达、`registry` 仍 PASS；期间修复一处实现缺陷——`debug` 必须是 `http` 的子段，写在顶层会被静默忽略；证据见 `dev-notes/test-reports/extend-machine-observability-and-cpu-cap/unit-report.md` §2.2）
- [x] 2.3 在 `configure-monitor.sh` 的 `prometheus.yml` 中为 2.1 / 2.2 增加对应 job（k8s job 段不受影响）。验证：`promtool check config /etc/prometheus/prometheus.yml` 通过；`curl -s 127.0.0.1:9090/api/v1/targets` 中新增 job 的 health 为 `up`。（实测 `SUCCESS` + `containerd => up` / `registry => up`；证据见同上 §2.3）
- [x] 2.4 记录 2.2 的**取舍结论与理由**（本轮 = **不降级**，走配置文件实现；[禁止] 静默跳过）。验证：结论在变更记录中可检索，且与 2.2 的实现一致。

## 3. 归因判据与缺口记录

- [x] 3.1 实测 containerd 端点对 **buildkit executor** 的覆盖：在一次构建**进行中**采集 `curl -s 127.0.0.1:1338/v1/metrics | grep container_cpu_usage_usec_microseconds`，记录其中的 `namespace` 取值集合。验证：`dev-notes/test-reports/extend-machine-observability-and-cpu-cap/` 含该记录，并据此写明“L3 是否完整”。（实测集合 = `{default, k8s.io}`，**无 buildkit** → L3 不完整；构建期 `/buildkit` 子树消耗 197.9 秒 CPU，containerd 视图内无可辨增量；证据见同上 §3.1）
- [x] 3.2 断言 `container_*` 指标的前提——**cgroup v2**。验证：记录 `stat -fc %T /sys/fs/cgroup` 与 containerd `SystemdCgroup` 取值；非 v2 时须显式记录后果（指标为空）。（实测 `cgroup2fs` + `SystemdCgroup = true`；证据见 `dev-notes/test-reports/extend-machine-observability-and-cpu-cap/unit-report.md` §3.2）
- [x] 3.3 记录 **unit 级 CPU 不可得**（`node_exporter` 的 systemd collector 不提供 CPU）并据此校准措辞。验证：结论可检索，且 §5.3 / §6.1 的表述与之一致；[禁止] 出现"unit 级 CPU"的承诺。（实测 `node_systemd_*` 为 0、collector 未启用；§4.12 措辞已校准；证据见 `dev-notes/test-reports/extend-machine-observability-and-cpu-cap/unit-report.md` §3.3）
- [x] 3.4 若 3.1 显示 L3 **不完整**（无 `namespace="buildkit"`），显式记录缺口（= executor + unit 级），并把“是否上自建 cgroup 采样（零新组件）”提交用户裁决。验证：缺口记录可检索；[禁止] 静默上采集组件，也 [禁止] 静默放弃该缺口。（已记录：缺口 = executor 级 + unit 级，同源于 buildkit 自建根级 `/buildkit` cgroup；"是否上自建 cgroup 采样"已提交裁决并获批，按 design **D6** 落地于 `configure-monitor.sh`（零新组件），unit 级仍不做；证据见同上 §3.4）

## 4. 监控面板

- [x] 4.1 在 `configure-monitor.sh` 内以 heredoc 生成面板 JSON（固定 `uid` 与 `title`），覆盖**实际采到的**新增指标：容器消费者（`container_cpu_*`，按 `namespace` 分面）+ 整机对照。验证：连续重跑两次后 `/var/lib/grafana/dashboards` 无重复面板，且 Grafana API 能列出该面板。（面板目录仍 4 个、`andops-observability.json` 仅 1 份；`/api/search?query=andops` 恰好返回 1 条 `uid=andops-observability`；`/api/dashboards/uid/andops-observability` 返回 7 面板 / 8 表达式 / 7 个标题与生成物一致；错误口令对照 401，证明判定有效；证据见 `dev-notes/test-reports/extend-machine-observability-and-cpu-cap/unit-report.md` §4.1 / §4.2）
- [x] 4.2 断言面板引用的每个指标名在 Prometheus 上返回非空（防“空面板”）；[禁止] 引用本机不存在的指标名（如 `node_systemd_unit_cpu_*`）。验证：逐个查询非空。（7 个面板 / 8 条表达式全部非空，序列数 1 / 2 / 10 / 2 / 1+1 / 1 / 4；证据见同上 §4.1 / §4.2）
- [x] 4.3 在 `prepare-monitor.sh` 的注释中写明"面板来源两类：公网下载（社区大盘）/ 供给生成（本仓采集项）"，避免后续误以为所有面板都来自 grafana.com。验证：注释可检索到该区分。

## 5. 算力容量策略（buildkitd）

- [x] 5.1 在 `scripts/provision/configure-buildkit.sh` 的 `buildkitd.service` `[Service]` 中加 CPU 限额（`CPUQuota`，可选 `CPUWeight`），并由供给写入的 oneshot 单元把**同一上限**落到执行器根 cgroup（`/buildkit/cpu.max`）。验证：`$SH -n skills/and-machine-manage/scripts/provision/configure-buildkit.sh` 通过；重跑后 `systemctl show buildkitd -p CPUQuotaPerSecUSec` 非空且与声明值一致，且 `/buildkit/cpu.max` = `<声明值去掉 %>×1000> 100000`。（实测 unit `4s` + `/buildkit 400000 100000`；为何必须两层见 7.3）
- [x] 5.2 在 `.opencode/machines/101.env` 增加该限额的声明面键，并保持"缺省沿用标准值"的语义。验证：`$SH skills/and-machine-manage/tests/cpu-quota-default.test.sh` 失败=0（断言"键缺失取缺省 / 键存在取声明值"，含负向反证）。
- [x] 5.3 在 `references/machine-standards.md` §四 增「**算力容量策略自管理**」一节（作为 §4.11），与 §4.6（无界增长对象策略自管理）**句式对称**：陈述"供给为 buildkitd 写入 CPU 上限、值以机器声明面为准、应用幂等"。验证：该节可检索；`python skills/_shared/tests/check_no_loose_defaults.py` 退出 0（默认值不得以 `default=`/`idle_days:` 形式散落）。

## 6. 行为标准与就绪判定

- [x] 6.1 在 `references/machine-standards.md` §四 增「**运行期观测（消费者 / 占用归因）**」一节（作为 §4.12）：明确它与 §4.4「观测面（以**写地点**为锚）」是**并列且用途不同**的两类只读观测；**粒度 = 消费者级（容器，经组件自证指标）+ 执行器级（构建组件 cgroup，经自建采样 + textfile，见 D6）+ 整机**。验证：该节可检索；且明确写出"**unit 级 CPU 不在本轮**（`node_exporter` 无法提供）"与"除构建执行器外的非容器进程仅见于整机总量"。
- [x] 6.2 在 `scripts/checks/check.sh` 增只读判定项：新增采集端点可达（containerd / registry / 执行器 textfile）、CPU 限额已生效。验证：`check --json` 输出含新增项且各为 PASS/FAIL；对 `101` 全 PASS；[禁止] 该段产生任何写动作（与既有只读纪律一致）。（四项均 PASS；`算力限额` 的 detail 为 `unit=4s executor=/buildkit 400000 100000`——两层同看，单看 unit 会漏掉执行器，见 7.3；`自证:执行器指标` 的 detail 为 `9100 暴露 andops_buildkit_executor_*（quota=4核）`）
- [x] 6.3 回归既有判定项无退化。验证：改动前后各跑一次 `check --json`，除新增项外其余项的 PASS/FAIL 与 detail 一致。（after = 26 项 / 25 PASS / 1 FAIL，唯一 FAIL 为存量“外部入口泛解析”；before 的 21 项 PASS 全部保持；`--json` 已修为合法 JSON，项数与统计由 `json.loads` 得出；证据见同上 §6.2 / §6.3）

## 7. 集成复验（`101`）

- [x] 7.1 供给**幂等**：连续两次供给后，unit 参数、`prometheus.yml`、面板与 registry / containerd 配置**内容一致**（无重复、无漂移）。验证：两次 `check --json` 结果一致，且关键文件二次 diff 为空。（10 项指纹二次供给前后全一致，含新增采样脚本 / 两个单元 / `cpu.max`；面板目录仍 4 个、无重复；`CPUQuotaPerSecUSec` 保持 `4s`；证据见同上 §7.1）
- [x] 7.2 「谁在吃机器」端到端：跑一次构建，能把 CPU 峰值**归因到消费者**。验证：构建前后 `container_cpu_usage_usec_microseconds` 按 `namespace` 的增量仍记（能定位到容器类消费者），构建这一类经**执行器级采样**（`andops_buildkit_executor_cpu_seconds_total`，见 D6）的增量定位（记录查询与数值）；同时记录该粒度**答不了**什么（以 3.1 / 3.3 的结论为准）。（实测：执行器 +117.7 s / 墙钟 31 s ≈ 3.75 核、`nr_throttled` +293；同期 `container_*` 仅 `default` +0.1 s、`k8s.io` +29.4 s（集群背景）——容器口径答不了构建；Prometheus 侧 `increase`=`131.36`、`rate`=`2.61` 可查；采样 15 s，答不了"哪一次构建 / 哪个 step"与秒级归因；证据见 `dev-notes/test-reports/extend-machine-observability-and-cpu-cap/unit-report.md` §7.2 复验）
- [x] 7.3 限额生效端到端：构建期间 `buildkitd` 的 CPU 用量不持续越过声明上限。验证：构建期 `/buildkit/cpu.stat` 的 `nr_throttled` 出现增量、CPU 消耗不超过声明上限，且 `/buildkit/cpu.max` 与声明值一致。（`container_cpu_nr_throttled_total` **不含 executor**，不能作为判据——见 3.1）（实测：供给单元 `active/success`；`/buildkit/cpu.max=400000 100000` 在 `buildkitd` 重启后仍成立；构建 160 秒 CPU / 41 秒墙钟 ≈ 3.9 核（声明 4 核），`nr_throttled` 增量 401；证据见 `dev-notes/test-reports/extend-machine-observability-and-cpu-cap/unit-report.md` §7.3）
- [x] 7.4 部署副本同步：`.opencode/skills/and-machine-manage/**`。验证：`python skills/_shared/tests/check_skill_copy_sync.py` 通过。
- [x] 7.5 全量单元测试一条命令跑完为绿。验证：先注入 `norms/agents-defaults.yaml` 的 `machine` 段（`references/machine-standards.md` §三：调用方 [必须] 经 env 注入；裸跑会命中 `common.sh` 的 `${X:?}` 守卫而失败），再 `for f in skills/and-machine-manage/tests/*.test.sh; do "$SH" "$f" || exit 1; done` 退出码 0（实测 14/14）。

## Workflow follow-up

- 经 `and-feature-qualify` 收口为可准入分支（分档测试 + 证据落 `dev-notes/test-reports/`）——**本 change 的目标机验证在此执行**。
- 经 `and-feature-admit` 按门禁并入 master 并归档本 change。
