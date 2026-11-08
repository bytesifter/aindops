# Design

## Context

见 `proposal.md`「Why」。以下是塑造本设计的当前状态与已核实约束（均来自本次只读探测）：

```text
+-------------------+        +--------------------------+        +---------------------+
|  WLAN 客户端      |        |  Windows 宿主 192.168.31.4|        |  VM 192.168.56.101  |
|  192.168.31.x     |        |                          |        |                     |
|                   |        |  :80 <-- 当前 iphlpsvc    |        |  ingress-nginx      |
|  GET /            |  HTTP  |       portproxy 纯四层    |  TCP   |  hostNetwork        |
|  Host: .31.4      |------->|       转发，不改 Host     |------->|  :80                |
|                   |        |                          |        |  Host 只认 .101     |
+-------------------+        +--------------------------+        +---------------------+
                                                                          |
                                                                          v
                                                                    new-api Pod
                                                                    (192.168.57.x)
```

- 现状入口是 `netsh interface portproxy` 规则 `0.0.0.0:80 -> 192.168.56.101:80`，由 `iphlpsvc`（`svchost`）实现、注册表持久化、开机自启。它不改 `Host`，所以 `.31.4` 请求到 ingress 后 404。
- Windows 宿主有两个相关地址：`192.168.56.1`（host-only，静态，到 VM 的腿）与 `192.168.31.4`（WLAN，用户声明已在网络层固定，不考虑 DHCP）。
- WLAN 客户端无法路由到 `192.168.56.x`；`SharedAccess`/ICS 已停止，宿主不做 NAT。因此入口必须是 Windows 宿主上的七层代理，不能靠客户端直连 `.101`。
- `192.168.56.4` 已不可达，唯一存活后端是 `192.168.56.101`；ingress 仅登记 host `mynewapi-master.192.168.56.101.nip.io`，裸 IP 与其他 Host 均 404。
- nginx 为 `D:\Program Files\nginx-1.28.3\nginx.exe`，**无原生 Windows service 模式**（`nginx -h` 只有 `-s stop/quit/reopen/reload`）。机器上无 NSSM / WinSW，`choco` 与 `winget` 可用。
- 日志目录 `C:\Users\nixgn\Downloads\logs` 已存在；ACL 中 `NT AUTHORITY\SYSTEM` 为 FullControl，服务以 LocalSystem 运行可直接写入。
- 后端 SSE 参数在 `deploy/helm/mynewapi/values.yaml` 的 ingress 注解中为 `proxy-read-timeout=3600`、`proxy-send-timeout=3600`、`proxy-buffering=off`、`proxy-body-size=32m`。
- `new-api` 前端使用相对 API `baseURL: ''` 与 `window.location.origin`，因此前门换域名无需改前端；HTTP 下 `navigator.clipboard` 不可用，但 `copy-to-clipboard.ts` 有 `document.execCommand` 兜底。
- 集群侧现状（**本变更不修改**）：ingress-nginx ConfigMap `ingress-nginx-controller` 的 `data` 为空；`new-api` Deployment 未设 `TRUSTED_PROXIES`；应用默认信任 `127/8`、`::1`、`10/8`、`172.16/12`、`192.168/16`、`fc00::/7`。

## Goals / Non-Goals

**Goals:**

- WLAN 客户端用 `http://mynewapi-master.192.168.31.4.nip.io` 透明访问后端，浏览器地址栏不跳转。
- 七层转发时把 `Host` 归一化为后端登记的 `.192.168.56.101.nip.io`，并保留对 `.56.1` / `.101` 等 Host 的透传能力。
- nginx 以真正的 Windows 系统服务形态运行、开机自启、异常自动重启。
- 访问 / 错误 / 服务 / pid 全部落在 `C:\Users\nixgn\Downloads\logs`。
- SSE（流式响应）不被缓冲、不被超时切断。
- 边缘层不允许 LAN 客户端通过伪造 `X-Forwarded-For` 冒充来源 IP。

**Non-Goals:**

- 不启用 HTTPS / TLS（内网，用户明确排除）。
- 不做端到端真实客户端 IP 的集群 / 应用侧改造（见「Decisions」D6；若要做，另开 `mynewapi` 部署仓的变更）。
- 不做多后端负载均衡 / 健康检查 / 高可用。当前只有一个存活后端 `.101`。
- 不改 `mynewapi` / `new-api` 的代码与 Helm values。
- 不引入 nginx 日志轮转自动化（本变更只落文件；轮转见「Open Questions」）。

## Decisions

### D1 用七层 nginx 前门取代 portproxy

**选定**：删除 portproxy，Windows 宿主 nginx 监听 `0.0.0.0:80`，七层反代到 `http://192.168.56.101:80`。

**理由**：只有七层才能重写 `Host`；同时获得访问日志、SSE 缓冲控制、`XFF` 覆盖与超时调优，这些是四层 portproxy 全部没有的。

**备选与否决**：

- *保留 portproxy + 在 ingress 侧登记 `.31.4` 别名 Host*：HTTP 上可行，但仍无日志 / 无 SSE 调优 / 无 XFF 控制，且要改远端集群配置；入口语义分散在两处，否决。
- *客户端 hosts 指向 `.56.101`*：WLAN 客户端到 `192.168.56.x` 无路由，物理不可行，否决。
- *Windows 开 ICS / 加 NAT 让 WLAN 直达 `.56.101`*：改动网络层、引入 NAT 丢源 IP 与额外故障面，且用户已声明网络层固定，否决。

### D2 `Host` 归一化用 `server_name _` + `map` 泛化

**选定**：`server_name _` 接收所有 Host；`map $host $upstream_host` 把 `~^(?<ns>[a-z0-9-]+)\.192\.168\.31\.4\.nip\.io$` 与 `~^(?<ns>[a-z0-9-]+)\.192\.168\.56\.1\.nip\.io$` 分别改写成 `${ns}.192.168.56.101.nip.io`，`default $host` 原样透传。

**理由**：默认作用域是 `mynewapi-master`，但同一台机器上其它分支（`<ns>.192.168.56.101.nip.io`）往往也需要从 WLAN 访问；泛化 map 让新增命名空间无需改 nginx 配置。`default $host` 保留 portproxy 原本的 `.101` 透传用途，使 nginx 成为 superset。

**风险控制**：`map` 的命名捕获拼接在 Windows nginx 上必须以 `nginx -T` 与一条真实请求实测确认；若捕获行为不符预期，降级为显式 `server_name mynewapi-master.192.168.31.4.nip.io` + 写死 `proxy_set_header Host mynewapi-master.192.168.56.101.nip.io`。

### D3 服务包装用 NSSM

**选定**：NSSM 安装为 `nginx` 服务，`AppDirectory` 指向 nginx 目录，`Start=SERVICE_AUTO_START`，`AppExit Default Restart`，`AppThrottle 5000`，stdout/stderr 落日志目录。

**理由**：单 exe、无需 XML、社区成熟；nginx for Windows 无 SCM 握手能力，裸 `sc.exe` 直接跑 `nginx.exe` 不是合法服务。

**备选**：WinSW（XML 声明、可配 `stopexec` 调 `nginx -s quit` 做优雅停止）。若后续要求 SSE 连接在服务停止时优雅收尾，再切 WinSW；本变更先用 NSSM。

**实施说明**：机器上的 choco 配置了失效代理 `127.0.0.1:10809`，包源不可达；NSSM 2.24 改为直接下载并放在 `C:\Users\nixgn\Downloads\tools\nssm.exe`。`nssm.exe version` 在无参数上下文会拉起 GUI，脚本中只使用带明确子命令的调用。另外，`nginx -s reload` 需要提权（master 以 LocalSystem 运行，非提权执行报 `OpenEvent ... Access is denied`），日常配置重载改用 `Restart-Service nginx`。

### D4 日志与 pid 全部外置到 Downloads 目录

**选定**：`pid`、`error_log`、`access_log`、NSSM 的 stdout/stderr 均写 `C:/Users/nixgn/Downloads/logs/`（nginx 配置里用正斜杠）。

**理由**：目录已存在且 SYSTEM 有 FullControl；避免程序目录（`D:\Program Files\...`）在 UAC/只读场景下写失败。

**代价**：nginx 自身不轮转，长期运行会持续增长；本变更只保证落盘与字段可读，轮转另行处理。

### D5 SSE 对齐后端 ingress 参数

**选定**：`proxy_buffering off`、`proxy_request_buffering off`、`proxy_read_timeout 3600s`、`proxy_send_timeout 3600s`、`send_timeout 3600s`、`client_max_body_size 32m`；**不启用 gzip**。

**理由**：与 `deploy/helm/mynewapi/values.yaml` 的 ingress 注解同值，避免前门成为更短的超时瓶颈；`new-api` 源码明确 gzip 会破坏 SSE，故 `http` 块不开 `gzip on`。

**附带**：`map $http_upgrade $connection_upgrade` 支持 WebSocket（`new-api` 有 `responses_websocket.go`）。代价是 upstream 连接不复用；若确认不用 WS，可改为 `Connection ""` 并开 upstream keepalive。

### D6 XFF：边缘覆盖，端到端链路不在本变更

**选定**：边缘 `proxy_set_header X-Forwarded-For $remote_addr;`（**覆盖**，不追加），并设置 `X-Real-IP`、`X-Forwarded-Proto`、`X-Forwarded-Host`。

**理由**：覆盖可从入口阻断 LAN 客户端伪造来源 IP；追加式 `$proxy_add_x_forwarded_for` 会把攻击者提供的值带进内网。

**已知后果（显式接受）**：ingress-nginx 当前 `use-forwarded-headers=false`，其模板在未开启时会用 `$remote_addr`（即 `192.168.56.1`）覆盖 `X-Forwarded-For`。因此应用侧 `ClientIP()` 看到的不是 `192.168.31.x`，而是 `192.168.56.1` / `192.168.56.101`；按 IP 限流会把所有 WLAN 用户当成一个桶。

**端到端真实 IP 的完整链路（不在本变更）**：

1. 边缘覆盖 XFF（本变更已做）。
2. ingress ConfigMap：`use-forwarded-headers: "true"` + `compute-full-forwarded-for: "true"`。
3. 应用 env：`TRUSTED_PROXIES=192.168.56.101,192.168.56.1`（只信任 ingress 与 Windows 前门，**不信任** 客户端所在网段）。

第 2、3 步属于 `mynewapi` 部署仓与应用配置，另开变更。

### D7 删除 portproxy 先于启动服务

**选定**：实施顺序为「先写好配置并做临时端口预校验 → 删除 portproxy → 执行真实 `nginx -t` → 注册并启动 nginx 服务」。

**理由**：`nginx -t` 会实际 `bind()` 监听端口；portproxy 由 `iphlpsvc` 持有 `:80` 时，真实 `-t` 必然失败（实测 `bind() to 0.0.0.0:80 failed (10013)`）。因此预校验用临时端口副本（`listen 80` 改为 `listen 8080`）验证语法与指令展开；释放 `:80` 后再跑真实 `-t`，通过才启动服务，避免「端口已释放但新入口起不来」的空窗被拉长。

**回滚**：停服务 → `netsh interface portproxy add v4tov4 listenaddress=0.0.0.0 listenport=80 connectaddress=192.168.56.101 connectport=80`，恢复原状。

## Risks / Trade-offs

- **`map` 命名捕获在 Windows nginx 上可能不生效** → 实施时用 `nginx -T` 确认展开结果，并用真实请求验证 `Host`；不符则按 D2 的降级方案写死单域名。
- **删除 portproxy 后 nginx 起不来，导致整站不可用** → 先 `nginx -t` 再删；回滚命令已固化在迁移步骤；新服务首次启动后立刻做本机 + 第二台设备验证。
- **单点故障**：Windows 宿主是全部 WLAN 访问的唯一入口，宿主关机/休眠即全站不可达 → 接受（内网单入口）；文档中标注，不做本变更内的高可用。
- **端口 80 的防火墙**：当前所有配置文件均关闭，暂不阻塞；若日后启用防火墙，需为 nginx `:80` 加入站规则 → 在任务清单中记一条核查项。
- **日志无轮转、持续增长** → 本变更只落文件；在「Open Questions」记录轮转策略，后续用计划任务 + `nginx -s reopen` 或 NSSM `AppRotateFiles`。
- **NSSM 以 LocalSystem 运行 nginx** → 权限足够写日志与绑低端口；但需保证 `AppDirectory` 正确，否则相对路径（`conf/`、`mime.types`）解析失败。
- **HTTP 下剪贴板 API 不可用** → 前端有 `document.execCommand` 兜底（已核实），功能可接受；若个别浏览器彻底禁用，复制按钮降级，属于已接受的非目标。
- **`proxy_set_header Connection $connection_upgrade` 关闭了 upstream keepalive** → 每次请求新建后端连接；内网单后端场景可接受，若压测发现开销明显再调整。
- **后端返回绝对 `Location` 指向 `.101`** → 客户端可能被跳到不可达的 `.56.x` 域名；实施验证时检查 `Location` 头，必要时加 `proxy_redirect`（只改 Location，不改 HTML/JSON）。

## Migration Plan

1. **准备**：安装 NSSM；写入前门 `nginx.conf`；`nginx -t` 通过；确认日志目录可写。
2. **核对占用**：`netsh interface portproxy show v4tov4` 确认只有目标规则；确认无其他进程占 `:80`。
3. **切换**：`netsh interface portproxy delete v4tov4 listenaddress=0.0.0.0 listenport=80` → 安装并 `nssm start nginx`。
4. **验证**：本机 `curl` 前门域名 `/api/status`=200；第二台 WLAN 设备同 URL=200；显式 `.101` Host 透传=200；未知 Host=404；`curl -N` 验证 SSE 持续分块。
5. **回滚**：`nssm stop nginx` → 重新 `portproxy add` 上述规则（或恢复原 `nginx.conf` 并 `nginx -s reload`）。

## Open Questions

- nginx 日志轮转策略（按天 / 按大小、保留多少天）尚未定；不影响本变更的配置形状与任务分解，可在实施后按运维习惯补。
- 是否另开 `mynewapi` 仓变更做 D6 的端到端 XFF 链路；属于外部仓库范围，先按「不做」推进。
