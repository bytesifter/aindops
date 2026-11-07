# Design

## Context

本仓机器域的分工是既定的：git 归收口/看管三件套，runtime 归项目入口，机器域写动作归 `and-machine-manage`。本变更只落在后者（见 `proposal.md` 的 Why 与 Impact）。

三条现状事实决定了下面的决策，逐条带出处：

1. **provision 与 repair 是同一个脚本**（`scripts/provision/provision.sh:4-11`），唯一区分是 `--only`；同一文件里已有 G7 机主闸门示范了"入口前置闸门 + 零写流量 + 独立退出码"的形状（`provision.sh:141-163`，`lib/common.sh:109` 的 `AM_EXIT_HOLD=3`）。
2. **判定停在"对象存在"**：`checks/check.sh:119` 只判 `ingressclass nginx` 对象；`check.sh:43-44` 的 OS 判据接受 `24\.04|26\.04`。
3. **运行态修复会被供给冲掉**：`provision/configure-k8s.sh:133` 用上游 manifest `kubectl apply` 覆盖；本次在 101 手工打的 `appArmorProfile: Unconfined` 不在仓库里，任何人重跑供给都会回到 `RuntimeDefault`。
4. **t>0 没有任何观测**：101 的 20 个 timer 中无一项是本仓判定（唯一自建 `buildkit-exec-metrics.timer` 为指标采样）；`apt-daily-upgrade.timer` 每日 07:00 前后自跑，`provision/` 下对 apt 策略零声明（无 unattended 配置、无 `apt-mark hold`）；`check` 只在人或 AI 手动调用时运行。本轮取数时 101 的 ssh 连续三次超时（`uptime` 也不回），机器不可达时系统里没有任何东西会告知。

上游 baremetal manifest 的既有值（实测 `/var/cache/andops-prep/manifests/ingress-nginx.yaml`）：`maxUnavailable: 1`（:411）、`dnsPolicy: ClusterFirst`（:503）、`terminationGracePeriodSeconds: 300`（:507），**没有 `hostNetwork` 行**——`hostNetwork: true` 是本仓的 `kubectl patch`（`configure-k8s.sh:134-135`）加上的，`dnsPolicy` 没人跟上。

现场证据（101 / 115 自然实验）：两台机的 containerd v1.7.35、k8s v1.37.0、ingress 镜像 v1.15.1 与 deployment `securityContext` 完全相同，差异只在宿主（101 = 26.04 / `7.0.0-42` / AppArmor 5.0.2，115 = 24.04 / `6.8.0-142` / AppArmor 4.0.1）；101 故障期间 ingress 进程标签为受模板约束的 `cri-containerd.apparmor.d`。修复后 `crictl inspect` 变为 `cri-containerd.apparmor.d//&unconfined`，但**其他容器仍有约 500 次/分 `apparmor="DENIED" operation="signal"`（`comm="check-status"`，`signal=urg`）**——13 个容器中 12 个仍带受限标签，"pod 1/1"不等于"没受影响"。

## Goals / Non-Goals

**Goals:**

- 宿主基线成为**可判定的下限**，不再是"两种都行"；高于下限的版本合规通过，低于下限的进不了全量供给。
- 不合规机器**进不了全量供给**（零写流量），但仍**可以被定向修复**（含被装上监测）。
- 机器在 t>0 的基线漂移**可被发现**（快照 + 新鲜度判定），且漂移不制造周期性告警噪声。
- 运行态配置由供给生成，重复供给不冲掉本次修复。
- 判定能区分"对象存在"与"数据面通"——本次故障下前者全绿、后者全红。

**Non-Goals（设计层边界，非 proposal 范围重述）:**

- 不引入 OS 安装/升级机制（`provision` 仍是"配置机器"，不是"造机器"）。
- 不建 per-host 例外表——任何例外机制都会成为新的漂移面。
- 不把 ingress 上游 manifest 收进仓库自行维护（等于 fork）。
- 不做内核包 `hold`（理由见 D7）。
- 不做包集合全量指纹（理由见 D11）。
- 不做告警路由、值班与静默窗口——本变更只把状态落成可被判定的形状。
- 不做自动升级与自动回滚：监测发现问题只报告，动作仍由人经入口触发。

## Decisions

### D1 门禁放 `provision.sh` 入口，不做成能力单元

**决策**：门禁在入口、拓扑排序之前执行，纯只读，不合规时不发出任何写流量。

**备选与否决理由**：把 `ensure-host-baseline` 写进 `capabilities.tsv`（`pre` 为空、排最前）——被否决：能力单元是"收敛到某状态"的语义，而门禁是"拒绝进入"的语义；更硬的一点是能力单元会被 `--only` 的选择集与 `pre` 闭包排除（`provision.sh:100-122`），门禁天然可以被跳过。G7 已经证明入口闸门这套形状在该脚本里可用，复用比新造机制便宜。

**退出码**：新增 `AM_EXIT_BASELINE=4`（与 `1` 执行失败、`3` 机主 HOLD 并列），使上层（`check` 汇总、收口套件）能区分"机器坏了"与"机器不对"。

### D2 分级放行：全量硬拦、`--only` 软告警

**决策**：`AM_ONLY_SET=1` 时打印偏离项后继续；否则 exit 4。

**备选与否决理由**：无条件硬拦（被否决）——`provision`/`repair` 同体，会把"不合规"变成"不可救援"：115 某天坏了既不能修也不能重建，而本变更明确不重建机器。全部放行（被否决）——等于没有门禁。

**失败的输出责任**：拒绝时 [必须] 逐项列出期望值与实测值，并给出三条出路（升级 / 重建 / 走 `--only`），使门禁本身承担决策记录的职责。

### D3 静态断言在 provision，行为断言在 check

**决策**：断言清单只存一份（`scripts/lib/host-baseline.env`，每条 = 「名称 | 远端只读探针 | 比较方式 | 期望键」，期望值一律由注入键提供、清单内不带字面版本），三处消费——`provision` 门禁用其静态子集（os / kernel / apparmor / arch），`check` 用全量并额外挂 ingress 三级行为断言，`configure-host-watch` 取基线三键做周期快照。

比较统一走 `lib/version-compare.lib.sh` 的 `am_version_ge`（纯 awk 分段比较，控制侧 Windows Git Bash 与目标机 Ubuntu 同一实现；[禁止] 依赖 `dpkg --compare-versions` 或 `sort -V`——前者控制侧不存在，后者在目标侧的行为要另验）。该 lib 经 `am_pipe_payload` 下发，与 `floor.lib.sh` 的惰性加载同形。

**理由**：初始化前机器上无容器、无 registry、无 k8s，只能静态判定；而静态判定的盲区是实证过的——故障发生在 `7.0.0-38 → 7.0.0-42` 的 patch 级跳变上，"kernel 属于 7.0.0 线"完全合规，故障照发。所以静态断言挡"型号不对"，行为断言挡"型号对但行为不对"，两者盲区不重叠。

### D4 统一配置改在"生成处"，不改运行态

**决策**：`containerd config.toml` 的改动落在 `configure-runtime.sh:133` 的生成点之后（与既有 `SystemdCgroup` / `config_path` 两行 `sed` 同形，保持幂等）；ingress 的改动落在 `configure-k8s.sh` 既有的 patch 块内。

**理由**：`configure-k8s.sh:133` 每次供给都用上游 manifest 覆盖，运行态改动必然被冲掉——本次手工 patch 就是反例。改在生成处才满足"重复供给收敛到同一结果"。

### D5 AppArmor 收敛在宿主层 + workload 层写"铭牌"，并承认二者不是双层防御

**决策**：

- 宿主层：CRI `disable_apparmor = true`（覆盖全机全部 k8s 工作负载，含同机租户——`mynewapi` 那类本仓控制不到的工作负载正是这次漏掉的关键）；
- 另外两处 `nerdctl run` 加 `--security-opt apparmor=unconfined`（CRI 开关管不到 nerdctl 容器：registry / registry-ui 走 `nerdctl-default` profile）；
- workload 层：`appArmorProfile: Unconfined` 显式写入 ingress patch 块。

**必须写清的一点**：`disable_apparmor = true` 时 containerd 忽略 `appArmorProfile`，所以该字段此刻是**死字段，不是第二道防线**。仍写死它的三条理由是：可审计（看到 Unconfined 能查到为什么）、可回退缓冲（若有人把开关改回 false，ingress 不立刻复发）、防误读（否则字段为空，下一个人会以为没做过这个决定）。

真正的第二层在 `check` 侧，且断言要写成"实际生效的约束不是受限 profile"，而不是断言某个具体机制——这样对 `disable_apparmor` 与 `appArmorProfile` 两种实现都成立。

**备选与否决理由**：只改 CRI（被否决：若开关被回退，ingress 立刻复发）；只改 workload（被否决：租户与 12/13 个容器仍受约束，且没有解除"kernel patch 跳变 → 信号被拦"的耦合）。

### D6 ingress 显式化取中档：五项，不 fork manifest

**决策**：接管影响可用性的五项——

| 面 | 现值 | 决策 |
|---|---|---|
| `hostNetwork` | `true`（本仓 patch） | 保留，进同一 patch 块 |
| `appArmorProfile` | 空（运行态被手工 patch 成 Unconfined） | 显式写 `Unconfined` |
| `dnsPolicy` | `ClusterFirst`（上游默认，未随 hostNetwork 跟上） | 改 `ClusterFirstWithHostNet` |
| rollout 超时 | 超时只 `log` 提示（`configure-k8s.sh:136-137`） | 改为失败；超时值 [必须] ≥ 优雅期 + 调度余量（如 600s） |
| 更新语义 | 无人声明 | 脚本注释写明：单副本 + hostNetwork ⇒ 同一节点只能一个实例 ⇒ `maxSurge` 用不上 ⇒ 更新必然是 Recreate 语义，断服窗口 ≈ `terminationGracePeriodSeconds`(300s) |

**备选与否决理由**：整份 manifest 进仓库（被否决）——等于 fork ingress-nginx，此后每次版本推进都要做三方合并，与本仓"规定基线、不造平台"的立场相反。

### D7 不冻结内核包：解除耦合 + 行为断言

**决策**：`apt-mark hold` 内核相关包 [禁止] 纳入本变更；改为"D5 解除 AppArmor 耦合 + check L3 行为断言"。

**理由**：故障是 patch 级跳变，冻结"线"挡不住；要真挡住只能钉死具体版本，代价是长期不拿内核安全更新。而一旦 `disable_apparmor = true` 生效，"内核 patch 跳变 → nginx 信号被拦"这条链路本身就不存在了——**解耦比冻结更根本**。

**备选与否决理由**：`hold` 具体版本（被否决：安全更新停摆，且解冻仍是靠人记得）；只加行为断言不解除耦合（被否决：故障照样发生，只是更早被发现）。

### D8 115 长期红，不开例外

**决策**：115 全量供给被拦、`--only` 可修、`check` 红，登记为可见债务。

**备选与否决理由**：per-host 例外（被否决：一开例外，"统一"退回"宽容"，例外表本身成为新的漂移面）；就地 `do-release-upgrade`（被否决：OS + kernel + AppArmor + containerd 四个变量同时变，出问题无法归因）；重建（用户明确不做）。

**环境事实更新（2026-11-07，实施期）**：115 已由机主侧升级为 `ubuntu 26.04` / `7.0.0-43-generic` / AppArmor `5.0.2`，四项基线全 PASS，债务按 §4.15 的关闭条件移出。本条**决策不变**（仍不开 per-host 例外、仍不做就地升级/重建）；变的是证据分工：
- 负向路径（门禁 `exit 4` 且零写流量、`check` 三项 FAIL）改由桩测承担（`tests/host-baseline-gate.test.sh` / `tests/check-host-baseline.test.sh`），115 不再充当天然负样本；
- 7.5 的"115 反向验证"因此不再可按原样执行；[禁止] 为凑负样本而降级任何机器或临时把某台机器改到基线外。
- 这一变化同时验证了门禁设计的**可退出性**：机器变合规后门禁自然放行，不需要改配置或改判据——但 115 的其余就绪缺口（`测试runner镜像` / `ingress-L2` / 算力限额 / 执行器指标）仍要按既有能力单元收敛，与本变更无关。

### D9 基线取下限，不取单值

**决策**：三个键都表达下限——`os_min: "26.04"` / `kernel_min: "7.0.0"` / `apparmor_min: "5.0"`，外加 `os_family: ubuntu`；判据是「实测 >= 下限」。等值匹配 [禁止] 出现在门禁、`check`、监测三处任何一处。

**理由**：

- 等值把"合规的 patch 升级"判成不合规。101 从 `7.0.0-38` 到 `-42` 是安全更新，不是偏离；要求它重新登记一个新的合法值，等于让每次安全更新都必须改仓库。
- 等值要随每个点版本扩表（26.04、26.10、28.04……），加完仍然不知道"在表里"是否等于"行为对"。下限把这张表压成一个数。
- 下限与既有裁定一致：115 的 24.04 低于下限，仍然红、仍是债务（D8 不变）；101 的 26.04 / `7.0.0-42` / AppArmor 5.0.2 分别高于三个下限，无需改造。

**代价（如实写明）**：下限放过"太新"的版本——未来 28.04 未经我们验证也会通过门禁。这不是等价保证：下限只挡"太旧"，"太新"由两类信号兜底——`check` 的 ingress L2/L3 行为断言（每次 `check` 都实测），以及 D10 的漂移快照（版本一变就留痕，`andops_host_baseline_drift` 指标可接告警）。

**备选与否决理由**：等值匹配（否决：见上；且本变更诞生于一次 patch 级跳变，等值判据对这类跳变没有解释力）；维护支持矩阵（否决：矩阵是"名字清单"，而事故的判据不在名字层）。

### D10 系统版本监测：独立能力单元 + 双判据

**决策**：

- 新增能力单元 `ensure-host-watch`（`capabilities.tsv` 中 `pre` 为空、`risk` 为空），payload 为新增的 `provision/configure-host-watch.sh`；
- 形态复用机上既有先例（`configure-monitor.sh:207-225` 的 `buildkit-exec-metrics.service/.timer`）：`host-baseline-watch.service`（oneshot）+ `host-baseline-watch.timer`（`OnBootSec=2min` / `OnCalendar=hourly` / `Persistent=true`）；
- 产物两件：快照状态文件 `/var/lib/andops/host-baseline.state`（`CHECKED_AT` / `OS_ID` / `OS_VERSION` / `KERNEL` / `APPARMOR` / `BASELINE_OK` / `DRIFT` / `DRIFT_FIELDS`，原子写）与 `/var/lib/node_exporter/textfile/host_baseline.prom`（`andops_host_baseline_ok` / `_drift` / `_checked_timestamp` / `_info{os_version,kernel,apparmor}`）；
- `check` 增两类判定：宿主基线三项 `OS版本` / `内核基线` / `AppArmor`（各自低于对应下限 → FAIL，与门禁同源同判，三者合起来即"系统版本合规"）与 `系统版本监测`（状态文件缺失、`CHECKED_AT` 超过 2 个周期、或状态值与本次实测不一致 → FAIL；`DRIFT=1` → PASS 但 detail 带差异字段）。

**为什么不并入 `configure-monitor`**：`MONITOR` 是声明面键（默认 `on`），`MONITOR=off` 时 `ensure-monitor` 不在计划里。版本监测若挂在它名下，关掉监控就把"机器变了没人知道"这条能力一起关掉——而本次事故正是"没人知道"。

**为什么判据要分裂**：只有一个红项时，115 的长期不合规会每小时把同一条告警刷一遍，最后一定被静音。分裂后：`系统版本合规`回答"这台机器该不该用"（115 红、登记债务，人看 `check` 输出），`系统版本监测`回答"监测自己有没有活着"（停摆才红）；漂移只进 detail 与指标，由告警通道按需取。

**为什么监测不依赖 node_exporter**：textfile 目录由监测脚本自建；`MONITOR=off` 或无 exporter 时指标无人采集，但状态文件仍可被 `check` 判定，能力不降级。

**备选与否决理由**：并入 `configure-monitor`（否决：受 `MONITOR` 开关牵连）；用 cron（否决：机器既有调度面是 systemd timer，混两套要两处排障，且 `Persistent=true` 的补跑语义要自己写）；周期跑全量 `check`（否决：34 项判定要 ssh / curl / 集群访问，成本高且依赖凭据；监测只读三个宿主值，零依赖）；只写指标不写状态文件（否决：无 exporter 时无法判定，且指标聚合跨不过重启）。

### D11 监测面止于基线三键，不做包集合全量指纹

**决策**：监测面 = `os-release` 的 `ID` / `VERSION_ID` + `uname -r` + `apparmor_parser --version`，与 D9 的三个下限一一对应。`dpkg-query` / apt history 的全量摘要 [禁止] 纳入本变更。

**理由**：本变更要闭合的是"基线漂移"，三键正是基线本身；全量包指纹会把任何一次 apt 安全更新都算作漂移，而仓库对此没有"该怎么办"的答案——没有消费者的问题会退化成噪声。

**代价**：apt 升级了不在这三键里的包（libc / systemd / iptables / AppArmor 套件除版本号以外的行为）不会被监测发现。这条写进 Risks，不假装闭合。

**关闭条件**：出现"包集合漂移导致工作负载故障、且三键全绿"的二次事故时，才引入全量摘要与差异归因——那时才有明确的消费者与判据。

## Risks / Trade-offs

- **[机器级放弃 AppArmor 这一层]** → 保留 `runAsNonRoot` / `capabilities drop ALL` / seccomp `RuntimeDefault` / 内网专测 / 机主闸门；同时在 `references/machine-standards.md` 写明"为什么 + 依据 + 回退条件"（containerd 或 AppArmor 修复 stacking 行为后重新评估），避免半年后有人把它当配置错误改回去而故障原样复发。
- **[内核补丁仍可能引入其他不兼容]** → 本变更只闭合 ingress 数据面这条链；其余维度靠既有判定项，覆盖不全，如实记录而不假装闭合。
- **[全量硬拦使 115 无法被初始化]** → 设计意图（不可初始化 ≠ 不可救援）；代价是新项目/新租户不能在 115 上初始化，需在 `check` 输出与 `machine-standards` 中明示。
- **[ingress L3 探针依赖集群已有 ingress 资源]** → 无资源时记 SKIP 而非 FAIL（避免空集群假红），且 SKIP 不计入就绪达标。
- **[rollout 失败化会让供给更"脆"]** → 单副本 + hostNetwork 的更新窗口本来就是数分钟 Pending；失败化是把"沉默的坏"变"吵闹的坏"。超时值必须对齐 `terminationGracePeriodSeconds: 300`，沿用现有 120s 会必然失败。
- **[`dnsPolicy` 改为 `ClusterFirstWithHostNet`]** → controller 同时使用集群 DNS 与宿主解析；验证点：ingress 数据面与 webhook 证书生成均正常（属于 tasks 的验收项，不是"改完就算"）。
- **[基线键未进转发链]** → `machine-env-prefix.test.sh` 与 `version-defaults.test.sh` 是既有守卫；新键漏登记会在测试里红，不靠人记。
- **[下限放过"太新"的版本]** → 未来 28.04 未经我们验证也能通过门禁；缓解是 ingress L2/L3 行为断言与漂移指标，不是"已验过 28.04"。这是下限语义的固有代价，不在本变更内消除。
- **[三键监测覆盖不到包集合]** → apt 换 libc / systemd / iptables 之类不会触发漂移（D11）；关闭条件已写明，不假装闭合。
- **[监测单元被停用即红]** → timer 被 mask / disable、或机器长期关机导致 `CHECKED_AT` 过期，`系统版本监测` 判 FAIL。这是设计意图（静默停摆必须可见），代价是任何一次预期内的长关机都要人来解释一次。
- **[textfile 目录权限耦合]** → 目录归 `node_exporter` 用户，监测服务与之写权限不一致时指标会静默缺失（服务 active 而指标为空）；验收项须实读 `.prom` 内容，不止看 `systemctl is-active`。

## Migration Plan

1. 仓库侧先落配置与断言（纯脚本/默认值改动，不触机器）。
2. 101 重跑**全量** `provision`（它是新基线的合规机器）：运行态收敛到仓库，包括 ingress patch 块、CRI `disable_apparmor` 与新单元 `ensure-host-watch`。
3. 重跑 `check`：宿主断言 + `系统版本合规` + `系统版本监测` + ingress L1/L2/L3 全 PASS；另以 `crictl inspect` 确认容器实际标签不再受限、`DENIED` signal 事件归零；确认 `host-baseline-watch.timer` active、状态文件 `CHECKED_AT` 在 1 小时内、textfile 的 `.prom` 有实际内容。
4. 115 只跑 `check`（预期 `系统版本合规` 红）与"全量 provision 预期 exit 4"的反向验证（对比前后目标机无变更，证明零写流量）；再对 115 跑 `--only ensure-host-watch`（软告警放行）装监测，确认它从此能报自己的不合规——这是"硬拦不等于不能用它监控自己"的现场证明。
5. 回滚：脚本改动以 git revert 恢复；机器侧因供给幂等，重跑一次即回到旧配置。注意回滚到 `disable_apparmor = false` + 无 ingress patch 的组合会回到"故障可复发"状态，故回滚时 [必须] 保留 check 的 L2/L3 断言与监测单元，否则连发现能力一起丢掉。
