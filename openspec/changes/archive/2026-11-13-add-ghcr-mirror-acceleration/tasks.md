> 上游引用完整性（`./norms/AGENTS-project.md` §6.3）：本 change 属**声明面错正 + 防回归守卫档**（无新技术方案层，显式标注「该层不存在」）；上游 = 机器域标准 §4.3（出网事实与代理注入）/ §4.5（本地 registry 唯一来源不变量）/ §三（缺省值权威）、`./AGENTS.md` §六.5（defaults 分离）、`./norms/AGENTS-deploy.md` §九（机器声明面），无缺层。
> 2026-11-13 观测轮实测改向：初稿「certs.d 挂公共 ghcr 加速源」前提失效（五链路实测终局见 design.md D3），任务组 3 由「镜像源键与 certs.d 段实现」改向「PROXY 声明链激活」；已执行动作如实勾记。

# Tasks：ghcr 出网链路修复（PROXY 声明链激活）

## 1. 迭代自举（前置）

- [x] 1.1 openspec 工件首轮落盘与提交（`0f53a841`：proposal + design + tasks + `.openspec.yaml` skip_specs）；验证：`openspec validate add-ghcr-mirror-acceleration --type change --strict` 退出码 0
- [x] 1.2 工件实测改向修订（proposal / design / tasks 三件重写并保持一致；验证：同上 strict 校验 0 + 本组任务随修订提交）
- [x] 1.3 迭代目录自举：落 `dev-notes/feature/2026.11.13-add-ghcr-mirror-acceleration/`（README 页脚身份锚 + requirements / design / test-plan 三件套；test-plan 表态按本轮改动面：unit needed——shell 守卫；systest / e2e 按零集群与零入口改动面表态）；验证：`python skills/_shared/worktree_merge_check.py --dir <本 worktree>` 的 `docs_triad` 全 ok

## 2. 链路实测证据（已完成，观测轮）

- [x] 2.1 五链路实测并留证：ghcr.io 直连 blob 停摆（56 分钟零进展、content store 45s 增量 0）、`ghcr.nju.edu.cn` 透传失败（两次各 ~20 分钟零产出退出）、`ghcr.m.daocloud.io` 匿名 403（body = `authentication required`）、旧 PROXY 10811 TCP refused、宿主直连同质；**可用链路**：宿主 xray 混合入站 10808（SOCKS5+HTTP 双模式、`::` 全接口监听），宿主与 115 LAN 双视角 manifest 实测通（401 匿名预期）；`NO_PROXY` 豁免面确认（configure-runtime 含 NODE_IP/SERVICE_CIDR/POD_SUBNET、configure-buildkit 含 RFC1918 三段）；验证：证据落 115.env 注释 + design.md D3/D7 + 迭代 dev-notes（1.3 后归档）

## 3. PROXY 声明链激活

- [x] 3.1 声明面错正：`.dsh/machines/115.env` 出网段 `PROXY=http://192.168.31.4:10811` → `http://192.168.31.4:10808`（实测端口）、`PROXY_ENABLE=off` → `on`、注释记五链路证据与 NO_PROXY 豁免说明；验证：`and-env-ready` 配置面 C2 对 `115.env` 过校验（退役键不出现、必填键齐）
- [x] 3.2 供给生效：`machine.sh provision --only ensure-runtime --machine 115 --yes`（调用方注入 defaults machine 段 env；闭包 = ensure-network + ensure-runtime；containerd 代理 drop-in 注入生效）；验证：configure-runtime 完成 + 末段 check 27 PASS，`containerd.service.d/proxy.conf` 落盘且 daemon Environment 已加载 `HTTPS_PROXY=http://192.168.31.4:10808`（`NO_PROXY` 豁免本地 registry）；buildkitd drop-in 不在闭包（后续 ensure-buildkit 收）；check 的 registry-ui / GC策略两 FAIL 为闭包外预存（见 Workflow follow-up）
- [x] 3.3 代理链路端到端验证：以目标镜像 `ghcr.io/stacklok/thv-registry-api:v1.5.3` 直接端到端验证（ghcr.io 引用无 certs.d mirror 配置 → daemon 侧解析必经代理）——**pull 1.8s 完成**（对比直连挂死 56 分钟）；验证：pull/tag/push 退出码全 0，registry `tags/list` 返回 `v1.5.3`

## 4. 本地直连不变量守卫（防回归）

- [x] 4.1 编写守卫测试：`skills/and-machine-manage/tests/proxy-no-proxy-invariant.test.sh`——断言 `configure-runtime.sh` 的 `NO_PROXY_LIST` 含 `${NODE_IP}` / `${SERVICE_CIDR}` / `${POD_SUBNET}`、`configure-buildkit.sh` 的 `NO_PROXY` 含 RFC1918 三段（10.0.0.0/8、172.16.0.0/12、192.168.0.0/16）；验证：守卫对当前实现全绿（护栏性质，防未来改动把运行期/构建期本地直连绑死到代理可用性）

## 5. 集成核验与文档影响

- [x] 5.1 集成核验：机器域 shell 守卫套件 + `python skills/_shared/tests/check_skill_contracts.py` 退出码 0 + `openspec validate add-ghcr-mirror-acceleration --type change --strict` 退出码 0；验证：三条命令退出码均 0，输出留痕
- [x] 5.2 文档影响评估（文档更新）：核对机器域标准 §4.3 与 `cli/README.md` 是否需为 PROXY 激活形态补注记——§4.3 已覆盖代理语义则落豁免声明，有缺口即小改；验证：豁免声明或文档 diff 落迭代 `dev-notes/`

## Workflow follow-up

- 实施完成后按 and-feature-qualify 准出（分层测试证据回传迭代 `test-reports/` + 验证报告留痕），再经 and-feature-admit 收口合并。
- 镜像本体补齐（toolhive-registry 第三方本地化）归入口第三方段（应用面），在 3.3 验证通过后由 myagent 侧重跑 build 第三方段完成；机器域不代生产（机器域标准 §五）。
