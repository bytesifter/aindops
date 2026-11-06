# Proposal

## Why

机器域供给（`provision` / `repair`）只有「整集执行」一种粒度，而计划里恒含 `ensure-k8s`（`risk=env`）。后果是：**修任何一个普通能力单元，都必须先付一次环境级破坏的价**。

这不是理论推断，2026-11-05 在 101 上实测到完整链条：

- 只读就绪判定 30 项 PASS、1 项 FAIL —— `算力限额:buildkitd`（executor cgroup `/buildkit/cpu.max` 无上限），归 `ensure-buildkit`，与环境层毫无关系。
- 按标准跑 `repair`：机主闸门 HOLD（退出码 3，零写流量），确认单计划范围 = `ensure-k8s`，后果 = 「将 kubeadm reset 并重建集群，抹除全部 ns/workload/PVC 对象」；现场证据 = 6 个非基线租户命名空间 + 5 个在用的 `pvc-*` 宿主目录。
- 该后果是**真实**的，不是文案恐吓：`configure-k8s.sh` 第 55 行**无条件**调 `mt_reset_k8s`（kubeadm reset + `rm -rf /etc/kubernetes /var/lib/kubelet /var/lib/etcd`），不判断集群是否已健康。

于是操作者被锁进二选一：**要么为一个 CPU 配额抹掉 6 个租户的环境**，**要么什么都不修**。标准内不存在第三条合法路径——

- 机制闭集（`fs` / `service` / `package` / `runtime` / `cluster` / `git`）没有「写 cgroup 上限 / 构建镜像」这类操作，`act` 表达不了；
- `AM_CAPABILITIES` 只是清单**路径**覆盖，拿它裁剪清单去躲闸门属于绕闸门（红线明令禁止）。

结论：缺的不是某个 `--flag`，而是**「选择型供给」这一能力面**——供给必须能表达「这次只收敛这一段」，同时**不得**因此获得绕开闸门的自由。

## What Changes

`skills/and-machine-manage/`（含 `.opencode` 副本）：

- **新增 `--only <单元>[,…]` 选择型供给**（`provision` / `repair` 共用）：选择集 = 指定单元 + 其 **`pre` 传递闭包**，拓扑序只在选择集内排布；未指定的单元不执行。
- **闸门判定输入同步收窄到选择集**：闭包内的 `risk=env` 单元**照旧**触发确认单 + 回执两段式（HOLD / 退出码 3）。选择只能**缩小**计划，[禁止] 放大、[禁止] 绕过闸门。
- **缺省行为不变**：不给 `--only` 即整集供给（现行语义），向后兼容。
- **修 `--plan` 派发缺口**：`machine.sh` 现在不认 `--plan`（SKILL.md 与 `provision.sh` 都声明支持），直接报「未知参数」；本次一并让唯一入口转发 `--plan` 与 `--only`。
- `references/machine-standards.md` §4.1 增补「供给选择粒度」规则；`SKILL.md` 入参表登记两个参数。
- 新增离线测试 `tests/capability-selection.test.sh`（假 `ssh` 桩，不连目标机）。

## Capabilities

### New Capabilities

（无——机器域能力行为随包维护在 `skills/and-machine-manage/references/machine-standards.md`，`openspec/` 不设 specs，依据 `AGENTS.md` §六.9；`.openspec.yaml` 置 `skip_specs: true`）

### Modified Capabilities

（无——同上）

## Impact

- **改动面**：`skills/and-machine-manage/` 的 `SKILL.md`、`references/machine-standards.md`、`scripts/machine.sh`、`scripts/provision/provision.sh`、新增 1 个测试文件；`.opencode/skills/` 副本同步（随包副本，一改两处）。
- **不分发**：`metadata.distribute: false`，无下游项目承接项（`norms/AGENTS-docs.md` §三「契约影响下游」行不适用）。
- **安全面（不变）**：G1–G7 七道护栏一字不改；G7 的放行凭据仍是「确认单 + 当日范围回执」，`--only` 不产生任何新凭据，也不降低门槛。
- **不解决的邻近问题（刻意划出，另案）**：`configure-k8s.sh` 无条件 reset（健康集群上的幂等语义），是「环境级代价」的根因之一；本 change 只提供窄路径，不改 reset 语义。
- **后继消费方**：`add-runner-go-image`（补 Go 测试 runner）依赖本 change 提供的窄路径，才能在不 reset 的前提下把镜像推进本地 registry。
