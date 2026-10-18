# Design

## Context

动机见 `proposal.md` - Why。本设计受以下既有约束：

- **形状已冻结**：`host = <ns>.<基域名>`、单段通配、`<ns>` 在基域名之前恰好一段（`norms/AGENTS-deploy.md` §4.1）。本 change 只动取值与该取值的自洽性，不动形状。
- **基域名是机器面键**：只在 `.opencode/machines/<机器>.env` 声明，消费方读取后经入口运行时参数传入；[禁止] 写项目声明面。
- **声明守卫已存在**：`addressing.lib.sh` 的 `addressing_require_base_domain` 已承担"缺声明 / 非法字符 → 非零并给原因"；`addressing_ready` 与 `configure-addressing.sh` 都先经过它。
- **供给已幂等**：`addressing_in_sync` 按**内容比对**决定写与不写 → 取值一变，配置自动重写并重启，无需迁移脚本。
- **目标机网络事实**：101 的 `enp0s8 = 192.168.56.101`（静态，即 `HOST`）；`enp0s3 = 10.255.0.5`（DHCP，仅出网与 DNS）。解析器为 `223.5.5.5 / 114.114.114.114`。
- **消费者**：开发 / 测试环境，人以浏览器访问为主；编排机是 Windows（不共享目标机的 DNS 配置）。

## Goals / Non-Goals

**Goals:**

- 该机全部环境名对"任意能查公网 DNS 的客户端"可解析，且**不改客户端 DNS、不逐条 hosts**。
- 两份声明（`BASE_DOMAIN` / `HOST`）失配时**不可能静默产出**"本机解析到新机、外部解析到旧机"。
- 取值切换不牵动 host 形状、就绪三态、消费侧取值口径。

**Non-Goals:**

- 不撤 dnsmasq 供给；不改 spec 关于"解析结果只作 advisory"的保障边界。
- 不引入第二基域名键（如 `PUBLIC_BASE_DOMAIN` 别名）或双供应商并行。
- 不做 TLS / 证书；不为外仓项目的 ingress 重部署负责。

## Decisions

### D1 取 `<HOST>.nip.io`，不取自有域名、不取本地域名

```text
                谁能解析？                          额外供给        客户端配置
nip.io 形态    任何能查公网 DNS 的客户端              无              无
自有域名       需公网 DNS 托管 + 备案/解析维护        有              无
本地域名       只有"把该机当 DNS 用"的客户端          有（dnsmasq）   必须改（每个客户端）
```

在"笔记本 + host-only VM"拓扑里，本地域名意味着把笔记本的 DNS 指向 VM：那是**全局改动**，且 101 一停笔记本整体断 DNS；`[禁止] 逐条 hosts` 又排除了单点补记录。所以只有 nip.io 形态能同时满足"零供给 + 零客户端配置"。

**代价照记**：IP 进名字、私网地址进公网 DNS 查询名、第三方无 SLA。换供应商（`sslip.io` 同形）是机器面一行数据。

### D2 保留 dnsmasq，但它从"唯一供给方"降级为"离线镜像"

```text
  人（Windows / 手机）  --公网 DNS-->  nip.io 权威  --> HOST        主路
  目标机自己            --本域路由-->  101: dnsmasq  --> HOST        备路（离线）
```

保留的理由不是"还能解析"，而是三条：

1. **不是第二份真相**：镜像内容无自由变量，是 `(BASE_DOMAIN, HOST, DNS_SERVERS)` 的纯函数（`address=/<base>/<HOST>`），不可能独立漂移。
2. **故障半径收缩**：改值前 dnsmasq 是单点（坏了全灭），改值后它坏了只影响离线自解析。
3. **零规范代价**：spec 的就绪判据仍是"配置就位"，不需要改刚归档的 requirement。

**备选（撤掉供给）**：就绪判据必须换成解析探测，直接改动"配置在界内、解析结果在界外"这条刚确立的边界——收益（少一个 apt 依赖）不抵成本。

### D3 守卫放在声明守卫层，且硬失败

- **位置**：`addressing_require_base_domain`（`addressing_ready` 与 `configure-addressing.sh` 的公共前置），一处生效，供给与读面同时变红。
- **判定**：基域名若以点分 IPv4 打头（`^([0-9]{1,3}\.){3}[0-9]{1,3}\.`），则该地址 [必须] 等于 `HOST`。用"打头"而非枚举 `.nip.io` / `.sslip.io` 后缀——避免把第三方名单写进代码，也自动覆盖将来同类服务。
- **硬失败而非 advisory**：这是**声明自相矛盾**，与既有"缺声明 / 非法字符即不就绪"同档；而它的错法是"静默指向旧机器"，恰好会被 advisory 的 SKIP 掩盖。

**备选**：advisory 警告（否决，看不见）；在入口侧校验（否决，入口不掌握机器面语义，且属跨面读取）。

### D4 比对对象是 `HOST`，不是"本机任一地址"

`HOST` 是入口声明并监听的那个地址（`enp0s8`，静态）。用 `ip addr` 全集会把 DHCP 的 `enp0s3` 也算进来，语义模糊且不稳定。

### D5 迁移靠既有幂等，不写迁移脚本

取值一变，`addressing_in_sync` 比对不等 → 重写 `99-andops-addressing.conf` 与 `resolved.conf.d` → 重启。旧 `address=/m101.lo/...` 与旧 `Domains=~m101.lo` 自然消失，不留残行。

## Risks / Trade-offs

- [机器 IP 变更 → 该机全部环境名作废，旧链接失效] → 守卫保证 `BASE_DOMAIN` 与 `HOST` 不背离（不会静默指向旧机）；改名是显式动作。
- [客户端 resolver 的 rebind 防护丢弃私网应答，或企业 DNS 拦截] → 实测本网络放行；被拦时可用镜像路径（把该机当 DNS）或换 `sslip.io`；解析结果本就只作 advisory。
- [第三方无 SLA（nip.io 抖动 / 下线）] → 换供应商是一行数据、零代码；本机镜像保证目标机侧不受影响。
- [`nip.io` 不在公共后缀列表 → registrable domain 为 `nip.io`] → 同机各环境可共享 `Domain=<基域名>` 的 cookie；理论上任何 nip.io 使用者可对 `nip.io` 写 cookie。开发/测试环境不放真实凭据即可。
- [无 TLS] → CA 无法验证私网地址，通配证书不可得；浏览器标"不安全"，对开发/测试可接受。已核实 `nip.io` 不在浏览器 HSTS preload，`http://` 不会被强制升级。
- [host 变长] → 最长 `ns`(60) + `.192.168.56.101.nip.io`(21) = 85 字符 < 253，实测可解析。
- [迁移期新旧 host 并存] → 旧 `*.m101.lo` ingress 规则残留（无人解析，无害但脏），在外仓承接项里登记清理。

## Migration Plan

1. 机器面：`BASE_DOMAIN` 改为 `192.168.56.101.nip.io`（`HOST` 不变）。
2. 目标机执行一次供给（`configure-addressing`）：当前 dnsmasq 未安装，`/etc/dnsmasq.d` 不存在；执行后该面转绿。
3. 读面核对：`check` 的两行由 `FAIL + SKIP` 变为 `PASS + PASS`；编排机侧核对 `getent` / 浏览器可达。
4. 外仓：`myagent` / `mynewapi` 按新 host 重部署 ingress（承接项，不在本仓）。
5. **回滚**：把 `BASE_DOMAIN` 改回旧值并再跑一次供给即可（内容比对自动重写）；若外仓已按新 host 重部署，回滚需同时回退其 ingress。
