# 测试计划 pin-host-baseline-and-gate-provision

- 时间：2026-11-07
- 应用：andops（声明面 `deploy/project.yaml` 的 `test_units`：`andops`(unit+systest) / `cli`(unit)，义务 4 份；e2e 恒项目一份）
- 分支：master（本 change 在 master 工作树内实施，未建 feature worktree）
- 档位（profile）：delivery

## 决策摘要

本 change 把 101 的 ingress 故障收束成一条可判定的链：**宿主基线（下限语义）→ 入口门禁（全量硬拦 `exit 4` / `--only` 软告警）→ 容器侧 AppArmor 收敛（CRI `disable_apparmor` + 两处 `nerdctl run`）→ ingress 显式化（hostNetwork / appArmorProfile / dnsPolicy / rollout 失败化）→ 三级判据（L1 对象 / L2 就绪+实际生效约束 / L3 数据面）→ 系统版本监测（独立能力单元 `ensure-host-watch`）**。

改动面分四类：**执行层**（`lib/common.sh` 门禁与闸门、`provision.sh` 入口三分支、`configure-runtime.sh` / `configure-registry-ui.sh` / `configure-k8s.sh` 的收敛面）、**新增单元**（`lib/host-baseline.env` 断言清单、`lib/version-compare.lib.sh` 比较器、`configure-host-watch.sh` 监测单元）、**判定层**（`checks/check.sh` 四项基线 + 监测 + ingress L2/L3，实测与判定分离）、**声明/规范层**（`norms/agents-defaults.yaml` 的 `machine.host_baseline` 四键、`machine-standards.md` §4.7/§4.15/§4.16）。

判定风险集中在三处：① **门禁的「零写流量」**——拒绝必须是执行前的只读判定，不能"先做一半再发现不合规"；② **ingress L2 的「实际生效 vs 配置已写」**——实测见过 inspect 字段写 `unconfined` 而进程实际仍是 `cri-containerd.apparmor.d//&unconfined`（堆叠态，基础 profile 继续约束 SIGHUP）；③ **监测的「活着 vs 达标」分裂**——停摆必须红、漂移只进 detail。三者都在 unit 层用桩覆盖正反两路，e2e 在真机（115）上验行为面。

```test-stances
layer_stances:
  - layer: unit
    stance: needed
  - layer: systest
    stance: needed
  - layer: e2e
    stance: needed
```

## 需求覆盖（R 项 → 层）

需求清单见 `../../requirements/pin-host-baseline-and-gate-provision/README.md`；技术决策见 `../../proposals/pin-host-baseline-and-gate-provision/README.md`（D1–D11）。

| 需求 | 覆盖层 | 覆盖点 |
|------|--------|--------|
| R-1 下限语义与声明源 | unit / systest | `version-compare.test.sh`（等值 PASS / 低一位 FAIL / 不依赖 `dpkg`）、`host-baseline-manifest.test.sh`（缺键 fail-fast）、`check-host-baseline.test.sh`（四项判定） |
| R-2 门禁位置与零写流量 | unit / e2e | `host-baseline-gate.test.sh`（1 → `exit 4`、零写流量、`--only` 只告警）；115 两态对比（注入抬高下限 → rc=1）与前后快照一致 |
| R-3 容器侧约束收敛 | unit / e2e | `apparmor-unification.test.sh`（CRI 段 + 两处 nerdctl + EXIT 哨兵）；115 全量供给后 `disable_apparmor = true` |
| R-4 ingress 显式化 | unit / e2e | `ingress-config-declared.test.sh`（五项显式 + `--patch-file` + rollout `die`）；115 供给后三字段与 rollout 1/1/1 |
| R-5 三级判据 | unit / e2e | `check-ingress-probe.test.sh`（L2 两轴、堆叠态、未测得 fail-closed、L3 四分支）；115 的 L1/L2 PASS 与 L3 SKIP |
| R-6 系统版本监测 | unit / e2e | `host-watch.test.sh`（unit 段、原子写、不 source 基线清单）、`check-host-baseline.test.sh`（监测四分支）；115 的 `系统版本监测` PASS |
| R-7 真机验收与机器边界 | e2e | 115 全量 `provision` rc=0 + 行为面三项（标签 / DENIED 窗口 / reload） |
| R-8 三方案与证据纪律 | 全程 | 三方案先于取证提交；证据指纹与提交后的树一致；副本同步 0 处不一致 |

## 分层映射与通过标准

| 层 × 被测单位 | stance | 通过标准 |
|---------------|--------|---------|
| 单元 × andops | needed | `skills/and-machine-manage/tests/*.test.sh` **25 个套件全 rc=0**，其中本 change 新增/改写：`check-host-baseline.test.sh`（40 项：四项下限判定、等值 PASS、低一位 FAIL、监测四分支 + `DRIFT` 只记不判红）、`check-ingress-probe.test.sh`（39 项：L2 就绪×行为两轴、堆叠态不被子串放过、未测得 fail-closed、多容器任一受限 FAIL；L3 5xx/日志计数/不可达/SKIP）、`host-baseline-gate.test.sh`（29 项：门禁 1→`exit 4`、零写流量、`--only` 只告警）、`host-baseline-manifest.test.sh`（25 项：断言清单单一来源、缺键 fail-fast）、`host-watch.test.sh`（19 项：unit 段、原子写、不 source 基线清单）、`apparmor-unification.test.sh`（10 项：CRI + 两处 nerdctl 三处同值）、`ingress-config-declared.test.sh`（14 项：五项显式 + `--patch-file` + rollout `die`）、`version-compare.test.sh`（15 项：纯 awk 比较器，不依赖 `dpkg` / `sort -V`）；零失败、无空理由跳过 |
| 单元 × cli | needed | `cli` 侧既有单元套件回归（本轮不动 `cli/` 源码，回归锁） |
| 系统内 × andops | needed | 把 skill 作为一个整体可用：`python skills/_shared/tests/*.py`（共享引擎 + 守卫）全过；`check_skill_contracts.py` / `check_norms.py .`（errors=0 warnings=0）/ `check_no_loose_defaults.py` / `check_skill_copy_sync.py`（0 处不一致）均 exit=0；`skills/` 与 `.opencode/skills/` 副本 SHA256 全等 |
| 端到端 × 项目 | needed | 经标准入口在真机（**115**）跑**全量 `provision`**（过 G7 机主闸门两段式）→ 运行态收敛到仓库；随后 `check --machine 115` 的**宿主基线四项** + `系统版本监测` + `ingress-L1/L2/L3` 全 PASS（无 ingress 资源时 L3 按 SKIP 口径）；行为面：全部运行中容器 `/proc/1/attr/current` 去 `(enforce)` 后恰为 `unconfined`、`dmesg` 的 `apparmor="DENIED" operation="signal"` 在 ≥10 分钟窗口为 0、触发一次 ingress reload 后 `Backend successfully reloaded` 出现且 `Error reloading NGINX` 计数 0；证据落 `dev-notes/test-reports/pin-host-baseline-and-gate-provision/latest/` |

## 覆盖取舍

- **门禁的负向路径不在真机做**：115 已被机主侧升级到基线（`26.04` / `7.0.0-43-generic` / `5.0.2`），不再是天然负样本；[禁止] 为凑负样本降级任何机器。负向路径由 ① `host-baseline-gate.test.sh` 桩（门禁 1 → `exit 4`、零写流量）与 ② 115 真机上的**同函数两态对比**（注入抬高下限 → `rc=1` 且逐项点名偏离，`dpkg -l` / `systemctl list-units` md5 前后一致）共同承担。
- **e2e 选 115 而非 101**：`ensure-k8s` 是 init 型幂等（`kubeadm reset` + 重建），全量供给必然抹掉目标机集群全部 ns/workload/PVC。101 有租户 `mynewapi-master`（newapi + cache + 1 个 Bound PVC）；115 只有 ingress-nginx（1 Pending + 1 Terminating）与 local-path、无 PVC。101 的 ingress 已收敛（L2/L3 PASS），不需要再重置它来"验证一次"。
- **L2 只判「实际生效」，不判机制**：`disable_apparmor`（CRI 侧）与 `appArmorProfile: Unconfined`（pod 侧）都能让约束消失，断言机制会让另一种实现永远判不出。故优先读 `/proc/1/attr/current`（进程实际标签），exec 不可用才回退 inspect 的两个字段；且判据是**精确等于** `unconfined`——堆叠态 `cri-containerd.apparmor.d//&unconfined` 仍受基础 profile 约束（实测 SIGURG 持续被 DENIED），子串匹配会把它放过。
- **监测不做包集合全量指纹**：只盯基线四键（OS 家族/版本、内核、AppArmor）。全量 `dpkg` 指纹会把任何一次安全更新算漂移，而仓库对"该怎么办"没有答案（没有消费者的问题会退化成噪声）；关闭条件已写入 §4.16。
- **静态检查不计入测试计数**：`bash -n`、`openspec validate --strict`、`check_*.py` 判定的是"不运行程序即可判定的静态属性"，按 `./norms/AGENTS-test.md` §4.4 作为**附加检查**记入 `report.md`，不进 `summary.json` 的计数桶。
- **101 的 ingress 收敛证据是本 change 的"前一轮"**：101 的 L2（`实际生效约束=unconfined`）与 L3（`返回 200`、日志无 `Error reloading NGINX`）已实测留证，用作「判据在真实故障机上能转绿」的正向样本；但它不替代 115 的 e2e（115 是全量供给后从零收敛的那条路径）。

## 用例数变化

- 首轮（本 change 新增 8 个套件断言扩展，其余 17 个套件为既有回归）。

**最后更新**：2026-11-07 ｜ **版本**：1.0
