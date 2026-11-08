# 迭代技术方案：windows-nginx-frontdoor（决策摘要）

迭代 `windows-nginx-frontdoor` 的技术方案总览。完整推演见落地层
`openspec/changes/windows-nginx-frontdoor/design.md`（D1–D7 + Risks / Migration Plan / Open Questions），
本文件为迭代层权威摘要；两层冲突时以迭代层为准。

## 决策摘要

| 决策 | 内容 | 关联需求 |
|------|------|---------|
| D1 七层取代四层 | 删 portproxy，宿主 nginx 监听 `0.0.0.0:80` 反代 `http://192.168.56.101:80`；否决「ingress 登记 `.31.4` 别名」「客户端 hosts 指向 `.56.101`」「ICS/NAT」 | R-1 |
| D2 `server_name _` + `map` 泛化 | 命名捕获把 `.31.4` / `.56.1` 归一化为 `.56.101`，`default $host` 原样透传；降级方案为写死单域名 | R-2 |
| D3 服务包装用 NSSM | `SERVICE_AUTO_START` + `AppExit Default Restart` + `AppThrottle 5000`；备选 WinSW（可优雅停止）留作后续 | R-3 |
| D4 日志与 pid 全部外置 | 避免程序目录 UAC / 只读场景写失败；代价是无轮转 | R-4 |
| D5 SSE 对齐后端 ingress | `proxy_buffering off` / `proxy_request_buffering off` / 3600s 超时 / `client_max_body_size 32m` / 不开 gzip / WS 升级头 | R-5 |
| D6 边缘 XFF 覆盖 | 用 `$remote_addr` **覆盖**而非追加，阻断 LAN 伪造；显式接受应用侧看到 `192.168.56.1` | R-6 |
| D7 切换顺序 | 临时端口预校验 → 删 portproxy → 真实 `nginx -t` → 启动（`nginx -t` 会实际 bind，实测认定） | R-7 |
| D8 验收与手册 | 宿主实跑验收（本机 / 第二设备 / 透传 / 未知 Host / 日志 / XFF / SSE）+ 运行手册 | R-8 |

## 背景与约束

- **产物不入库**：宿主配置与服务状态是机器事实，仓内只提交 change 产物与运行手册；重建依赖手册。
- 两条实施期修正已回写 `design.md`：① `nginx -t` 会实际 `bind()` 监听端口，portproxy 占用 `:80` 时必然失败
  （`bind() to 0.0.0.0:80 failed (10013)`），故预校验改用临时端口（`listen 8080`）副本，释放 `:80` 后再跑真实 `-t`；
  ② `nginx -s reload` 需提权（master 以 LocalSystem 运行，非提权报 `OpenEvent ... Access is denied`），
  手册改 `Restart-Service nginx`。
- NSSM 因 choco 配置了失效代理（`127.0.0.1:10809`）不可用，改为直连下载 2.24 置于
  `C:\Users\nixgn\Downloads\tools\nssm.exe`；`nssm.exe version` 无子命令会拉起 GUI，脚本内只用显式子命令调用。
- 按用户指示**不做回滚演练**；回滚命令保留在手册 §6。
- 遗留项：日志轮转策略（手册 §7）、端到端 XFF（下游 `mynewapi` change）。

## 关键取舍

- **七层取代四层**（D1）：选宿主 nginx 反代并删 portproxy；否决「ingress 登记 `.31.4` 别名」「客户端 hosts 指向 `.56.101`」「ICS/NAT」。
- **`server_name _` + `map` 泛化**（D2）：命名捕获归一化，`default $host` 原样透传；降级方案为写死单域名。
- **服务包装用 NSSM**（D3）：`SERVICE_AUTO_START` + `AppExit Default Restart` + `AppThrottle 5000`；备选 WinSW（可优雅停止）留作后续。
- **日志与 pid 全部外置**（D4）：避免程序目录 UAC / 只读场景写失败；代价是无轮转。
- **边缘 XFF 覆盖**（D6）：用 `$remote_addr` **覆盖**而非追加，阻断 LAN 伪造；显式接受应用侧看到 `192.168.56.1`。
- **切换顺序**（D7）：`nginx -t` 会实际 bind，预校验改用临时端口副本、释放 `:80` 后再跑真实 `-t`（实施期修正，实测认定）。
- **不做回滚演练**（D8，用户指示）：回滚命令保留在手册 §6，仅记录不演练。

## 验收事实摘要

实施完成后宿主侧实测：服务 `nginx` = `Running` / `Automatic`；`.31.4` 前门 `/api/status` 200；
显式 `Host: .56.101` 透传 200；未知 Host 404；无指向 `.56.x` 的 `Location`；
`access.log` 字段齐备；XFF 覆盖样本 `xff=192.168.31.4 incoming_xff=1.2.3.4`；
SSE 单请求 121.8s（3865 块、最大间隔 0.95s、收 `[DONE]`、`rt=121.745`、全域 504 计数 0）。

**最后更新**：2026-11-07
**版本**：1.0

## 下游承接项

- 端到端真实客户端 IP（ingress `use-forwarded-headers` + `compute-full-forwarded-for` + 应用 `TRUSTED_PROXIES`）归 `mynewapi` 仓自建 change，本迭代不做（明细见 requirements.md §下游承接项）。
- 其余无下游契约义务；遗留项（日志轮转策略）记运行手册待办，不属下游承接。
