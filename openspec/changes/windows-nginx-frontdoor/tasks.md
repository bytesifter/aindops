# Tasks

## 1. 准备与依赖

- [x] 1.1 就位 NSSM：choco 源因失效代理（`127.0.0.1:10809`）不可用，改为直接下载 nssm-2.24 并放置到 `C:\Users\nixgn\Downloads\tools\nssm.exe`；验证文件存在（331264 字节），并由提权脚本成功注册服务。
- [x] 1.2 备份现有 `D:\Program Files\nginx-1.28.3\conf\nginx.conf` 为 `conf\nginx.conf.bak-<YYYYMMDD>`；验证备份文件存在且长度与原文件一致。
- [x] 1.3 复核当前状态：`netsh interface portproxy show v4tov4` 仅含 `0.0.0.0:80 -> 192.168.56.101:80`，且 `Get-NetTCPConnection -LocalPort 80 -State Listen` 无其他监听者；验证输出与设计 Context 一致，若有多余规则先记录再处理。
- [x] 1.4 确认日志目录可写：在 `C:\Users\nixgn\Downloads\logs` 下创建并删除临时文件；验证以 LocalSystem 语义可写（`NT AUTHORITY\SYSTEM` 为 FullControl）。
- [x] 1.5 核查防火墙：`Get-NetFirewallProfile` 查看三个配置文件状态；若任一为启用，则为 nginx `:80` 增加入站允许规则，验证 `Get-NetFirewallRule` 可见该规则，或明确记录「全部关闭，不适用」。

## 2. 前门配置落地

- [x] 2.1 写入前门 `D:\Program Files\nginx-1.28.3\conf\nginx.conf`：`pid`/`error_log`/`access_log` 指向 `C:/Users/nixgn/Downloads/logs/`，`listen 80`，`proxy_pass http://192.168.56.101:80`，`map $host $upstream_host` 归一化 `.31.4` / `.56.1` 到 `.101`，并含 `client_max_body_size 32m`、SSE 与 XFF 相关指令；验证文件存在且 `Select-String` 能命中 `listen 80`、`proxy_pass http://192.168.56.101:80`、`proxy_buffering off`。
- [x] 2.2 配置语法校验：在 nginx 目录执行 `nginx -t`；验证输出包含 `syntax is ok` 与 `test is successful`，非零退出即修复后重试。
- [x] 2.3 校验 `map` 实际展开：执行 `nginx -T`，确认 `$upstream_host` 的 `map` 分支与命名捕获被正确生成；再用一条真实请求验证 `Host` 重写结果。若命名捕获在 Windows 版不生效，按 `design.md` D2 降级为显式 `server_name` + 写死 `Host`，并验证 `nginx -t` 仍通过。
- [x] 2.4 校验不启 gzip 且 WebSocket 头存在：`nginx -T` 中不应出现 `gzip on`，应出现 `map $http_upgrade $connection_upgrade` 与 `proxy_set_header Upgrade`；验证 `Select-String` 结果符合预期。

## 3. 服务注册

- [x] 3.1 注册服务：`nssm install nginx "D:\Program Files\nginx-1.28.3\nginx.exe"`，并设置 `AppDirectory "D:\Program Files\nginx-1.28.3"`、`Start SERVICE_AUTO_START`、`AppExit Default Restart`、`AppThrottle 5000`；验证 `nssm get nginx Application` / `AppDirectory` / `Start` / `AppExit Default` 分别返回预期值。
- [x] 3.2 设置服务日志：`nssm set nginx AppStdout "C:\Users\nixgn\Downloads\logs\service-stdout.log"` 与 `AppStderr "C:\Users\nixgn\Downloads\logs\service-stderr.log"`；验证 `nssm get` 返回正确路径，且目录存在。
- [x] 3.3 确认注册后尚未启动：`Get-Service nginx` 显示 `Status=Stopped`、`StartType=Automatic`；验证服务名与启动类型符合设计。

## 4. 切换与启动

- [x] 4.1 删除 portproxy：`netsh interface portproxy delete v4tov4 listenaddress=0.0.0.0 listenport=80`；验证 `netsh interface portproxy show v4tov4` 不再列出该规则。
- [x] 4.2 启动服务：`nssm start nginx`；验证 `Get-Service nginx` 为 `Running`，且 `Get-NetTCPConnection -LocalPort 80 -State Listen` 的 `OwningProcess` 属于 nginx 进程。
- [x] 4.3 验证开机自启与重启语义：`Restart-Service nginx` 后服务仍 `Running`；验证 `StartType=Automatic`，并记录 `AppExit Default` 为 `Restart`。
- [x] 4.4 验证服务日志落地：确认 `C:\Users\nixgn\Downloads\logs\service-stdout.log` / `service-stderr.log` 已生成，且 `nginx.pid`、`access.log`、`error.log` 均在日志目录下。

## 5. 端到端验证

- [x] 5.1 本机验证：`curl -sS -D - http://mynewapi-master.192.168.31.4.nip.io/api/status`；验证 HTTP 200 且返回 JSON 中的服务信息正常。
- [x] 5.2 第二台 WLAN 设备验证：在同一 WLAN 的另一台设备/手机打开同一 URL；验证页面可加载、API 请求成功（非 404/超时）。（用户于 2026-11-07 在同 WLAN 另一台设备实测确认通过）
- [x] 5.3 透传能力验证：`curl -sS -o /dev/null -w "%{http_code}" -H "Host: mynewapi-master.192.168.56.101.nip.io" http://192.168.31.4/`；验证返回 200，证明 nginx 覆盖了 portproxy 原有用途。
- [x] 5.4 未知 Host 验证：对同一入口发送未登记 Host（如 `foo.invalid`）；验证返回 ingress 的 404，而非连接失败或 502。
- [x] 5.5 SSE 验证：发起 `stream:true` 的 API 请求并用 `curl -N` 观察；验证分块持续到达且保持超过 60 秒不被截断、无 504。（实测 `max_tokens=8192` 流式请求：首块 0.95s、共 3865 块、总时长 121.8s、最大块间隔 0.95s、收 `[DONE]`；前门 `access.log` 记录 `rt=121.745`、状态 200，全量日志 504 计数为 0；客户端用 `HttpWebRequest` 流式读取，原因见任务备注）
- [x] 5.6 日志字段验证：查看 `access.log`；验证每行含 `host=`、`upstream=`、`rt=`、`urt=`、`xff=`，且 `xff` 为客户端地址而非伪造值。
- [x] 5.7 `Location` 头验证：检查响应头是否出现指向 `.192.168.56.101.nip.io` 或 `.56.x` 的绝对 `Location`；若出现，增加 `proxy_redirect` 并验证跳转目标回到前门域名。
- [x] 5.8 应用侧来源 IP 一致性验证：从应用日志/接口确认客户端 IP；在未做端到端 XFF 链路的前提下，验证其为 `192.168.56.1` 或 `192.168.56.101`，与 `design.md` D6 的已知后果一致并记录。

## 6. 运维文档与回滚演练

- [x] 6.1 编写运行手册 `docs/user-guide/windows-nginx-frontdoor.md`：记录配置位置、`nginx -t` / `nginx -s reload`、服务启停、日志位置、`XFF` 语义与 portproxy 回滚命令；验证手册中每条命令可原样执行。
- [x] 6.3 记录日志轮转待办：在运行手册中列出「nginx 日志不自动轮转」及候选方案（计划任务 + `nginx -s reopen`、或 NSSM `AppRotateFiles`）；验证手册包含该项。

## Workflow follow-up

- 按项目评审要求完成审阅后归档本变更。
- 归档前确认 `openspec validate windows-nginx-frontdoor` 通过。
