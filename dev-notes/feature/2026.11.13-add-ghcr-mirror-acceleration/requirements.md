# 迭代需求：add-ghcr-mirror-acceleration

- 分支：feature/add-ghcr-mirror-acceleration
- 批次：2026.11.13

## 需求清单

- R-1 115 的公网容器镜像出网经声明面代理可用：`115.env` 声明 `PROXY=http://192.168.31.4:10808` + `PROXY_ENABLE=on`，供给后 containerd 注入生效，ghcr.io 引用可拉取
- R-2 代理激活路径下「运行期 / 构建期对本地 registry 恒直连」的不变量有静态守卫（`NO_PROXY` 豁免面防回归）
- R-3 ghcr 出网链路实测证据可考古：五链路实测终局（直连停摆 / nju 失败 / daocloud 403 / 旧代理端口 refused / 宿主直连同质）落声明面注释与 change design 留档

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | P1 | 第三方镜像本地化全程被卡（56 分钟挂死态），测试机公网出网根因；[1,2,0,1,3]——影响面（镜像交付）× 复发率（每轮第三方本地化必撞）× 已证实可用解法 |
| R-2 | P1 | 不变量被静默破坏的代价是集群运行期可用性绑死桌面代理；[1,2,1,0,3] |
| R-3 | P2 | 考古价值（选型教训沉淀），不阻塞交付；[0,2,1,1,3] |

## 判据摘要

- R-1：`containerd.service.d/proxy.conf` 存在且 daemon Environment 含 `HTTPS_PROXY=http://192.168.31.4:10808`；`nerdctl pull ghcr.io/...` 退出码 0（实测 1.8s）；registry `tags/list` 含目标 tag
- R-2：`skills/and-machine-manage/tests/proxy-no-proxy-invariant.test.sh` 全绿（断言 `configure-runtime` 的 `NO_PROXY_LIST` 含 NODE_IP / SERVICE_CIDR / POD_SUBNET、`configure-buildkit` 的 `NO_PROXY` 含 RFC1918 三段）
- R-3：`115.env` 出网段注释含五链路证据；change `design.md` 存在 D3（实测终局）与 D7（PROXY 激活）决策

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无（本仓声明面与机器域守卫，零下游契约变更） | 否 | 无 |
