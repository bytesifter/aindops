# Proposal

## Why

机器域声明面（`.opencode/machines/<machine>.env`）目前只有 `PROXY_ENABLE` / `PROXY`，**没有 DNS 键**：目标机 DNS 上游由宿主 hypervisor 的 NAT DHCP 下发，宿主换网段后该值陈旧且不可达，被测机只会忠实地"自动获取"这个死地址。现有 `netprep_heal_dns` 有两个缺口——(a) **非持久**：只做运行时 `resolvectl dns <dev>`，DHCP 续约 / 重启即被覆盖；(b) **只在供给期调用**：除 `provision` 与 `configure-buildkit` 外没有任何触发点，故障真正发生的那天它不在场。此外机器域标准的能力面与键清单里**都没有"出网"这一项**，规则只散落在脚本里。

## What Changes

- 声明面新增 `DNS_SERVERS`（非密，默认 `223.5.5.5 114.114.114.114`）：`scripts/lib/common.sh` 导出、`.opencode/machines/README.md` 键清单登记、行为标准 §三（机器配置）与 §四（能力面）补"出网 / 网络预处理"。
- `netprep` 的 DNS 自愈改为**持久化 + 可重复触发**：持久化落目标机网络配置（netplan `nameservers` 或等价），保留"先探测、不可解析才注入、幂等"语义；`repair` 与就绪判定纳入该动作，形成「发现不可解析 → 可修」的闭环。
- 出网策略写入行为标准：DNS 取 `DNS_SERVERS`；代理维持显式开关 `PROXY_ENABLE` + 下载助手"代理失败回落直连"（现存行为），二者均可按机器覆盖。
- **非目标**：不改宿主 hypervisor 的 NAT DHCP 配置（那是最小的一处人工修复，另记文档）；不引入默认网关声明（`GATEWAY`）与"宿主即默认网关 / DNS"架构。

## Capabilities

### New Capabilities

无。

### Modified Capabilities

无 —— `and-machine` 的行为标准唯一权威在 skill 内部 `references/`（随 skill 分发），本仓 spec 按既有规则**只作采用声明与指针**："行为标准（references/）变更 → spec 本体 SHALL 保持指针声明不变，**不产生 spec delta**"。故本 change 设 `skip_specs: true`。

## Impact

- **改动**：`.opencode/skills/and-machine/scripts/lib/common.sh`（导出 `DNS_SERVERS`）、`scripts/lib/netprep.lib.sh`（持久化 + 幂等）、`scripts/provision/repair.sh`（纳入自愈触发）、`scripts/checks/check.sh`（DNS 探针语义与提示）、`references/machine-standards.md`（§四能力面 / §三机器配置）、`.opencode/machines/README.md`（键清单）。
- **依赖**：被测机为 Ubuntu（netplan / systemd-resolved）；配套项目侧 change `add-egress-declaration`（myagent 仓）以键名与取值对齐。
- 无破坏性变更；`skip_specs: true`。
