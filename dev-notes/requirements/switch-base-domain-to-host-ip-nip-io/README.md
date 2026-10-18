# 迭代需求：switch-base-domain-to-host-ip-nip-io

> 本迭代把 101 的外部入口**基域名取值形态**由名字型（`m101.lo`）换成地址型（`192.168.56.101.nip.io`）：前者的解析只能由本机 dnsmasq 提供，要求每个客户端把 101 当 DNS 用；后者的解析由公共通配服务提供，任何能查公网 DNS 的客户端都可达——与「开发 / 测试环境由人经浏览器打开」这一消费场景对齐。host 形状（`host = <ns>.<基域名>`）、归属（基域名属机器事实）、就绪三态与消费侧取值口径**均不变**。
> 本文件是**迭代层需求文档（权威）**（`norms/AGENTS-docs.md` §1.8）；openspec change `switch-base-domain-to-host-ip-nip-io` 引用本文档。
> 最后更新：2026-10-18

## 一、外仓承接项（myagent / mynewapi）

> 本 change 只改 andops 侧（规范 / 机器声明面取值 / 声明守卫与用例 / 目标机供给）；以下属外仓实现范围，供其自身 change 承接。

- **`myagent`：ingress 按新 host 重部署**：该仓全部环境的 host 字面由 `<ns>.m101.lo` 变为 `<ns>.192.168.56.101.nip.io`。基域名仍**从机器声明面读取并作为入口运行时参数传入**，[禁止] 在外仓写死 `nip.io` 后缀。
- **`mynewapi`：ingress 按新 host 重部署**：同上；两仓各自重部署后，旧 host 不再有路由。
- **旧 `*.m101.lo` ingress 规则清理**：旧规则已无解析入口（`*.m101.lo` 在编排机与目标机均 `NXDOMAIN`），残留无害但脏；由两仓各自 change 清理。
- **旧链接一次性失效**：文档 / 收藏 / 聊天记录中的 `*.m101.lo` URL 不再可用；本迭代**不做**双 host 并存或兼容重定向（保留两套 host 会让「基域名」出现第二份真相）。

## 二、非目标

- 不撤 101 的 dnsmasq 供给：它降级为**离线镜像**（内容仍是 `(BASE_DOMAIN, HOST)` 的纯函数），供无公网 DNS 的场景兜底。
- 不改 host 形状、就绪三态与两输入（机器 / 环境）分工；不改消费侧取值口径。
- 不做 TLS / 证书。
- 不在本仓实现外仓的 ingress 重部署（仅登记上表承接项）。

## 三、引用关系

- 本文档为迭代层权威需求（`norms/AGENTS-docs.md` §1.8）。
- openspec change `switch-base-domain-to-host-ip-nip-io` 的 `proposal.md` / `design.md` 引用本文档。
- 基域名 / host 形状与归属权威：`norms/AGENTS-deploy.md` §4.1。
- 机器域行为标准：`skills/and-machine-manage/references/machine-standards.md` §4.10。
