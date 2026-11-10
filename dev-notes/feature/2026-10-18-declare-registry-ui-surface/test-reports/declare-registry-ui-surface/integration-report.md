# 系统内测试报告 declare-registry-ui-surface

- 时间：2026-10-17
- 应用：andops
- 分支：feature/declare-registry-ui-surface
- 档位（profile）：delivery
- 标准版本：1.5

## 摘要

- 用例数：6
- 通过：6
- 失败：0
- 覆盖率：未测量
- 结论：pass

## 对象与方法

对目标机 `101`（`192.168.56.101`，Ubuntu 26.04）执行**只读**核对，验证「镜像可复现」与「同源构造」在真实机器上成立（不经浏览器）。

| 核对项 | 命令 / 视点 | 结果 |
|--------|-------------|------|
| UI 镜像已本地化到本地 registry | `curl 127.0.0.1:5000/v2/joxit/docker-registry-ui/tags/list` | `{"tags":["2.6.0"]}` —— **仅 pin 版本**，无 `latest` |
| 容器取本地 registry 的镜像 | `nerdctl ps` | `192.168.56.101:5000/joxit/docker-registry-ui:2.6.0`（非 docker.io 直取） |
| 同源代理构造（env） | `nerdctl exec registry-ui env` | `NGINX_PROXY_PASS_URL=http://192.168.56.101:5000`；`SINGLE_REGISTRY=true`；**无 `REGISTRY_URL`**（直连模式已消除） |
| nginx 实际代理 `/v2/` | `nerdctl exec registry-ui nginx -T` | `location /v2 { ... proxy_pass http://192.168.56.101:5000; }` |
| 回环取目录（判定视点） | `curl 127.0.0.1:5001/v2/_catalog` | `200`，body 为仓库列表（含 `joxit/docker-registry-ui` 等） |
| UI 首页可达 | `curl 127.0.0.1:5001/` | `200` |

## 结论与意义

- 同源构造在真实机器上成立：**浏览器视点与回环视点在该面等价**，故 `check` 的回环功能性判定即为有效判定（不是「容器 Up」的活性假绿）。
- 镜像来源可复现：运行期零公网拉取，UI 镜像由 `prepare-runtime` 本地化并 pin 到 `2.6.0`。

## 关键风险

- 「对端可达性」类（客户端防火墙 / 绑定面）不在本层覆盖内——属本 change 非目标（见 proposal 非目标段），本次只根除**正确性类**（跨源契约）。
