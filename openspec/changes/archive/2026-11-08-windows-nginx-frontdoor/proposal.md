# Proposal

## Why

Windows 宿主当前用 `netsh interface portproxy` 把 `0.0.0.0:80` 原样四层转发到 `192.168.56.101:80`。该规则不改写 HTTP `Host`，WLAN 客户端请求 `mynewapi-master.192.168.31.4.nip.io` 到达 ingress 时仍是 `.31.4` 主机名，而 ingress 只登记了 `mynewapi-master.192.168.56.101.nip.io`，因此全部返回 404。同时该规则由 `iphlpsvc` 持久化并开机自启，会抢占 80 端口，使任何七层代理无法接管。

需要一个真正的前门：在 Windows 宿主上以系统服务运行的 nginx，接管 `:80`，做七层反向代理并在转发时重写 `Host`，让 WLAN 客户端用 `.31.4` 域名即可透明访问后端，而无需改动客户端或后端地址。

## What Changes

- **移除** 现有 portproxy 规则 `0.0.0.0:80 -> 192.168.56.101:80`（解除 `iphlpsvc` 对 80 端口的占用）。
- **新增** Windows 宿主 nginx 前门，监听 `0.0.0.0:80`，七层反代到 `http://192.168.56.101:80`。
- **新增** `Host` 重写：`.192.168.31.4.nip.io` / `.192.168.56.1.nip.io` 归一化为 `.192.168.56.101.nip.io`，其余 Host 原样透传，从而同时覆盖原 portproxy 的透传用途。
- **新增** 系统服务形态运行 nginx（NSSM 包装，`SERVICE_AUTO_START`，异常自动重启），随开机自启。
- **新增** 日志与 pid 落 `C:\Users\nixgn\Downloads\logs`（access / error / service stdout / service stderr / nginx.pid）。
- **新增** SSE 对齐参数：`proxy_buffering off`、`proxy_read_timeout 3600s`、`proxy_send_timeout 3600s`、`client_max_body_size 32m`，与后端 ingress 注解一致。
- **新增** 安全边界：边缘 nginx 用 `$remote_addr` **覆盖** `X-Forwarded-For`，防止 LAN 客户端伪造来源 IP。
- **可选（默认不纳入本变更）** 端到端真实客户端 IP 链路：ingress-nginx ConfigMap 开 `use-forwarded-headers` + `compute-full-forwarded-for`，应用 env 设 `TRUSTED_PROXIES`。仅做 Windows 层时，应用侧看到的对端为 `192.168.56.1` / `192.168.56.101`。

## Capabilities

### New Capabilities

无。本变更属于宿主基础设施与运行时配置，不改变 `andops` 仓内任何能力的行为语义，按 `AGENTS.md` §六.9「`openspec/` 仅作变更工作台、不设 specs」与项目 `openspec/config.yaml` 的禁止区约定，本变更以 `skip_specs: true` 显式退出 spec 产物。

### Modified Capabilities

无。

## Impact

- **宿主网络**：删除 `iphlpsvc` portproxy 规则；nginx 服务接管 `:80`。
- **新增配置**：`D:\Program Files\nginx-1.28.3\conf\nginx.conf` 由默认配置改为前门配置。
- **新增依赖**：NSSM（经 `choco` 或 `winget` 安装）作为服务包装器；nginx 1.28.3 本身无原生 Windows service 模式。
- **新增目录写入**：`C:\Users\nixgn\Downloads\logs`（已存在，SYSTEM 具备 FullControl，无需改 ACL）。
- **运维语义**：改配置需 `nginx -t` 校验 + `nginx -s reload`；nginx for Windows 不自带日志轮转，需另行约定轮转策略。
- **可选后续（不在本变更内）**：集群侧 ingress ConfigMap 与应用 `TRUSTED_PROXIES` 的 XFF 链路修正，属于 `mynewapi` 部署仓与应用配置，单独评估。
- **不影响**：前端代码（已确认使用相对 API baseURL 与 `window.location.origin`），HTTP 下剪贴板有 `document.execCommand` 兜底。
