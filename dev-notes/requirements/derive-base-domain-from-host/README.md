# 迭代需求：derive-base-domain-from-host

> 本迭代把外部入口基域名由「可独立声明的机器事实」改为**由 `HOST` 派生的纯函数**（`BASE_DOMAIN = <HOST>.nip.io`），并由机器域供给发布**机器寻址清单**；入口 / 消费方以 fail-closed 方式核对清单。动机与决策见 openspec change `derive-base-domain-from-host` 的 `proposal.md` / `design.md`。
> 本文件是**迭代层需求文档（权威）**（`norms/AGENTS-docs.md` §1.8）；openspec change `derive-base-domain-from-host` 引用本文档。
> 最后更新：2026-10-19

## 一、外仓承接项（myagent / mynewapi）

> 本 change 只改 andops 侧（规范 / 机器域 skill / 本仓机器声明面 / 消费方核对）；以下属外仓实现范围，供其自身 change 承接。**按输入对象写**，[禁止] 只写「重部署 ingress」——重部署是结果，输入不改变则结果不会变。

### 1.1 输入：机器声明面 `.opencode/machines/<machine>.env`

- **删 `BASE_DOMAIN` 键**：该键已退役；残留会让机器域 / 消费方报「已退役」。
- 保留 `HOST`（基域名的唯一来源）。
- 机器面不再有基域名副本；[禁止] 为兼容在 `deploy/envs/` 或入口脚本里另写一份。

### 1.2 输入：入口取值路径 `deploy/deploy.sh`

- 删除对 `BASE_DOMAIN` 的读取 / `--base-domain` 覆盖。
- 改为读**机器寻址清单**（默认 `/etc/andops/addressing.json`）：
  - 清单缺位 → `check --json` 非零 + 原因（fail-closed）；
  - `manifest.host != HOST` → 非零 + 原因（含两值）；
  - 采用 `manifest.base_domain` 合成 `host = <ns>.<base_domain>`。
- `check --json` 在能取得清单时仍 [必须] 输出 `host`。

### 1.3 结果：ingress 重部署

- 完成 1.1 / 1.2 后重部署；host 字面变为 `<ns>.<HOST>.nip.io`（101 上即 `<ns>.192.168.56.101.nip.io`）。
- 旧 `<ns>.m101.lo` ingress 规则清理（无人解析，残留无害但脏）。

### 1.4 顺序（fail-closed 约束）

1. 先在 101 上完成机器侧供给（清单落盘且与解析映射一致）；
2. 再改下游 1.1 / 1.2；
3. 最后重部署并清理旧 host。

顺序颠倒会让下游在清单缺位时全红（这是预期行为，不是回归）。

## 二、非目标

- 不改 `host = <ns>.<基域名>` 形状、`ns` 归属与分支生命周期。
- 不引入跨仓下发 / 共享存储通道；机器寻址清单是机器对自身配置的只读观测。
- 不把「客户机能否解析」纳入判据（`norms/AGENTS-deploy.md` §1.1 边界不变）。
- 不在本仓实现下游入口或 ingress 重部署。

## 三、引用关系

- 本文档为迭代层权威需求（`norms/AGENTS-docs.md` §1.8）。
- openspec change `derive-base-domain-from-host` 的 `proposal.md` / `design.md` 引用本文档。
- 基域名派生 / 清单核对权威：`norms/AGENTS-deploy.md` §4.1、§九。
- 机器域行为标准：`skills/and-machine-manage/references/machine-standards.md` §4.10。
- 清单落点默认值：`norms/agents-defaults.yaml` 的 `machine.addressing_manifest`。
