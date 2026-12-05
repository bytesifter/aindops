# Proposal

## Why

F-61 的 `recycle --reclaim-stale` 判据（`norms/flow/AGENTS-deploy.md` §3.2）至今只有离线证据：归档 change `2026-11-26-recycle-pod-health-aware` 的真机任务 4.1 / 4.2（带开关回收）/ 5.1 全记 `not_executed`（`tasks.md:21-23,27`）；2026-11-26 准出报告步骤 8/9 记「真机 stale 样本不可构造」（`dev-notes/feature/2026.11.25-evidence-reclaim-chain/test-reports/qualify-report.md:50`，另见 `:14`）；台账 F-180 记同一事实并已把需求侧裁决交给 `aind-machine-provision`（`dev-notes/issues.md` F-180）。

不可构造的根因是两类事实叠加：

- **平台事实**：kubelet 按 pod 的 `activeDeadlineSeconds` 终止容器，目标机上不存在可观测的「超 deadline 仍 Running」pod；健康 Job 拒收只能证明守卫生效，不能证明 stale 放行分支在真机上可达。
- **安全事实**：停 kubelet 属机器域写动作（`MACHINE_SCOPE_UNITS` 含 `kubelet`），在共享测试机上等于环境级破坏（影响同机全部租户）；改系统时间不在 `act` 机制闭集内，且会波及 TLS / registry / 日志，恢复不可保证。两者都被安全地板挡在共享机之外（`norms/core/safety-redlines.md` §二；`.dsh/machines/101.env` 的 `OWNER_GATE=on` 与「本机为共享测试机（多项目租户同机）」自述）。

判据与 kubelet 真实行为的偏差（例如宽限期计算、pod 状态读取窗口）只能由真机暴露；`fail-closed` 是缺省兜底，不是验收。本 change 做需求侧方案裁决：把真机 stale 样本的构造收敛为**声明式、可回退、不引入生产破坏面**的机器域能力。

## What Changes

- **方案裁决**：采用**专用样本机**路径（可停 kubelet），**不**采用混沌注入授权面。专用样本机是「同机无其他租户」的机器事实；停止 kubelet 仍按环境级破坏过机主闸门。
- **机器声明面**：新增 `SAMPLE_MACHINE=on`（缺省 off / 缺键 = 非样本机）与 `SAMPLE_WINDOW_TTL_SECONDS`（`on` 时必填、无脚本默认、越界即拒绝）；样本窗口 [必须] 显式 `--machine`，[禁止] 缺省取 `machines/active`，[禁止] 在共享测试机 / 生产机声明。
- **能力单元形态**：**不**向 `scripts/provision/capabilities.tsv` 新增基线单元。样本窗口是**过程型意图**（`stale-sample-window`），`pre` = `ensure-k8s` + `ensure-kubelet-autostart`；拓扑插入点 = 作为这两个既有单元的下游消费者，不改全量计划与 `--only` 闭包。
- **执行面**：`machine.sh sample` 增 `open` / `close` / `status`；`open` 走 G7（确认单含租户证据 + 回执两段式）、写状态文件、安排有界自动回退；`close` 幂等启回 kubelet 并清态；[禁止] 申请红线豁免或新增机制闭集。
- **消费方边界**：夹具与 `recycle` 属项目域，由消费方在自己的分支 `ns` 内按「测试验证类受控变更动作」执行；机器域只停 / 启 kubelet，不创建 workload、不向项目域传递写指令。`recycle` 的 `ns` 删除在 kubelet 停止期间会等待，由窗口 TTL 自动回退后完成。
- **规范与守卫**：`machine-standards.md` 增样本窗口规则与 `pre` 意图；`AGENTS-deploy.md` §3.2 / §九 增消费方边界与声明口径（stale 判据与 `--reclaim-stale` 开关零改动）；增离线守卫用例；`.dsh` 镜像同步。
- **不引入生产破坏面**：能力仅在开发 / 测试机器域、仅在声明的专用样本机、仅在有界窗口内成立；生产部署不在范围；不触碰应用制品；不改变共享机现状。

## Capabilities

无 spec 变更（skip_specs: true）。本仓 `openspec/` 不设 `specs/`（见 `AGENTS.md` §六.9）；行为落点如下（能力行为随包落 `skills/`，规范语义落 `norms/`）：

- **机器域能力规则**：`skills/aind-machine-provision/references/machine-standards.md` 新增 §4.17（专用样本机与样本窗口的声明、门、有界回退、边界）与 §八.2 的 `stale-sample-window` 过程型意图（`pre` 拓扑插入点）。
- **skill 编排**：`skills/aind-machine-provision/SKILL.md`（`sample` 入口、义务、停止纪律与安全红线）。
- **执行体**：`skills/aind-machine-provision/scripts/machine.sh`（`sample` 分派）与 `scripts/sample/sample.sh`（`open` / `close` / `status`：G7 + 租户证据 + 状态文件 + 定时回退 + 留痕）。
- **消费方契约**：`norms/flow/AGENTS-deploy.md` §3.2（stale 真机样本构造边界）与 §九（样本机声明 / 显式 `--machine` / 不写项目声明面）。
- **守卫**：`skills/aind-machine-provision/tests/sample-window.test.sh`（离线前提、G7、状态与回退用例）。

## Impact

- **机器域 skill（仅本仓）**：`SKILL.md`、`references/machine-standards.md`、`scripts/machine.sh`、`scripts/sample/sample.sh`（新增）、`scripts/lib/common.sh`（后果声明）、`tests/sample-window.test.sh`（新增）、`.dsh/skills/aind-machine-provision/**` 镜像。
- **规范**：`norms/flow/AGENTS-deploy.md` §3.2 / §九（只增样本机构造边界与声明口径，不改 stale 判据）。
- **零改动**：`scripts/provision/capabilities.tsv`（不新增基线单元，全量计划 / `--only` 闭包不变）、`deploy/deploy.sh`（判据与开关不变）、`norms/agents-defaults.yaml`（TTL 为声明必填，不设默认）。
- **破坏面**：仅专用样本机；[禁止] 共享测试机 / 生产机；窗口有界 + 自动回退 + G7；不触碰应用制品。
- **成本**：需一台专用样本机（一次性验收窗口 + 机器占用）；共享机与既有流程零变化。

## 上游引用

- 需求来源与证据：`dev-notes/issues.md` F-180；`openspec/changes/archive/2026-11-26-recycle-pod-health-aware/tasks.md:21-23,27`；`dev-notes/feature/2026.11.25-evidence-reclaim-chain/test-reports/qualify-report.md:14,50`。
- 判据与机器面约定：`norms/flow/AGENTS-deploy.md` §3.2（stale 判据）、§九（机器取值三态与声明面）。
- 机器域能力模型：`skills/aind-machine-provision/references/machine-standards.md` §4.1（能力单元与 `pre`）、§五.2（G7）、§八.2（过程型意图）。
- 安全地板：`norms/core/safety-redlines.md` §二（目标机写 / 测试验证受控变更门槛）、§三（不可逆动作）。
- 共享机事实：2026-11-26 在 `101` 上实测（历史事实，保留机器名与日期）；`.dsh/machines/101.env` 的 `MACHINE_SCOPE_UNITS` / `OWNER_GATE=on`。

## 触碰路径

```text
skills/aind-machine-provision/SKILL.md
skills/aind-machine-provision/references/machine-standards.md
skills/aind-machine-provision/scripts/machine.sh
skills/aind-machine-provision/scripts/sample/sample.sh
skills/aind-machine-provision/scripts/lib/common.sh
skills/aind-machine-provision/tests/sample-window.test.sh
.dsh/skills/aind-machine-provision/**
norms/flow/AGENTS-deploy.md
```
