# Tasks

## 1. 机器侧出网自愈「真覆盖」（and-machine）

- [x] 1.1 `scripts/lib/netprep.lib.sh`：`netprep_netplan_content` 增 `dhcp4-overrides: use-dns: false`，使 per-link 只含声明面 `DNS_SERVERS`；保留"先探测、不可解析才注入、幂等（内容一致即跳过）"语义。验证：source 该 lib 后调用 `netprep_netplan_content <dev>`，输出同时含 `nameservers`（声明值）与 `dhcp4-overrides`/`use-dns: false`，且 `bash -n` 通过
- [x] 1.2 `scripts/lib/netprep.lib.sh`：networkd 兜底 drop-in 增 `[DHCPv4] UseDNS=no`，与 netplan 路径的压制语义等价。验证：生成函数输出含 `UseDNS=no`，且 `bash -n` 通过
- [x] 1.3 `references/machine-standards.md` §4.4：补"压制 DHCP 下发的 DNS（真覆盖）"规则，注入判据与幂等语义原样保留。验证：逐条比对实现与文本一致，且 §4.4 原有"不可解析才注入 / 幂等"表述未被改写
- [x] 1.4 目标机实测（`101`）：运行 `and-machine repair --machine 101`（或 `provision`），验证 `ssh root@192.168.56.101 'resolvectl dns enp0s3'` 仅含 `DNS_SERVERS`（不再含陈旧 DHCP 解析器），且 `getent hosts <域>` 恢复；重复执行确认幂等（无重复写入）

## 2. 就绪面机器底座只读转述（and-readiness）

- [x] 2.1 `scripts/checks/check.sh`：机器面增"机器底座只读转述"项——`and-machine` 可用时转述其 `check` 结论文本/结果；[禁止] 任何写动作。验证：在 andops 仓执行 `bash skills/and-readiness/scripts/checks/check.sh --json`，输出为合法 JSON 且含机器底座项
- [x] 2.2 下游项目跳过语义：`and-machine` 不可用（非 andops）时该项记 `SKIP（不适用）` + 原因、不判红、不中断。验证：在无 `and-machine` 的项目（或临时屏蔽其路径）执行 `check.sh`，机器底座项为 `SKIP` 且整体流程正常出报告
- [x] 2.3 `references/readiness-standards.md` + `SKILL.md`：机器面语义同步为"经入口就绪读面 + 机器底座只读转述；只读、不抢判者"。验证：文本与 `specs/and-readiness/spec.md` 新增 requirement 逐条一致，`SKILL.md` 与 `references/` 描述一致

## 3. 契约与集成一致性

- [x] 3.1 `openspec validate add-env-diagnosis --strict` 通过（spec delta 合法、有 capability） 。验证：命令退出 0
- [x] 3.2 端到端核对：在 `101` 上以"宿主 DHCP 仍下发陈旧解析器"为前提，确认机器侧自愈仍使解析恢复（即不依赖宿主被修正）。验证：`resolvectl dns enp0s3` 仅声明值 + `getent hosts <域>` 成功；`and-readiness` 报告中机器底座项呈现该结论
