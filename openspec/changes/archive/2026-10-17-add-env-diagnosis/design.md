# Design

## Context

见 `proposal.md` 的 Why。支撑本设计的关键现状（已在本轮只读取证中确认）：

- 目标机 `101` 的 per-link DNS 来自宿主的 VirtualBox **NatNetwork DHCP**（option 6 = `192.168.31.1`，宿主已不认识该地址）；`/etc/netplan/` 下无 `99-andops-dns.yaml`（自愈从未落盘）。
- `netprep.lib.sh` 的 `netprep_netplan_content` 当前**只写** `nameservers`；目标机 `enp0s3` 为 `dhcp4: true`，故 DHCP 下发的解析器默认会**并入** per-link。
- `and-machine` 为「仅本仓」skill；`and-readiness` 为「可分发」skill。
- `and-machine` 的 spec 为指针式（行为正文变更不产 spec delta）；`and-readiness` 的机器面现有判据为"经入口 `check --json` 观测环境就绪"。

## Goals / Non-Goals

**Goals:**

- 让目标机对"上游（宿主）网络供给变化"**自足**：持久化声明值并**真覆盖** DHCP 下发的陈旧解析器。
- 让"宿主影响 → 机器症状"在就绪度报告中**可见**，且不破坏"每面一个判者"。

**Non-Goals:**

- 不把宿主 / hypervisor 建模进系统（决策 C）；不新增宿主域 skill；不自动改 VBox。
- 不做**周期化巡检 / timer**（见 Open Questions）。
- 不改项目声明面；不改宿主侧配置。

## Decisions

1. **宿主不进模型（决策 C）。** 宿主是环境级、hypervisor 特定、非项目级；其对 andops 的相关影响可从**目标机症状**观测（`and-machine check` 的 DNS / 可达性项）。故不新建"虚拟化宿主域"skill，宿主侧取值由 runbook 人工执行。**替代**：`B`（新建宿主域 skill、adapter 化 VBox）——否决：为单点问题引入 vendor 耦合与一个新的"仅本仓"域，收益不抵。

2. **"真覆盖"而非"并存"。** 在 netplan 持久化文件加 `dhcp4-overrides: use-dns: false`，显式忽略 DHCP 下发的 DNS，使 per-link 只含声明面 `DNS_SERVERS`；networkd 兜底 drop-in 相应加 `[DHCPv4] UseDNS=no`。**替代**：只写 `nameservers`（现状）——否决：陈旧 DHCP 解析器会与声明值并存，解析"能通但很慢或失败"。保留"**先探测、不可解析才注入、幂等**"语义：仅不可解析时注入。

3. **只读转述、不抢判者。** 机器底座可见面**只**转述 `and-machine check` 的结论并计入报告；判定权仍归 `and-machine`。**替代**：让 `and-readiness` 自行判机器底座——否决：违背"每面一个判者"，且 `and-readiness` 为可分发、`and-machine` 为仅本仓。

4. **spec 用 ADDED，不用 MODIFIED。** 现有机器面行为（经入口 `check --json`）不变，本次是**新增关切**（机器底座转述）；按 spec-driven 指引以 ADDED 追加 requirement，避免重写既有 requirement 块而在归档时丢细节。

5. **不新增独立能力 spec。** `exec-env` 范式的前提是引入**新的声明面 / 契约**；本次无新声明面（`DNS_SERVERS` 早在机器声明面），故能力并进 `and-readiness` 的 requirement，不建 `specs/<新能力>`。

6. **保持 `and-machine` 「仅本仓」。** 本次增强不改其分发属性；`and-readiness` 的转述面在下游项目因 `and-machine` 不可用而**跳过**。

## Risks / Trade-offs

- [压制 DHCP DNS 会影响依赖 DHCP 下发内部解析器的场景（split-horizon）] → 声明面 `DNS_SERVERS` 即权威，可显式声明内部解析器；语义为"声明即覆盖"。
- [下游项目无 `and-machine`] → 转述面记**跳过（不适用）**、不判红；避免把"仅本仓"能力的缺失变成假红项。
- [`and-machine check` 需目标机可达] → 不可达时记记账 / 跳过并给原因，不臆断。
- [netplan 与 networkd 两条持久化路径的压制要等价] → 两处分别实现并各自验证（`resolvectl dns <dev>` 仅含声明值）。

## Migration Plan

- 部署：运行 `and-machine` 的 `provision` 或 `repair`（唯一权威入口）使新 netplan 内容落盘；复用现有幂等"内容一致即跳过"。
- 验证：目标机 `resolvectl dns <dev>` 仅含 `DNS_SERVERS`（不再含陈旧 DHCP 解析器）；`getent hosts <域>` 恢复。
- 回滚：netplan 路径删 `/etc/netplan/99-andops-dns.yaml` 后 `netplan apply`；networkd 兜底路径删对应 drop-in 后重启 `systemd-networkd`。

## Open Questions

- **是否周期化巡检（timer / 巡检 cadence）**：本期不做——本次以"宿主侧进 runbook + 机器侧真覆盖"收敛；若要"宿主再变也自动纠回"，另立 change 评估（涉及 `and-machine` 的周期单元，且需与 `machine-standards` §4.3「回收无定时」的边界条款调和）。
