# 迭代技术方案：rebind-machine-115-entry-address

- 批次：2026.11.28

## 背景与约束

- 115 双地址在位：`192.168.31.115`（`wlo1`，DHCP）与 `10.126.126.1`（`tun0`，隧道）；ingress-nginx 以 hostNetwork 监听 `0.0.0.0:80/443`，新地址一加即在监听，路由只看 `Host` 头。
- `HOST` 单值派生：基域名 `<HOST>.nip.io`（`AGENTS-deploy.md` §4.1）+ 机器寻址清单 `/etc/andops/addressing.json`（`machine-standards.md` §4.10）+ 机器域 ssh 目标（`ssh.sh:17`）。
- `REGISTRY` / `BUILD_HOST` 为独立键：入口与机器域脚本显式值优先，缺省才回落 `${HOST}:${REGISTRY_PORT}`（`deploy.sh:247-251`），故「`HOST` 新、服务地址旧」在声明层可表达。
- 本仓 `machines/active = 101`：本仓自身的部署与诊断不看 115；机器域动作 [必须] 显式 `--machine 115`。
- k8s 身份（`advertiseAddress` / 证书 SAN / kubeconfig / kubelet 节点 IP）与 registry 均在旧地址上；`ensure-k8s` 是 init 型幂等（无条件 `kubeadm reset`），属 `risk=env`。

## 决策摘要

| 序号 | 决策 | 理由 | 备选与否决原因 |
|------|------|------|----------------|
| D1 | 只翻 `HOST`，`REGISTRY` / `BUILD_HOST` 留旧址 | 本次目标只是入口可达；不动 containerd 即无 `certs.d` / `NO_PROXY` 变更，拉取零风险 | 三键同翻：需 `ensure-runtime` 重启 containerd，且 `PROXY_ENABLE=on` 下 `NO_PROXY` 未含新地址会把 registry 拉取打到代理上 |
| D2 | 保留旧地址，不做 `kubeadm reset` | 入口可达不依赖集群身份；reset 会抹掉租户 ns / workload / PVC，并需机主闸门 | 一次 reset 换单地址形态：代价是租户对象，收益仅「少一个地址」 |
| D3 | 规范补读法（§B 一句），不只写注释 | `readiness-standards` §B 是 `and-env-fix` 语义判定的判据权威；注释挡不住 AI 判定 | 仅注释：下一轮修复可能把 `REGISTRY` 改回新地址，重新引入 D1 否决的代理坑 |
| D4 | 机械守卫放 `env-ready` 读面测试 | C2 判据本就只看键存在；加一例锁定「自洽 ≠ 同值」，未来判据收紧时先红 | 无守卫：判据被改成同值时行为静默变化，无人察觉 |

## 关键取舍

- 放弃「干净的单地址形态」：旧地址成为承重（k8s 身份 + registry），不能撤；声明里将长期存在「入口地址新、服务地址旧」。代价是 `NODE_IP` 声明已新而运行态仍旧的已知漂移——任何后续 `ensure-k8s`（过闸门）都会把集群收敛到新地址并重建。
- 放弃「对仓在本迭代内切换」：myagent 的 `machines/115.env` 与 Ingress 重建归其自身迭代；本迭代只做只读交接核对（`REGISTRY` / `BUILD_HOST` 是否显式）。代价是 URL 生效延后，换来本迭代不写对仓、边界清晰。
- 放弃「双域共存」：同一 Ingress 对象按新 host 重建后旧域名落 default backend，属预期切换代价；手工双活 Ingress 属未声明漂移，不做。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| myagent | `machines/115.env` 翻 `HOST=10.126.126.1`（服务地址保持显式旧址）并重部署入口 | 否（仅入口域名变） | 其自身迭代另行立项（本迭代只读交接核对） |
