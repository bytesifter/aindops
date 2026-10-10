# Tasks

## 1. 声明面与标准

- [x] 1.1 `scripts/lib/common.sh` 导出 `DNS_SERVERS`（默认 `223.5.5.5 114.114.114.114`），验证：在 machine 上下文执行 `bash -c 'source scripts/lib/common.sh; echo "$DNS_SERVERS"'` 输出非空且可被机器声明面覆盖
- [x] 1.2 `.opencode/machines/README.md` 键清单登记 `DNS_SERVERS`，验证：清单键名与 `common.sh` 导出名逐字一致
- [x] 1.3 `references/machine-standards.md` §四能力面补"出网 / 网络预处理（DNS 自愈 + 代理注入）"、§三（机器配置）补 `DNS_SERVERS` 并写明"应用的唯一权威在本 skill"，验证：标准文本覆盖该键、持久化语义与触发点

## 2. 持久化自愈与触发

- [x] 2.1 `scripts/lib/netprep.lib.sh`：DNS 自愈改为持久化——生成/更新独立 netplan 文件（`99-andops-dns.yaml`，含 `nameservers: ${DNS_SERVERS}`），无 netplan 时退化为 networkd drop-in，并保持"先探测、不可解析才注入、幂等"语义，验证：目标机 `resolvectl dns <dev>` 显示 `DNS_SERVERS`，且 `systemctl restart systemd-networkd`（或 DHCP 续约）后仍保持
- [x] 2.2 `scripts/provision/repair.sh` 纳入该动作（幂等），验证：把目标机 DNS 人为改成不可达后跑 repair，`getent hosts mirrors.aliyun.com` 恢复解析
  - 证据（2026-10-10，101）：运行时指坏 DNS（`192.0.2.1`）→ `repair` 网络预处理 "DNS 自愈生效" → `就绪判定` PASS。原 `configure-helm` 阻断已由 change `fix-and-machine-provision-cache-contract` 解除。
- [x] 2.3 `scripts/checks/check.sh` DNS 探针语义与提示（不可解析 → FAIL 并提示可经 repair 修复），验证：人为把 DNS 指坏后 check 报 FAIL 且提示指向 repair
- [x] 2.4 `scripts/lib/netprep.lib.sh`：持久化应用成功后 `resolvectl revert <dev>`，清除该网卡**陈旧运行时 per-link override**（否则它会在 `netplan apply` 后继续遮盖持久配置）；退化分支（无 netplan/networkd）不做 revert。验证：运行时指坏 DNS 后调 `netprep_heal_dns`，`resolvectl dns` 即含 `DNS_SERVERS` 且 `getent` 恢复（无需手动重启 networkd）。

## 3. 集成验证

- [x] 3.1 在共享测试机（101）实跑一条闭环：DNS 不可解析 → repair → 解析恢复 → 重复 repair 幂等（不重复注入、无网络抖动），验证：三步输出 + `resolvectl status` 与 `netplan get` 结果
  - 证据（2026-10-10，101）：指坏 DNS → `repair` "DNS 自愈生效" + `就绪判定` PASS；**重复** `repair` → "DNS 正常"（不重复注入、无网络抖动）+ `就绪判定` PASS。陈旧运行时 override 已由 2.4 的 `resolvectl revert` 覆盖。
- [x] 3.2 与 myagent change `add-egress-declaration` 对齐键名与默认值，验证：两仓 change 文本中 `DNS_SERVERS` 的键名与默认值逐字一致
- [x] 3.3 `openspec validate add-machine-egress-declaration` 通过（`skip_specs: true`），验证：命令 exit 0
