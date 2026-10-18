# Tasks

## 1. 规范与机器面取值

- [x] 1.1 `norms/AGENTS-deploy.md` §4.1 增一条不变式（基域名若编码机器地址，所编码地址 [必须] 与 `HOST` 一致），并记明基域名的解析方可为公共通配服务、此时机器侧供给降级为离线镜像；完成后 `python skills/_shared/tests/check_norms.py` 通过
- [x] 1.2 `norms/agents-defaults.yaml` 的 `machine:` 段把 `(如 m101.lo)` 示例改为形态示例（如 `<HOST>.nip.io` / 命名域两者并列），不改默认值 `""`；完成后该文件可被 YAML 解析且 `base_domain` 仍为空
- [x] 1.3 `.opencode/machines/101.env` 的 `BASE_DOMAIN` 由 `m101.lo` 改为 `192.168.56.101.nip.io`；完成后 `grep '^BASE_DOMAIN=' .opencode/machines/101.env` 输出新值，且 `HOST` 未变

## 2. 声明守卫与用例

- [x] 2.1 `skills/and-machine-manage/scripts/lib/addressing.lib.sh` 在 `addressing_require_base_domain` 中加地址一致性判定（基域名以点分 IPv4 打头时须等于 `HOST`；失配非零且原因同时含两个值，[禁止] 降级为 advisory）；完成后既有 `bash skills/and-machine-manage/tests/addressing.test.sh` 仍全绿
- [x] 2.2 `skills/and-machine-manage/tests/addressing.test.sh` 新增两条用例：IP 形态一致 → 放行；失配 → 非零、原因同时含基域名与 `HOST`、且不产生 advisory 行；完成后该测试脚本用例数由 27 增至 29 且全绿
- [x] 2.3 `skills/and-machine-manage/references/machine-standards.md` §4.10 补供给前置条件（指向 `./norms/AGENTS-deploy.md` §4.1，不复述规则正文）；完成后无重复规则正文，`norms/AGENTS-deploy.md` 仍为唯一权威
- [x] 2.4 同步 `.opencode/skills/and-machine-manage/**` 自装副本；完成后 `python skills/_shared/tests/check_skill_copy_sync.py` 通过

## 3. 目标机供给与可达性

- [x] 3.1 对 101 执行供给（`provision` 下的 `configure-addressing`）；完成后目标机 `systemctl is-active dnsmasq` 为 active，且 `/etc/dnsmasq.d/99-andops-addressing.conf` 含 `address=/192.168.56.101.nip.io/192.168.56.101`
- [x] 3.2 目标机读面核对：`check` 的「外部入口泛解析」由 `FAIL` 变 `PASS`、`:advisory` 由 `SKIP` 变 `PASS`；完成后两项输出记录进测试报告
- [x] 3.3 编排机（Windows）侧可达性核对：`Resolve-DnsName andops-probe.192.168.56.101.nip.io` 返回 `192.168.56.101`；完成后结果记录进测试报告（此步不依赖外仓重部署）
- [x] 3.4 反向核对守卫在真机生效：把 `HOST` 临时改为 `192.168.56.102` 跑一次 `check`，确认该项转红且原因同时含两个值，随后复原；完成后两次输出成对记录

## 4. 外仓承接与收口校验

- [x] 4.1 写 `dev-notes/requirements/switch-base-domain-to-host-ip-nip-io/README.md`，登记三项外仓承接：`myagent` / `mynewapi` 按新 host 重部署 ingress、旧 `*.m101.lo` 规则清理、旧链接一次性失效；完成后文件含这三个项目名与三项动作
- [x] 4.2 运行 `openspec validate switch-base-domain-to-host-ip-nip-io --strict` 通过；完成后记录输出

## Workflow follow-up

- 归档本 change（在项目评审要求满足后）。
- 外仓 `myagent` / `mynewapi` 完成 ingress 重部署后，回填 `dev-notes/requirements/switch-base-domain-to-host-ip-nip-io/README.md` 的承接状态。
