# Windows 前门 nginx 运行手册

> 主机运行证据，非产品文档；host 标签 `windows-frontdoor` 待定（收敛为实际 `<hostname>` 时再迁）。

本手册对应变更 `openspec/changes/windows-nginx-frontdoor`。前门的作用是让 WLAN 客户端用
`http://mynewapi-master.192.168.31.4.nip.io` 访问后端，同时把 `Host` 归一化为
`mynewapi-master.192.168.56.101.nip.io`。

## 1. 组成与位置

| 项目 | 值 |
|---|---|
| 监听 | `0.0.0.0:80`（Windows 宿主 WLAN 地址 `192.168.31.4`） |
| 后端 | `http://192.168.56.101:80`（ingress-nginx，hostNetwork） |
| 配置文件 | `D:\Program Files\nginx-1.28.3\conf\nginx.conf` |
| 配置备份 | `D:\Program Files\nginx-1.28.3\conf\nginx.conf.bak-20261107` |
| nginx 程序 | `D:\Program Files\nginx-1.28.3\nginx.exe` |
| 服务名 | `nginx`（NSSM 包装，`SERVICE_AUTO_START`） |
| NSSM | `C:\Users\nixgn\Downloads\tools\nssm.exe` |
| 日志目录 | `C:\Users\nixgn\Downloads\logs` |

日志目录内容：

- `access.log`：访问日志（含 `host=`、`upstream=`、`rt=`、`urt=`、`xff=`、`incoming_xff=`）。
- `error.log`：nginx 错误日志（`warn` 级别）。
- `nginx.pid`：nginx master 的 pid 文件。
- `service-stdout.log` / `service-stderr.log`：NSSM 捕获的服务进程 stdout/stderr。
- `apply-frontdoor-result.log`：本次变更的提权执行记录。

## 2. 请求路径

```text
WLAN 客户端 192.168.31.x
  | Host: mynewapi-master.192.168.31.4.nip.io
  | X-Forwarded-For: (被边缘覆盖为客户端地址)
  v
Windows nginx :80  (Host -> mynewapi-master.192.168.56.101.nip.io)
  v
192.168.56.101:80  ingress-nginx
  v
new-api Pod (192.168.57.x)
```

## 3. 常用操作

以下涉及服务或 nginx 进程命令的操作都需要**管理员 PowerShell**。

查看服务状态：

```powershell
Get-Service nginx
```

校验配置语法（服务运行中也可以执行）：

```powershell
& 'D:\Program Files\nginx-1.28.3\nginx.exe' -t -p 'D:\Program Files\nginx-1.28.3'
```

应用配置变更（推荐，整进程重启）：

```powershell
Restart-Service nginx
```

> `& 'D:\Program Files\nginx-1.28.3\nginx.exe' -s reload -p 'D:\Program Files\nginx-1.28.3'`
> 也可重载配置，但非提权 shell 会报 `OpenEvent(...) failed (5: Access is denied)`，
> 因为 master 以 LocalSystem 运行。日常请用 `Restart-Service nginx`。

启停服务：

```powershell
Stop-Service nginx
Start-Service nginx
```

查看 NSSM 注册参数（注意 NSSM 输出为 UTF-16，终端中字符会带空格）：

```powershell
& 'C:\Users\nixgn\Downloads\tools\nssm.exe' get nginx AppDirectory
& 'C:\Users\nixgn\Downloads\tools\nssm.exe' get nginx AppExit Default
```

用注册表核对更稳定：

```powershell
Get-ItemProperty 'HKLM:\SYSTEM\CurrentControlSet\Services\nginx\Parameters' |
  Select-Object Application, AppDirectory, AppStdout, AppStderr
(Get-ItemProperty 'HKLM:\SYSTEM\CurrentControlSet\Services\nginx\Parameters\AppExit').'(default)'
```

## 4. 日志字段

`access.log` 每行示例：

```text
192.168.31.4 - - [07/Nov/2026:19:03:30 +0800] "GET /api/status HTTP/1.1" 200 2640 "-" "curl/8.22.0" host=mynewapi-master.192.168.31.4.nip.io upstream=192.168.56.101:80 rt=0.011 urt=0.011 xff=192.168.31.4 incoming_xff=-
```

- `xff=`：本前门实际转发给上游的客户端地址（即 `$remote_addr`）。
- `incoming_xff=`：客户端原本携带的 `X-Forwarded-For`，仅用于排查伪造；不要把它当可信来源。

## 5. X-Forwarded-For 语义

- 前门用 `$remote_addr` **覆盖** `X-Forwarded-For`，不是追加，避免 LAN 客户端伪造来源 IP。
- 已知后果：ingress-nginx 的 ConfigMap 未开启 `use-forwarded-headers`，会用 `$remote_addr`
  （`192.168.56.1`）覆盖 `X-Forwarded-For`。因此应用侧 `ClientIP()` 看到的是
  `192.168.56.1` / `192.168.56.101`，不是 `192.168.31.x`；按 IP 限流会把所有 WLAN 用户当成一个桶。
- 端到端真实 IP 需要另行变更：ingress ConfigMap 开 `use-forwarded-headers=true` +
  `compute-full-forwarded-for=true`，应用设 `TRUSTED_PROXIES=192.168.56.101,192.168.56.1`。
  本变更不做。

## 6. 端口与回滚

确认 portproxy 已清空：

```powershell
netsh interface portproxy show v4tov4
```

回退到旧的四层转发（管理员）：

```powershell
Stop-Service nginx
netsh interface portproxy add v4tov4 listenaddress=0.0.0.0 listenport=80 connectaddress=192.168.56.101 connectport=80
```

再次切回 nginx（管理员）：

```powershell
netsh interface portproxy delete v4tov4 listenaddress=0.0.0.0 listenport=80
Start-Service nginx
```

## 7. 日志轮转（待办）

nginx for Windows 不会自动轮转日志，`access.log` / `error.log` 会持续增长。本变更未启用轮转，
候选方案：

- 计划任务按天/按大小改名，然后 `Restart-Service nginx`（或提权执行 `nginx -s reopen`）。
- NSSM 内置轮转：`nssm set nginx AppRotateFiles 1`、`AppRotateOnline 1`、`AppRotateBytes <字节>`；
  只覆盖 NSSM 捕获的 stdout/stderr，不覆盖 nginx 自己写的 `access.log` / `error.log`。

## 8. 日常检查

```powershell
Get-Service nginx
Get-NetTCPConnection -LocalPort 80 -State Listen
curl.exe -sS -o NUL -w "code=%{http_code}`n" http://mynewapi-master.192.168.31.4.nip.io/api/status
```

预期：服务 `Running` / `StartType=Automatic`；`:80` 的 `OwningProcess` 属于 nginx；
`/api/status` 返回 200；`access.log` 出现 `host=` 与 `upstream=192.168.56.101:80`。

**最后更新**：2026-11-20
**版本**：1.2.0
