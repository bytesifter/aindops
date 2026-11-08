# 系统内测试报告 switch-base-domain-to-host-ip-nip-io

- 时间：2026-10-18
- 应用：andops
- 分支：`feature/switch-base-domain-to-host-ip-nip-io`
- 档位（profile）：delivery
- 标准版本：1.2

## 摘要

- 用例数：0（环境层无对象）
- 通过：0
- 失败：0
- 覆盖率：未测量
- 结论：不适用（已声明 `env: "skip"`）

## 说明

- **环境层适用性**：`.opencode/andops.yaml` 声明 `env: "skip"` 且本仓无 `deploy/deploy.sh` 标准入口、无运行时产物 → 按 `references/verify-standards.md` §五 记「**不适用（已声明 skip）**」：不部署、不跑环境层测试（单元层见 `unit-report.md`）。
- 本仓为规范 / skill / 机器域仓，本 change 的环境层测试对象不存在；故本层不产出系统内用例。

## 非环境层：机器侧真机核对（代做核对，不计入本层用例）

本 change 唯一有真机动作的部分是 101 的泛解析供给，需真机证据，故在此记录（它是机器域动作，不是环境层测试）。

| 任务 | 用例 | 方法 | 结果 |
|------|------|------|------|
| 3.1 供给 | `configure-addressing` 真机执行 | 按 `am_pipe_payload` 同一拼装（`baseline.env` + 四个 lib + `configure-addressing.sh` + 机器域 env 前缀）送目标机执行（编排机无 POSIX shell，故目标机本机执行） | pass |
| 3.2 读面 | `check` 的「外部入口泛解析」/`:advisory` | 目标机本机跑 `checks/check.sh --machine 101` | pass |
| 3.3 编排机可达性 | `Resolve-DnsName andops-probe.192.168.56.101.nip.io` | Windows 编排机 | pass |
| 3.4 守卫反向核对 | `HOST` 临时改 `192.168.56.102` 后跑 `check`，再复原 | 同上（临时 dummy 网卡承载 `.102` 以便 ssh 可达） | pass |

### 3.1 供给输出

```
[and-machine-manage] 供给外部入口泛解析：*.192.168.56.101.nip.io -> 192.168.56.101
[and-machine-manage] 安装 dnsmasq（泛解析供给依赖）
[and-machine-manage] 已在 /etc/dnsmasq.conf 追加 conf-dir 含行
[and-machine-manage] 已写入 /etc/dnsmasq.d/99-andops-addressing.conf
[and-machine-manage] 已写入 /etc/systemd/resolved.conf.d/99-andops-addressing.conf
[and-machine-manage] 外部入口泛解析就绪：*.192.168.56.101.nip.io -> 192.168.56.101
```

核对：`systemctl is-active dnsmasq` → `active`；配置含 `address=/192.168.56.101.nip.io/192.168.56.101`；`dig +short @127.0.0.1 probe.192.168.56.101.nip.io` → `192.168.56.101`；`systemd-resolved` 本域路由为 `Domains=~192.168.56.101.nip.io`。换值前该机 `dnsmasq` 为 inactive、`/etc/dnsmasq.d` 不存在（供给从未执行）。

### 3.2 读面（换值后）

```
PASS 外部入口泛解析（配置就位：*.192.168.56.101.nip.io -> 192.168.56.101）
PASS 外部入口泛解析:advisory（解析探测命中 192.168.56.101（advisory，不参与就绪））
```

`check` 全量 26 项全 PASS，exit 0。

### 3.3 编排机侧

```
Name                               Type IPAddress
andops-probe.192.168.56.101.nip.io    A 192.168.56.101
```

### 3.4 守卫反向核对

`HOST=192.168.56.102`（`BASE_DOMAIN` 仍为 `192.168.56.101.nip.io`）：

```
FAIL 外部入口泛解析（[addressing] 基域名自指不一致：BASE_DOMAIN=192.168.56.101.nip.io 编码地址 192.168.56.101，HOST=192.168.56.102；属声明失配，按不就绪处理）
SKIP 外部入口泛解析:advisory（解析未命中（DNS / 网络属基础设施结果，不影响就绪））
```

原因同时含两个值，且未降级为 advisory。复原 `HOST` 后重跑：

```
PASS 外部入口泛解析（配置就位：*.192.168.56.101.nip.io -> 192.168.56.101）
PASS 外部入口泛解析:advisory（解析探测命中 192.168.56.101（advisory，不参与就绪））
```

临时网络改动（`.102` 承载网卡、`known_hosts` 条目、临时树的 `HOST`）均已复原，`ip -o addr show | grep 192.168.56.102` 计数为 0；临时目录已清理。

## 关键风险

- **编排机无 POSIX shell**：本机未装 Git bash，WSL 无发行版 → 机器域脚本无法在编排机直接跑；本轮以「目标机本机执行同一 payload / 同一 check」替代。后续建议补装 Git bash 或 WSL 发行版，使 `machine.sh` 能按原设计从编排机驱动。
- **`check` 的运行前提**：`check.sh` 依赖调用方注入机器域 env（AI 读 `norms/agents-defaults.yaml` 的 `machine:` 段）；本轮按 `am_machine_env_prefix` 的键集复刻注入，未改脚本。
- **dnsmasq 的定位**：该机有公网 DNS，`nip.io` 由公共通配服务解析；dnsmasq 现为**离线镜像**（无公网 DNS 时兜底），解析结果仍只作 advisory，不参与就绪。
