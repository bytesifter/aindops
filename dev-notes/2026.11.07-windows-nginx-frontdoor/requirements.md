# 迭代需求：windows-nginx-frontdoor（Windows 宿主前门）

> 现状用 `netsh interface portproxy` 把 `0.0.0.0:80` 四层转发到 `192.168.56.101:80`：不改写 `Host`，
> WLAN 客户端用 `.192.168.31.4.nip.io` 到 ingress 只拿到 404；且 `iphlpsvc` 长期占用 `:80`，
> 七层代理无法接管。本迭代在宿主建立 nginx 七层前门并服务化，使 WLAN 客户端可用 `.31.4` 域名透明访问后端。

本文档是**迭代层需求文档（权威）**（`norms/AGENTS-docs.md` §1.8）；openspec change
`windows-nginx-frontdoor` 引用本文档。

## 需求清单

| 编号 | 需求 |
|------|------|
| R-1 | 前门取代 portproxy：删除 `0.0.0.0:80 -> 192.168.56.101:80`，nginx 监听 `0.0.0.0:80` 七层反代 |
| R-2 | `Host` 归一化：`.31.4` / `.56.1` → `.56.101`，其余原样透传 |
| R-3 | 系统服务化：NSSM 包装、开机自启、异常自动重启 |
| R-4 | 日志与 pid 全量外置 |
| R-5 | SSE 与大 body 与后端 ingress 对齐 |
| R-6 | 边缘 XFF **覆盖**阻断伪造 |
| R-7 | 切换顺序安全，回滚命令可用 |
| R-8 | 运行手册可原样执行 |

## 优先级

| 编号 | 优先级 |
|------|--------|
| R-1 | 高 |
| R-2 | 高 |
| R-3 | 高 |
| R-4 | 中 |
| R-5 | 高 |
| R-6 | 高 |
| R-7 | 高 |
| R-8 | 中 |

## 判据摘要

- R-1：`netsh interface portproxy show v4tov4` 为空；`:80` 监听者的 `OwningProcess` 属 nginx
- R-2：`.31.4` 域名请求 200；显式 `Host: .56.101` 打宿主 200；未知 Host 404；地址栏不跳转
- R-3：`Get-Service nginx` = `Running` / `Automatic`；`Restart-Service` 后仍 `Running`；`AppExit Default` = `Restart`
- R-4：access / error / `nginx.pid` / service stdout / service stderr 均在 `C:\Users\nixgn\Downloads\logs`；access 行含 `host=` `upstream=` `rt=` `urt=` `xff=`
- R-5：`stream:true` 单请求分块持续 >60s、收 `[DONE]`、无 504；块间隔连续；`client_max_body_size 32m` 生效
- R-6：携带 `X-Forwarded-For: 1.2.3.4` 的请求在 access 记 `xff=<客户端>` `incoming_xff=1.2.3.4`；上游仅收到客户端地址
- R-7：临时端口预校验 → 删 portproxy → 真实 `nginx -t` 通过 → 启动；回滚命令固化在手册（本迭代不演练，按用户指示）
- R-8：手册记录配置位置 / 校验 / 重载需提权 / 启停 / 日志字段 / XFF 语义 / 回滚 / 轮转待办

## 非目标

- 不启用 HTTPS / TLS（内网，用户明确排除）。
- 不做端到端真实客户端 IP 的集群与应用侧改造（见下游承接项）。
- 不做多后端负载均衡 / 健康检查 / 高可用（当前仅 `.101` 存活）。
- 不改 `mynewapi` / `new-api` 的代码与 Helm values。
- 不做 nginx 日志轮转自动化（仅记录待办）。

## 下游承接项

| 对象项目 | 要改什么 | BREAKING | 归属 |
|---|---|---|---|
| `mynewapi`（部署仓 + 应用配置） | 端到端真实客户端 IP：ingress ConfigMap `use-forwarded-headers: "true"` + `compute-full-forwarded-for: "true"`；应用 env `TRUSTED_PROXIES=192.168.56.101,192.168.56.1` | 否（补信任链，不改既有行为语义；但会改变 `ClientIP()` 观测值与按 IP 限流的分桶粒度） | `mynewapi` 仓自建 change，本 change 不做 |

## 遗留风险（非下游契约义务）

宿主侧产物（`nginx.conf`、NSSM 服务注册、portproxy 删除、日志目录）**不入库**；仓内只留 change 产物与运行手册，
宿主状态的重建依赖手册而非代码。

## 引用关系

- 本文档为迭代层权威需求（`norms/AGENTS-docs.md` §1.8）。
- change `windows-nginx-frontdoor` 的 `proposal.md` / `design.md` 引用本文档。
- 运行手册：`docs/user-guide/windows-nginx-frontdoor.md`。

**最后更新**：2026-11-07
**版本**：1.0
