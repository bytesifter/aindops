# 迭代技术方案：pin-host-baseline-and-gate-provision（决策摘要）

迭代 `pin-host-baseline-and-gate-provision` 的技术方案总览。完整推演见落地层 `openspec/changes/pin-host-baseline-and-gate-provision/design.md`（D1 至 D11），本文件为迭代层权威摘要；两层冲突时以迭代层为准。

## 决策摘要

| 决策 | 内容 | 关联需求 |
|------|------|---------|
| D1 下限语义与声明源 | 基线是**下限**不是等值：`26.04` 合规、`26.10` 合规、`24.04` 不合规。缺省四键集中在 `norms/agents-defaults.yaml` 的 `machine.host_baseline`，脚本内 [禁止] 写字面默认；断言清单 `lib/host-baseline.env` 是唯一来历（消费方与判据都读它，缺键立即失败）。比较器 `version-compare.lib.sh` 用纯 awk 实现（不依赖目标机 `dpkg` / `sort -V` 的版本行为差异），可离线单测 | R-1 |
| D2 门禁位置：入口即判、零写流量 | 门禁放在 `provision.sh` 的 `--plan` 与 SSH 可达性之后、G7 之前、任何能力单元之前——不合规时目标机**一个写动作都没发生**（以 `dpkg -l` / `systemctl list-units` 的 md5 前后一致实证）。三条出路：全量 `exit 4`、`--only` 软告警放行、合规放行。备选「在 configure 段各自判」被否——那时已经写过别的段，零写流量不成立 | R-2 |
| D3 约束收敛选「关约束」而非「给 profile」 | 共享机上没有可维护的自定义 AppArmor profile 归属方；`disable_apparmor = true` 与 `appArmorProfile: Unconfined` 是两条覆盖面（CRI 管 k8s 工作负载、`--security-opt` 管 nerdctl 容器），均不可省。备选「只改 pod 注解」被否——CRI 侧仍会给每个容器套默认 profile | R-3 |
| D4 ingress 显式化并以 patch 施加 | 五项显式（`hostNetwork` / `appArmorProfile` / `dnsPolicy` / rollout 失败化 / 更新语义）以 `--patch-file` 一次施加；rollout 失败即 `die`（[禁止] 「起了就算成功」）。备选逐条 `kubectl patch` 被否——部分施加会留下半声明态 | R-4 |
| D5 三级判据：L2 只判「实际生效」 | L1 对象存在在故障期间就是绿的，故 [禁止] 单独作为达标依据。L2 读进程实际标签（`/proc/1/attr/current`，去 ` (enforce)` 后缀）而非配置字段：实测见过 inspect 写 `unconfined` 而进程仍是 `cri-containerd.apparmor.d//&unconfined`（堆叠态继续约束 SIGHUP）。判定为**精确等于** `unconfined`，[禁止] 子串匹配；exec 不可用（distroless）时回退 inspect 两字段形态，仍不可得则 fail-closed「未测得」。容器定位按 pod 作用域（`crictl pods -q --name` → `crictl ps -q --pod`），避免 `--name controller` 命中 `kube-controller-manager` 的假红 | R-5 |
| D6 监测拆成独立能力单元 | `ensure-host-watch` 的 `pre` 为空：监测只读宿主值，不应因 runtime/registry/k8s 未就绪而缺席。判据分裂——合规项（四项基线）与监测项（`CHECKED_AT` 新鲜度 ≤ 2 个周期 + 与本次实测自洽）分开判；漂移只进 detail 与 textfile 指标，不判红（仓库对「漂移了该怎么办」没有答案，判红会退化成噪声）。状态文件原子写、内容一致即跳过写入 | R-6 |
| D7 实测与判定分离 | 远端 probe 只回采原值（`RAW`），比较与判定全在控制侧。理由：比较逻辑复制到远端会与判据分叉（改一处忘另一处），且远端 shell 方言（busybox / dash）不可控 | R-1 / R-5 |
| D8 真机验收选 115 | `ensure-k8s` 是 init 型幂等（`kubeadm reset` + 重建），全量供给必然抹掉目标机全部 ns/workload/PVC。101 有租户 `mynewapi-master`（newapi + cache + 1 个 Bound PVC）；115 只有空壳 ns、卡住的 ingress pod、local-path，无 PVC。故全量验收落 115，101 只做「判据能在真实故障机上转绿」的正向样本（不入册重置） | R-7 |
| D9 负样本不由降级机器提供 | 115 已被机主侧升到基线，不再是天然负样本；[禁止] 为凑负样本降级任何机器。负向路径改由 ① 门禁桩（1 → `exit 4`、零写流量）与 ② 同函数两态对比（注入抬高下限 → `rc=1` 且逐项点名偏离，前后快照一致）承担 | R-2 / R-7 |
| D10 失败安全网（真机教训） | 停运行时之后的任何 `die` 都会把机器留在 containerd 已停——本迭代首次真跑即踩到（机器随后连 registry 都起不来）。故停之前备份配置、挂 `EXIT` 哨兵（未走到重启即还原并兜底拉起），重启成功后解除并清备份。同批修复：containerd 子表缩进锚定（`^\[` 匹配不到 2 空格缩进的 CRI 段）、buildkit 执行器根 cgroup 只等不建（executor 首次构建才 `mkdir`） | R-3 / R-7 |
| D11 三方案先于取证 | 三方案（requirements / proposals / test-plans）与全部源码改动先提交，`git status` 干净后才取证；证据指纹绑提交后的树，改任一字即失效 | R-8 |

## 实施约束

- 不重建、不升级任何机器：115 的基线由机主侧主动升级达成；101 保持现状（其 3 项存量 FAIL 属该机自身债务，见 `tasks.md` 7.6 关闭条件）。
- 判定口径单一权威：基线四键在 `norms/agents-defaults.yaml`、断言清单在 `lib/host-baseline.env`、判据在 `checks/check.sh`；[禁止] 在 probe 或测试里复制取值。
- 静态检查（`bash -n` / `openspec validate` / `check_*.py`）按 `norms/AGENTS-test.md` §4.4 记附加检查，不进测试计数桶。
- 改动命中 `skills/` → `local_copy_sync.py` 镜像同步后再提交；`check_skill_copy_sync.py` 须 0 处不一致。
