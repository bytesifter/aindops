# Proposal

## Why

机器域的**制品准备（`prepare-*`）**与**配置（`configure-*`）**两段之间，**失败语义与前提强度不一致**：准备段"失败了只警告"（fail-open），配置段"先做破坏性清理、再要求前提就绪"（fail-closed）。二者组合，使幂等从「收敛到基线」退化为「**可能倒退**」——实测在 `101` 上把机器从「有监控」打成「无监控」。

实测链路（`provision --machine 101`，由 change `declare-registry-ui-surface` 的目标机验收触发）：

```
  1. prepare-monitor：prometheus 102MB 下载被加速器限速到 ~10KB/s
       -> am_dl 的速度护栏（--speed-limit 20480 --speed-time 30）主动中止
       -> 代码 `|| log "[prepare-monitor] 警告：...下载失败"`
       -> 只警告，能力仍记 PASS、日志照打「完成」            <== fail-open
  2. configure-monitor [1/9]（L56-59）先做破坏性清理：
       mt_stop_monitor
       rm -f /usr/local/bin/prometheus /usr/local/bin/promtool /usr/local/bin/node_exporter
       rm -rf /etc/prometheus /var/lib/prometheus
       -> 把机器上【原本活着】的监控拆干净                   <== 破坏性前置
  3. configure-monitor [5/9][6/9]（L93-131）才校验前提：
       from_cache(缓存) -> 装
       elif bl_satisfied(机器已具备) -> "保留现版本"          <== 死分支：[1/9] 已把它删了
       else -> die
       -> 判据写作"缓存有 或 已具备"，实际只剩"缓存有"
  => 缓存缺 -> 先删掉活着的监控 -> 再 die -> 能力倒退，
     且 provision 在【收尾的就绪判定之前】中止（本次停在 13/14 步）
```

这不是孤例：**fail-open 在 prepare 段是系统性的**（7 处 `am_dl` 吞失败，其中 `prepare-buildkit` / `prepare-helm` 还显式 `exit 0` 强化之）；而"破坏性前置 + 判据自洽性"的问题在 `configure-monitor` 上表现为**倒退**（在 `configure-k8s` 上表现为集群重置，属另一主题）。

这违反**既有声明**：`and-machine-manage` spec「机器域不变量地板」已声明「不可逆动作交人（失败即停）」与「决定留痕」；`base-definition` §二 声明「产物必达 / 正确」。**本次是把实现拉回既有声明**，不改变行为契约。

## What Changes

- **准备段失败 [禁止] 静默降级**：`prepare-*` 中制品准备失败不得以警告吞掉（`|| log`、以及 `prepare-buildkit` / `prepare-helm` 的 `|| { log; exit 0; }`），[必须] 使该**能力单元 FAIL**，由 `单步失败即停` 阻断其后的 configure 段——使"供给了但没准备好"不再可能，机器**不倒退**。合法免准备路径**只有**两条：制品已缓存，或机器已具备（`bl_satisfied`）。
- **配置段：稳定性校验前置 + 判据自洽**：
  - 破坏性动作 [必须] 在其"装 or 保"的**稳定性校验通过之后**执行；校验不过即 `die`，[禁止] 先拆。
  - 校验判据 [必须] 与其后动作自洽：走「保留现版本」则 [禁止] 先删；走「从缓存装」则缓存 [必须] 就绪。（消除 `configure-monitor` 中不可达的"保留现版本"死分支。）
- **判据一致性**：`prepare-monitor` 的 `node_exporter` / `prometheus` 补 `bl_satisfied` 判据（对齐同文件 `grafana` 与 `prepare-runtime` / `prepare-k8s` 的既有范式）——使"机器已具备"成为**合法免准备**，避免在无需下载时去下载并可能失败。
- **不变量 + 确定性守卫**：机器域行为标准补「**prepare↔configure 契约**」不变量（准备失败不得静默；破坏性动作 [必须] 先校验前提），并配**离线守卫**（静态断言 + 负向用例）。

## Capabilities

### New Capabilities

无 —— 本次不引入新的对外能力，只把两段之间的契约与失败语义收紧到既有声明。

### Modified Capabilities

无 —— 本次**不改变** `and-machine-manage` spec 的**采用范围枚举**（供给面集合不变：运行时 / registry / 人面向 UI / k8s / 集群验证 / 监控 / buildkit / 部署密钥 age），只改 skill 内部**行为标准**（`references/`）与实现体；该 spec 自身场景「行为标准变更不同步 spec」适用。故 `.openspec.yaml` 设 **`skip_specs: true`**。

## Impact

- **skill 源**：`scripts/provision/prepare-runtime.sh` / `prepare-k8s.sh` / `prepare-helm.sh` / `prepare-buildkit.sh` / `prepare-monitor.sh`（失败语义 + 判据）、`scripts/provision/configure-monitor.sh`（校验前置 + 判据自洽）、`references/machine-standards.md`（契约不变量）、`SKILL.md`（义务与脚本表）、`tests/`（新增守卫 + 负向用例）。
- **部署副本**：`.opencode/skills/and-machine-manage/**`（由 `and update` 同步，须 IDENTICAL）。
- **目标机验收（`101`）**：① 受控故障注入 → 断言准备段 **FAIL 即停**、其后的 configure **未执行**（能力日志无对应项）、机器状态**与运行前一致**（不倒退）；② 正常路径（制品可得）跑通 → 监控三件套恢复 `active`、`check` 全绿。
- **非目标**：
  - 不改 `am_dl` 的速度护栏阈值 / 重试 / 镜像源回退策略——属**手段**，且非根因（劣质加速器是**上游条件**；本次是"上游不稳时不得倒退"）。
  - 不动 `configure-k8s` 的**集群重置语义**（`mt_reset_k8s` 无条件执行 / provision 的破坏半径未表达）——**另一主题**（护栏一致性），另开 change。
  - 不动「观测视点」缺口（判定只测目标机回环）——**另一主题**，另开 change。
  - 不承担「恢复 101 监控」本身（属**环境收敛**，经 `and-machine-manage repair` 显式驱动）；但本次验收**必须**证明机器不倒退。
