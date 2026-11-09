# 端到端测试报告 switch-base-domain-to-host-ip-nip-io

- 时间：2026-10-18
- 应用：andops
- 分支：`feature/switch-base-domain-to-host-ip-nip-io`
- 档位（profile）：delivery
- 标准版本：1.2

## 摘要

- 用例数：0
- 通过：0
- 失败：0
- 覆盖率：未测量
- 结论：不适用（已声明 `env: "skip"`，且浏览器级链路的承接方在外仓）

## 说明

- **环境层不适用**：`.opencode/andops.yaml` 的 `env: "skip"`，且本仓无 `deploy/deploy.sh` 标准入口、无运行时产物 → 端到端无对象。
- **浏览器级验证的前置条件未满足**：本 change 只改 andops 侧（基域名取值 / 守卫 / 规范）；浏览器打开 `http://<ns>.192.168.56.101.nip.io` 需要外仓 `myagent` / `mynewapi` 按新 host **重部署 ingress**——该重部署不在本仓实现，登记为承接项（见 `dev-notes/requirements/switch-base-domain-to-host-ip-nip-io/README.md` §一）。
- 已覆盖的相邻证据：编排机侧 DNS 可达性（`Resolve-DnsName andops-probe.192.168.56.101.nip.io` → `192.168.56.101`）记在 `integration-report.md` 3.3。

## 关键风险

- 首个真实浏览器访问发生在**外仓重部署 ingress 之后**；届时若 host 派生仍由入口按机器面基域名合成，则应零额外改动即可打开。若外仓曾写死后缀，会在该步暴露——这正是承接项要求「[禁止] 外仓写死 `nip.io` 后缀」的原因。
- 旧 `*.m101.lo` 链接一次性失效（无兼容重定向），影响范围限于本机文档 / 收藏 / 聊天记录。
