# Proposal

## Why

115（omen，Ubuntu 24.04）现同时持有 `192.168.31.115`（旧，原声明地址）与 `10.126.126.1`（新加）。外部入口（`http://myagent-master.10.126.126.1.nip.io/` 这类环境 URL）要迁到新地址，但本次**不动 k8s**：ingress-nginx 以 hostNetwork 监听 `0.0.0.0:80/443`，新地址一加就已可达，缺的只是声明与机器供给清单里的地址。

当前机器声明是单值派生：`HOST` 同时派生基域名 `<HOST>.nip.io`（`norms/flow/AGENTS-deploy.md` §4.1）与机器寻址清单（`machine-standards.md` §4.10），清单是 fail-closed 判据（与 HOST 不一致即不就绪、原因含两个值）。因此不翻 `HOST`，新域名没有 Ingress 规则命中（落 default backend），消费方 `check` 也会因清单不一致红。

## What Changes

- **`HOST` 位移（唯一值变更）**：`.dsh/machines/115.env` 的 `HOST` `192.168.31.115` → `10.126.126.1`；`REGISTRY` / `BUILD_HOST` **保持旧地址**（最小切：入口地址与服务地址分离，避免被迫重启 containerd）。
- **机器侧一次非破坏供给**：`ensure-addressing`（`--only`，pre 闭包含 `ensure-network`）重写 dnsmasq `listen-address` 与泛解析映射，并翻转 `/etc/andops/addressing.json` 的 `host` / `base_domain`。
- **规范补读法**：`norms/flow/readiness-standards.md` §B「机器键自洽」写明"同一载体即可、地址可不同"（`HOST` = 外部入口地址；`REGISTRY` / `BUILD_HOST` = 服务地址），防止后续 `and-env-fix` 的语义判定把本次切法判成不自洽再改回去。
- **机械守卫**：`env-ready` 读面测试新增一例——同一载体的不同地址 → C2 PASS，锁住"自洽 ≠ 同值"的读法。
- **不处理**：其他项目仓（myagent / newapi）自身的机器声明与重部署（各自仓库另做，遵 `rebind-andops-machine-115` 先例的 Non-Goals）；k8s 身份、registry、containerd、`deploy/` 入口均不改。

## Capabilities

### New Capabilities

（无——本仓 `openspec/` 不设 specs（`AGENTS.md` §六.9）；本 change 为声明面 + 规范读法 + 机器侧一次幂等供给，无 spec 级行为变化。）

### Modified Capabilities

（无。）

## Impact

- **声明面**：`.dsh/machines/115.env`（一行值 + 注释）；`.dsh/machines/active` = `101` 不动——本仓自身诊断 / 部署不看 115，本 change 对 andops 自身零影响，机器域命令须显式 `--machine 115`（缺省取 active 会打到 101）。
- **规范**：`norms/flow/readiness-standards.md` §B 一句读法（该文件是 `and-env-diagnose` / `and-env-fix` 的判据权威）。
- **机器面（运行态，非代码）**：115 的 dnsmasq 配置与寻址清单；k8s / registry / containerd 不动。
- **跨仓**：myagent 仓需同款 `HOST` 位移 + 重部署，Ingress host 才会变成 `<ns>.10.126.126.1.nip.io`；属其自身迭代，不在本 change 范围（本 change 只做只读交接核对，见 tasks 6.1）。
- **硬约束（design 预置）**：旧地址 `192.168.31.115` 不可撤——k8s 身份（`advertiseAddress` / 证书 SAN / kubeconfig）与 registry 都在它上面；声明里 `NODE_IP` 已指向新地址而运行态仍旧，属已知漂移，任何 `ensure-k8s` 会按机主闸门收敛并重置集群。
