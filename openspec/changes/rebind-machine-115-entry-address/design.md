# Design

## Context

- 115（omen）现同时持有 `192.168.31.115`（旧，声明地址）与 `10.126.126.1`（新，用户追加）。
- **入口面已就绪**：ingress-nginx 以 hostNetwork 监听 `0.0.0.0:80/443`，新地址一加即在该地址可达；它只按 `Host` 头路由。所以"不出现在新地址"的原因不是 k8s，而是规则表里的 host 仍是旧域名（`myagent-master.192.168.31.115.nip.io`）。
- **单值派生**：`HOST` 同时派生基域名 `<HOST>.nip.io`（`./norms/flow/AGENTS-deploy.md` §4.1）与机器寻址清单 `/etc/andops/addressing.json`（`skills/and-machine-provision/references/machine-standards.md` §4.10）。
- **清单是 fail-closed 判据**：`addressing_ready` 要求清单 `host = HOST` 且 `base_domain = 派生值`（`skills/and-machine-provision/scripts/lib/addressing.lib.sh:150-178`）；不一致时 `check` 的「外部入口泛解析」FAIL、原因含两个值。
- **服务地址是独立键**：入口与机器域脚本对 `REGISTRY` 都是显式值优先，缺省才回落 `${HOST}:${REGISTRY_PORT}`（`deploy/deploy.sh:247-251`、`skills/and-machine-provision/scripts/provision/configure-runtime.sh:13`）。因此"`HOST` 新、`REGISTRY` 旧"在声明层是可表达的。
- **本仓 active = `101`**：`.dsh/machines/active` 指向 101，andops 自身不在 115 上运行；所有机器域动作必须显式 `--machine 115`，否则缺省落到 101。
- **控制通道与入口地址同源**：机器域 ssh 目标拼 `SSH_USER@HOST`（`skills/and-machine-provision/scripts/lib/ssh.sh:17`）。翻 `HOST` 就是翻控制通道——新地址必须先在控制机侧可达（ssh / 端口），否则 `check` / `provision` / `repair` 全部失联，连回滚都只能手工。
- **`ensure-addressing` 的 pre = `ensure-network`**（`skills/and-machine-provision/scripts/provision/capabilities.tsv:8`）：`--only ensure-addressing` 会带上 `ensure-network`，后者只在 DNS 探测失败时才写盘，DNS 正常时为空操作。
- myagent 等其他项目仓不在本工作树内，其声明与重部署属各自仓库。

## Goals / Non-Goals

**Goals:**

- 声明（`.dsh/machines/115.env`）与机器侧供给（清单 + dnsmasq）一致地切到 `10.126.126.1`，使 `<ns>.10.126.126.1.nip.io` 在**机器配置层**可解析（泛解析 + 寻址清单）。Ingress 规则命中（各项目把自己的 Ingress host 换成新域名）归各项目自身迭代，不在本 change。
- 零破坏：不重置 k8s、不重启 containerd、不动 registry 数据与既有租户工作负载。
- 把"`HOST` 与 `REGISTRY` / `BUILD_HOST` 指向同一载体的不同地址"写成**可复核**的读法（规范一句 + 机械守卫一例），避免下一轮 `and-env-fix` 判成不自洽再改回。

**Non-Goals:**

- 不改 k8s 身份：`advertiseAddress` / 证书 SAN / kubeconfig / kubelet 节点 IP 一律不动，不做 `kubeadm reset`。
- 不撤 `192.168.31.115`；不做双域共存（旧域名在新 Ingress 规则下会落 default backend）。
- 不处理 myagent / newapi 仓自身的声明与部署（遵 `rebind-andops-machine-115` 先例的 Non-Goals）。
- 不改 `deploy/` 入口、`skills/` 行为正文、`cli/`。

## Decisions

1. **只翻 `HOST`，`REGISTRY` / `BUILD_HOST` 留旧地址**。理由：三键同翻会迫使 `ensure-runtime` 重写 `certs.d/<新 REGISTRY>` 与 containerd 的 `NO_PROXY`；本机 `PROXY_ENABLE=on`（`PROXY=http://192.168.31.4:10808`），`NO_PROXY` 现只含 `127.0.0.1,localhost,<NODE_IP>,SERVICE_CIDR,POD_SUBNET`——不改就拉取会经代理打 `10.126.126.1:5000`，表现为"镜像拉不动"；而且该单元要重启 containerd。本次目标只是入口可达，registry 通道原样不动。
   - 备选 A（全翻三键）：声明更"整齐"，但代价是重启共享机的 containerd + 代理坑，收益为零。
   - 备选 B（只加 DNS/路由不改声明）：不可行——Ingress 规则与机器清单都以 `HOST` 为唯一源，绕不过声明。
2. **保留旧地址，不 reset 集群**。k8s 身份与 registry 都在旧地址上：撤掉旧地址会让 kubelet 连不上 `advertiseAddress`（节点 NotReady），虽然 ingress 仍会继续服务。为"入口可达"付一次 `kubeadm reset`（抹租户 + 机主闸门）不值。
   - 代价（明示）：机器声明里的 `NODE_IP` 已指向新地址，而运行态仍是旧地址 → **声明新、运行态旧的已知漂移**；任何后续 `ensure-k8s`（provision / repair）都会按声明收敛，即以 `10.126.126.1` 重建集群并抹掉全部 ns/workload/PVC——机主闸门（`OWNER_GATE=on`，确认单 + 回执）会拦住，但这条路径必须在跳闸门前明示。
3. **规范补读法，而不是只写注释**。`./norms/flow/readiness-standards.md` §B 是 `and-env-fix` 语义判定的判据权威；只在 `115.env` 写注释挡不住 AI 判定（下一轮修复可能把 `REGISTRY` 改成新地址，从而引入第 1 条的代理坑）。因此在 §B「机器键 [必须] 自洽」后补一句：同一载体即可，`HOST` 是外部入口地址、`REGISTRY` / `BUILD_HOST` 是服务地址，地址可以不同。
   - 备选：不改规范、只改 skill 判据——该判据不在 skill 内，权威在规范，改 skill 等于复述（`AGENTS.md` §六.7 禁止）。
4. **机器侧只跑 `ensure-addressing`**。幂等、非破坏（写 dnsmasq conf / resolved drop-in / 清单，必要时重启 dnsmasq）；`--only` 的 pre 闭包带上 `ensure-network`，DNS 正常时后者空操作。首次执行前先 `--plan` 核拓扑序，避免把不相干的单元拉进计划。
5. **机械守卫放 `env-ready` 读面测试**。C2 的机械判据本就只看键存在（`skills/_shared/scripts/env-ready/check.sh:160-180`），新增一例"`HOST` 与 `REGISTRY` / `BUILD_HOST` 同载体不同地址 → C2 PASS"，锁住"自洽 ≠ 同值"；若未来有人把等价性加进判据，这例会先红。

## Risks / Trade-offs

- **[控制通道] `HOST` 同时是 ssh 目标**（`ssh.sh:17` 拼 `SSH_USER@HOST`）：翻 `HOST` 即翻控制通道。若控制机到 `10.126.126.1:22` 不通，机器域 skill 全部失联、回滚只能手工改文件再跑远端命令。缓解：tasks 组 1 前置只读双地址 ssh 探测，任一不通即停。
- **[漂移] 声明 NODE_IP 已新、集群仍旧** → 下一次 `ensure-k8s` 会重置集群。缓解：本 design 与 `115.env` 注释点名该后果；机主闸门为唯一放行通道；后续撤旧地址另立 change。
- **[承重] 旧地址不可撤**（k8s + registry 都在它上面）→ 活跃面所有 `10.126.126.1` 收益都建立在"旧地址常在"之上。缓解：验收项显式检查旧地址仍在、k8s Ready、registry 可达。
- **[旧 URL 失效]** 同一 Ingress 对象按新 host 重建后，`<ns>.192.168.31.115.nip.io` 落 default backend。缓解：这是预期切换代价；不做手工双活 Ingress（属未声明漂移）。
- **[跨仓漏项] myagent 的 `REGISTRY` 若非显式值**，会随 `HOST` 兜底漂到新地址，最小切失效（需补 `ensure-runtime`）。缓解：tasks 6.1 只读核对对仓声明为显式值，作为交接前置（本 change 不写对仓）。
- **[地址依赖] dnsmasq 以 `bind-interfaces` + `listen-address=127.0.0.1,<HOST>` 监听**：若 `10.126.126.1` 被移出网卡，dnsmasq 起不来。缓解：验收检查 `ip addr` 与监听地址；地址持久化（netplan）属机器侧既有供给，不在本次变更。
- **[外部性] 公网 `nip.io` 解析与客户端到 `10.126.126.1` 的路由属基础设施** → 按 `AGENTS-deploy.md` §4.1 属 advisory，不作就绪判据。缓解：验收用 `nslookup` + 直连 `Host` 头两条路径分别取证。

## Migration Plan

1. 声明：`.dsh/machines/115.env` 的 `HOST` 改 `10.126.126.1`，同处加注释（`HOST`=外部入口地址；`REGISTRY`/`BUILD_HOST`=服务地址，暂留旧址）。
2. 机器侧：`machine.sh provision --machine 115 --only ensure-addressing --plan` 核拓扑 → 去掉 `--plan` 执行 → `checks/check.sh --machine 115 --json` 期望「外部入口泛解析 PASS」。
3. 跨仓交接（**不在本 change 内**）：机器侧就绪后，各项目按自身迭代翻 `HOST` 并重部署（Ingress 以新 host 重建）；本 change 只交付机器侧 + 规范 + 守卫，out-of-scope 的交接前置记在 tasks 6.1（对仓 `REGISTRY` / `BUILD_HOST` 须为显式值）。
4. 回滚：`HOST` 改回 `192.168.31.115` + 再跑一次 `ensure-addressing`；**无 k8s 动作**，回滚廉价（对仓的 Ingress host 回退归对仓迭代）。

## Open Questions

- 旧地址的最终去留（撤掉 = k8s 重绑 + registry 迁移 + 一次机主闸门 reset）不在本次裁决范围；如需推进，另立 change 并在本 change 收口时按台账登记。
