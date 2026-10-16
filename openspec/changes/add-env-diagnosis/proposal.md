# Proposal

## Why

宿主（VirtualBox）换网段后，其 NAT 网络 DHCP 仍下发**陈旧解析器**（实测 `192.168.31.1`，宿主自己也已不认识它），目标机（`101`）全量域名解析挂起；而 andops 的 DNS 自愈只在 `provision` / `repair` 那一刻求值一次、且"**能解析就不注入**"，之后无任何巡检——故障长期**静默**（本次 `101` 即为此态：`check` 能报 FAIL，但没人跑）。

经本轮判定的**根因在宿主侧配置**（VBox NatNetwork DHCP option 6）。但按既定决策 **C —— 宿主不进模型**：andops 不新增"宿主域"，而是把"宿主变化的影响"以**目标机症状**兜住。本变更因此只做两件正交的事：**机器侧自愈增强**（治复发）与**就绪面可见**（治静默）。

## What Changes

- **机器侧出网自愈增强（`and-machine`）**：`netprep` 持久化注入声明面 `DNS_SERVERS` 时，**同时压制 DHCP 下发的 DNS**（netplan `dhcp4-overrides.use-dns: false`；networkd 兜底同义处理），避免陈旧 DHCP 解析器与声明值在 per-link 并存、导致解析"能通但很慢或失败"。保持"**先探测、不可解析才注入、幂等**"语义不变。
- **就绪面可见（`and-readiness`）**：机器面在"经入口就绪读面 `check --json` 观测环境就绪"之外，新增**机器底座只读转述**——转述 `and-machine check` 的逐项结论，使"上游环境（宿主供给）变化 → 目标机症状"在就绪度报告中可见。**只读、不抢判者**（机器底座权威仍归 `and-machine`）。
- **非目标（显式排除）**：不新增宿主域 skill；不改宿主 / VBox（宿主侧取值由 runbook 人工执行，`C` 决策下不进模型）；不改任何项目声明面；不引入新外部依赖。

## Capabilities

### New Capabilities
<!-- 无：本次没有引入新的声明面 / 契约（DNS_SERVERS 早已存在于机器声明面），故不新建独立能力 spec（`exec-env` 范式的前提是新声明面，此处不满足）。 -->

（无）

### Modified Capabilities
- `and-readiness`: 新增"机器底座只读转述面"——机器面在经入口就绪读面之外，[必须] 只读转述 `and-machine check` 的机器底座结论（仅 andops 可用；下游项目跳过、不判红），使宿主等上游影响以目标机症状可见；[禁止] 自行动机器或重新判定机器底座。

## Impact

- `skills/and-machine/scripts/lib/netprep.lib.sh`（netplan 内容加 `dhcp4-overrides.use-dns: false`；networkd 兜底相应处理）
- `skills/and-machine/references/machine-standards.md` §4.4（出网 / 网络预处理）
- `skills/and-readiness/scripts/checks/check.sh`（机器底座只读转述）
- `skills/and-readiness/references/readiness-standards.md`（机器面语义）
- `openspec/specs/and-readiness/spec.md`（经 delta 合并新 requirement）
- **不涉及**任何项目仓；`and-machine` 仍为"仅本仓"（不分发）
