# 迭代需求：pin-host-baseline-and-gate-provision（宿主基线门禁与 ingress 收敛）

## 背景

101 的 ingress 故障呈现出一条断裂的判定链：`ingressclass` 对象在（L1 绿）、controller 进程在实际受限的 AppArmor 约束下反复 `SIGHUP` 被 `DENIED`（L2 红）、数据面不可用（L3 红）；而供给侧对宿主版本没有任何下限判据——机器可以停在旧发行版/旧内核/旧 AppArmor 上被「供给成功」，故障只在业务暴露面才显形。本迭代把这条链收束为「宿主基线（下限语义）→ 入口门禁（零写流量拒绝）→ 容器侧约束收敛 → ingress 显式化 → 三级判据 → 系统版本监测」，并在真机上完成验收。

## 需求清单（优先级 + 判据摘要）

| 编号 | 需求 | 优先级 | 判据摘要 |
|------|------|--------|----------|
| R-1 | 宿主基线**下限**语义与单一声明源 | 高 | 基线条目 = `os_family: ubuntu` / `os_min: "26.04"` / `kernel_min: "7.0.0"` / `apparmor_min: "5.0"`，判据为**大于等于**（等值即合规、更高即合规）；缺省唯一权威在 `norms/agents-defaults.yaml` 的 `machine.host_baseline`；断言清单 `lib/host-baseline.env` 单一来历、缺键 fail-fast；比较器为纯 awk（不依赖 `dpkg` / `sort -V`），实测只回采原值、判定全在控制侧 |
| R-2 | 入口门禁位置与三条出路（零写流量） | 高 | 门禁在 `provision.sh` 的 `--plan` 之后、可达性之后、G7 之前；全量不合规 `exit 4`（**任何写动作之前**，执行前后 `dpkg -l` / `systemctl list-units` 快照一致）、`--only` 软告警放行、合规放行；`AM_EXIT_BASELINE=4` 与既有 `1` / `3` 不冲突 |
| R-3 | 容器侧 AppArmor 约束收敛 | 高 | CRI 段 `disable_apparmor = true`（覆盖全部 k8s 工作负载，含共享机租户）+ 两处 `nerdctl run --security-opt apparmor=unconfined`（registry / registry-ui，CRI 开关管不到 nerdctl 容器）；[禁止] 回退为 `false` 或显式 `apparmor=confined` |
| R-4 | ingress 显式化与失败化 | 高 | 五项显式：`hostNetwork` / `appArmorProfile` / `dnsPolicy` / rollout 失败即 `die` / 更新语义；以 `--patch-file` 施加（[禁止] 逐条散打）；[禁止] 依赖上游默认值 |
| R-5 | ingress 三级判据（[禁止] L1 单独达标） | 高 | L1 对象存在 → L2 **就绪 + 实际生效约束**（读 `/proc/1/attr/current`，精确等于 `unconfined`；堆叠态 `cri-containerd.apparmor.d//&unconfined` 仍受限，[禁止] 子串匹配；未测得 fail-closed）→ L3 数据面（非 5xx + 日志无 `Error reloading NGINX`，无 ingress 资源时 SKIP 不判红且不计入达标） |
| R-6 | 系统版本监测（独立能力单元） | 高 | `ensure-host-watch` 不依赖 runtime/registry/k8s；timer `hourly` + `OnBootSec` + `Persistent`；判据分裂——合规项（四项基线）+ 监测项（新鲜度 ≤ 2 个周期、与实测自洽）；漂移只进 detail 与 textfile 指标、不判红；状态文件原子写 |
| R-7 | 真机验收与「不重建/不升级机器」边界 | 高 | 全量 `provision` 过 G7 两段式后在真机跑通（能力单元全 PASS、就绪判定全绿）；行为面：全部运行容器标签 `unconfined`、`apparmor="DENIED" operation="signal"` ≥10 分钟窗口为 0、reload 出现 `Backend successfully reloaded` 且错误计数 0；[禁止] 为凑负样本降级任何机器 |
| R-8 | 三方案与证据纪律 | 中 | 三方案（本目录 / proposals / test-plans）先于取证落盘并提交；证据 `code_fingerprint` 与提交后的树一致；改动命中 `skills/` → 副本同步后 `check_skill_copy_sync.py` 0 处不一致 |

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属 |
|----------|----------|---------------|------|
| 使用 `and-machine-manage` 的项目（经 `and update` 分发） | 全量 `provision` 会在宿主低于基线时以 `exit 4` 拒绝（零写流量）；低于基线的目标机须先升级发行版/内核/AppArmor，或改用 `--only` 选择型供给 | 是（仅对低于基线的机器；合规机行为不变） | 由使用方项目自建 change 处置其机器升级，本迭代只负责判据与拒绝语义 |

> 本迭代不重建、不升级任何机器；115 的基线由机主侧主动升级达成，不计为本变更所为。
