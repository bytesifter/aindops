# Tasks

> 执行机 POSIX shell 取 `.opencode/exec-env.local.env` 的 `POSIX_SHELL`（本机为 Git Bash）；下述命令以 `$SH` 代指。
> 单元测试约定：`skills/and-machine-manage/tests/*.test.sh` 自包含、退出 0 方为通过。
> 目标机 `101` 为**共享机**（`OWNER_GATE=on`，同机租户 `mynewapi-master`）：凡涉及重跑供给/重启 containerd 的动作 [必须] 在机主窗口执行。
> 本轮取数时 101 的 ssh 曾连续三次超时（`uptime` 也不回）：开工前先确认可达；不可达时先查现场，[禁止] 以"上次是好的"代替实测。
> 基线一律是**下限**：`os_min` / `kernel_min` / `apparmor_min`，判据为「实测 >= 下限」，[禁止] 任何一处改回等值匹配（design D9）。
> 证据落点：`dev-notes/test-reports/pin-host-baseline-and-gate-provision/`。

## 1. 基线声明与共用断言清单

- [x] 1.1 `norms/agents-defaults.yaml` 的 `machine` 段增 `host_baseline:`（`os_family: ubuntu` / `os_min: "26.04"` / `kernel_min: "7.0.0"` / `apparmor_min: "5.0"`），键名自带「下限」语义，遵守本段"只进字面分量、不写派生表达式"的既有纪律。验证：YAML 可解析且四键取值正确；`python skills/_shared/tests/check_no_loose_defaults.py` 退出 0。
- [x] 1.2 新增 `skills/and-machine-manage/scripts/lib/host-baseline.env`（被 source、不执行动作、不取名 `baseline.env`——那是制品清单）：每条断言表达为「名称 | 远端只读探针 | 比较方式 | 期望键」四段，**期望值一律由注入键提供、文件内不带字面版本**（与 `baseline.env` / `version-defaults.test.sh` 的单一来源纪律同形）。验证：`bash -n` 通过；新增 `tests/host-baseline-manifest.test.sh` 断言清单非空、每条四段齐、文件内不含 `26.04`/`7.0.0`/`5.0` 字面量。
- [x] 1.3 新增 `skills/and-machine-manage/scripts/lib/version-compare.lib.sh`：`am_version_ge <实测> <下限>` 纯 awk 分段比较（数字段按数值、后缀段按字典序），[禁止] 依赖 `dpkg --compare-versions`（控制侧 Git Bash 无）与 `sort -V`（目标侧行为需另验）。验证：新增 `tests/version-compare.test.sh` 覆盖 `26.04>=26.04`、`26.10>=26.04`、`24.04>=26.04` 假、`7.0.0-42-generic>=7.0.0`、`6.8.0-142>=7.0.0` 假、`5.0.2>=5.0`、`4.0.1>=5.0` 假、空值即非零。
- [x] 1.4 `scripts/lib/common.sh`：`AM_MACHINE_ENV_KEYS` 增 `HOST_BASELINE_OS_FAMILY HOST_BASELINE_OS_MIN HOST_BASELINE_KERNEL_MIN HOST_BASELINE_APPARMOR_MIN`，四键进 `am_load_machine` 的 fail-fast 集（提示指向 `agents-defaults.yaml` 的 `machine.host_baseline`，与既有机器域键同形）；`am_pipe_payload` 的 lib 串接处增发 `version-compare.lib.sh`（目标侧监测脚本要用同一比较实现）。验证：`tests/machine-env-prefix.test.sh` 与 `tests/version-defaults.test.sh` 退出 0（用例含硬编码键集者同步补齐）；新增断言：`am_pipe_payload` 串接清单含新 lib。
- [x] 1.5 `references/machine-standards.md` 新增 **§4.15 宿主基线**：规定（四键 + **下限语义** + 门禁分级）、统一配置（CRI 与 nerdctl 两条覆盖面）、判定（静态 + 行为）、**为何放弃机器级 AppArmor、依据（101 的 reload 失败与修复后 `Backend successfully reloaded`）、回退条件（containerd 或 AppArmor 修复 stacking 行为后重新评估）**。验证：§4.15 可检索且四段齐；`python skills/_shared/tests/check_skill_contracts.py` 与 `python skills/_shared/tests/check_norms.py` 退出 0。
- [x] 1.6 `skills/and-machine-manage/SKILL.md` 命令面补一行：`provision` 退出码 `4` = 宿主基线低于下限（零写流量），门禁对全量硬拦、对 `--only` 仅告警。验证：该行可检索；`check_skill_contracts.py` 退出 0。

## 2. provision 入口门禁

- [x] 2.1 `lib/common.sh` 增 `AM_EXIT_BASELINE=4`（与 `AM_EXIT_HOLD=3` 并列、注释写明"零写流量"语义）与 `am_host_baseline_gate()`：只读执行 §1.2 清单的静态子集（os 家族与下限 / kernel 下限 / apparmor 下限 / arch），比较一律走 `am_version_ge`，逐项打印「期望下限 vs 实测」，全过返回 0。验证：新增 `tests/host-baseline-gate.test.sh`，用 stub `PATH` 注入假探针覆盖 PASS / FAIL 两态、边界等值（`26.04` 对 `26.04` 判 PASS）与"缺注入键 fail-fast"。
- [x] 2.2 `provision.sh` 在 `--plan` 分支**之后**、G7 机主闸门**之前**插入门禁调用（`--plan` 必须对不合规机器仍可打印拓扑序；门禁若晚于 G7，会先向机主出示一张注定被拒的确认单）。全量路径失败即 `am_record` + `am_emit` + `exit 4`，且该路径 [禁止] 发出任何写动作。验证：`tests/host-baseline-gate.test.sh` 断言调用顺序（门禁早于 `am_owner_gate`）与退出码；115 上 `--plan` 正常输出（见 7.5）。
- [x] 2.3 `--only` 分级：`AM_ONLY_SET=1` 时把偏离项记为 `WARN` 并继续执行，退出码不走 4。验证：单测（stub 探针 + `AM_ONLY_SET=1`）断言无 `exit 4`、且输出含偏离项与 `WARN` 记录。
- [x] 2.4 失败输出 [必须] 自带三条出路（升级基线 / 重建机器 / 走 `--only` 定向修复），使门禁本身承担决策记录职责。验证：单测断言输出含三条出路关键字；115 实跑输出（7.5）人工核对。
- [x] 2.5 `provision.sh` 头注释 `@exit` 补 `4 宿主基线低于下限（零写流量）`。验证：`head -14` 含该行。
- [x] 2.6 `references/machine-standards.md` §4.1 补一条不变量：「门禁 [必须] 在入口、[禁止] 做成能力单元——能力单元会被 `--only` 的选择集与 `pre` 闭包排除，门禁因此可被跳过」。验证：该句可检索；`check_skill_contracts.py` 退出 0。

## 3. 容器侧 AppArmor 统一收敛

- [x] 3.1 `provision/configure-runtime.sh` 在 `containerd config default > /etc/containerd/config.toml`（:133）之后，把 **CRI 段内**的 `disable_apparmor` 置 `true`（用 awk 限段替换，避免误伤其它段同名键——与 :168-174 的 `[metrics]` 段处理同形），随后 grep 断言取值，不符即 `die`。验证：101 重跑后 `sed -n '/io.containerd.grpc.v1.cri/,/^\[/p' /etc/containerd/config.toml | grep disable_apparmor` 为 `true`；`systemctl is-active containerd` = active。
- [x] 3.2 `configure-runtime.sh:271` 的 registry `nerdctl run` 增 `--security-opt apparmor=unconfined`（CRI 开关管不到 nerdctl 容器）。验证：重跑后 `cat /proc/$(nerdctl inspect -f '{{.State.Pid}}' registry)/attr/current` 不含受限 profile（形如 `nerdctl-default//&unconfined`）。
- [x] 3.3 `provision/configure-registry-ui.sh:49` 的 `nerdctl run` 同样增该参数。验证：同上，对 `registry-ui` 容器复验。
- [x] 3.4 新增 `tests/apparmor-unification.test.sh`：静态断言三处（config 生成处的置位逻辑、两处 `nerdctl run` 的 `--security-opt apparmor=unconfined`）均存在，且脚本中不出现 `disable_apparmor = false` 字面。验证：该测试退出 0。
- [x] 3.5 `references/machine-standards.md` §4.15 写明两条覆盖面的差异（CRI 覆盖全部 k8s 工作负载含租户；nerdctl 容器须逐处 `--security-opt`），并注明 **`appArmorProfile` 在 `disable_apparmor = true` 时是铭牌而非防线**。验证：该段可检索；`check_skill_contracts.py` 退出 0。

## 4. ingress 配置显式声明

- [x] 4.1 `provision/configure-k8s.sh:134-135` 的单键 `kubectl patch` 换为三键合并 patch：`hostNetwork: true` + `securityContext.appArmorProfile: Unconfined` + `dnsPolicy: ClusterFirstWithHostNet`；[必须] 用 `--patch-file`（inline JSON 在部分环境随机报 `invalid JSON patch`，已实测），暂存文件随 `STAGE_DIR` 一并清理。验证：101 重跑后 `kubectl -n ingress-nginx get deploy ingress-nginx-controller -o yaml` 三字段分别为 `true` / `Unconfined` / `ClusterFirstWithHostNet`。
- [x] 4.2 rollout 超时由静默降级改为失败：新增 `INGRESS_ROLLOUT_TIMEOUT`（默认 `600`，[必须] ≥ `terminationGracePeriodSeconds`(300) + 调度余量），超时即 `die`；注释写明"单副本 + hostNetwork ⇒ 同节点只能一个实例 ⇒ 更新呈 Recreate 语义 ⇒ 断服窗口≈优雅期"。验证：ingress 段内不再存在 `|| log` 形式的 rollout 吞错（`grep` 计数为 0）；101 重跑 rollout 成功。
- [x] 4.3 新增 `tests/ingress-config-declared.test.sh`：静态断言 patch 文件内容含三键、rollout 超时非静默、超时值 ≥ 300。验证：该测试退出 0。
- [x] 4.4 `references/machine-standards.md` §4.15 记录 ingress 五项显式面（hostNetwork / appArmorProfile / dnsPolicy / rollout 失败化 / 更新语义）与"**不接管整份上游清单**"的边界理由，并写明 L1→L2→L3 的判据梯度（对象存在 → 就绪且实际标签非受限 → 数据面通）。验证：该段可检索；`check_skill_contracts.py` 退出 0。

## 5. 系统版本监测能力单元

- [x] 5.1 `scripts/provision/capabilities.tsv` 增 `ensure-host-watch||configure-host-watch`（`pre` 空：监测只读宿主值，不依赖 runtime/registry/k8s；`risk` 空）。验证：`tests/provision-dag.test.sh` 与 `tests/capability-selection.test.sh` 退出 0；`provision --plan` 输出含该单元且拓扑序合法。
- [x] 5.2 新增 `scripts/provision/configure-host-watch.sh`（payload，`set -euo pipefail`）：取 `os-release` 的 `ID`/`VERSION_ID`、`uname -r`、`apparmor_parser --version`，用 `am_version_ge` 与四个注入键比出 `BASELINE_OK`，与上次状态文件比出 `DRIFT`/`DRIFT_FIELDS`；**原子写** `/var/lib/andops/host-baseline.state`（临时文件落 `.tmp/` 子目录后 `mv -f`，与 `configure-monitor.sh` 的 textfile 写法同形）；同写 `/var/lib/node_exporter/textfile/host_baseline.prom`（目录自建，[禁止] 依赖 `ensure-monitor` 是否跑过）；幂等：内容一致即跳过写入与 `daemon-reload`。验证：`bash -n` 通过；在 101 上手工跑两次，第二次无写动作（`systemctl show -p StateChangeTimestamp` 不变）；`apparmor_parser` 缺失时 `BASELINE_OK=0` 且 detail 写明"未安装"而非空值。
- [x] 5.3 两个 unit 文件由 5.2 生成：`host-baseline-watch.service`（`Type=oneshot`）+ `host-baseline-watch.timer`（`OnBootSec=2min` / `OnCalendar=hourly` / `Persistent=true` / `AccuracySec=1min`），并 `systemctl enable --now`。验证：`systemctl list-timers host-baseline-watch.timer` 有 NEXT；`systemctl is-enabled` = enabled。
- [x] 5.4 新增 `tests/host-watch.test.sh`：静态断言——unit 段含三项 timer 指令、状态文件为原子写、脚本内无字面版本、textfile 路径字符串与 `configure-monitor.sh` 中的一致（两处硬编码必须同值，防分叉）、脚本不 source `baseline.env`。验证：该测试退出 0。
- [x] 5.5 `references/machine-standards.md` 新增 **§4.16 系统版本漂移监测**：规定（三条探针 + 下限比较 + 快照字段）、调度（timer 三项 + 新鲜度 2 个周期）、判据分裂（合规项 vs 监测项、漂移只进 detail 与指标）、**为何独立于 `MONITOR`**、**监测面边界（不做包集合全量指纹，关闭条件见 design D11）**。验证：§4.16 可检索且四段齐；`check_skill_contracts.py` 退出 0。
- [x] 5.6 101 实装验证（机主窗口）：跑 `provision --only ensure-host-watch` 后，状态文件四字段可读、`CHECKED_AT` 在 1 小时内、`.prom` 有实际内容（[禁止] 只看 `is-active`）。验证：三项输出留存于证据目录。
  - 结果（2026-11-07）：门禁五项 OK（`ubuntu` / `amd64` / `26.04` / `7.0.0-42-generic` / `5.0.2`）；状态文件九字段可读（`OS_FAMILY=ubuntu` / `OS_VERSION=26.04` / `KERNEL=7.0.0-42-generic` / `APPARMOR=5.0.2` / `BASELINE_OK=1` / `DRIFT=0`）；`.prom` 三条指标有值且 `checked_at_timestamp_seconds` 与 `CHECKED_AT` 自洽；payload 自带的六项验证 + `check` 的 `系统版本监测` 均 PASS。证据：`raw/check-101-before.txt`、`raw/drill-restore-remote.txt`。
- [x] 5.7 停摆演练（101）：`systemctl stop host-baseline-watch.timer` 并把状态文件 `CHECKED_AT` 改为 3 小时前 → `check` 的 `系统版本监测` 预期 FAIL「监测停摆」；恢复 `start` 后再跑预期 PASS。验证：两次 `check` 输出留存；演练后确认 timer 已恢复 enabled+active。
  - 结果（2026-11-07）：`CHECKED_AT` 由 `22:12:15Z` 回填为 `19:12:15Z`（timer 已停）→ `check` 输出 `FAIL 系统版本监测（监测停摆（CHECKED_AT 距今 11054s > 7200s = 2 个周期；检查 host-baseline-watch.timer））`；`systemctl start` timer + 触发一次 service 后状态文件刷新 → `check` 输出 `PASS 系统版本监测（距今 6s（≤ 7200s））`；演练后 `timer enabled=enabled active=active`，状态文件正常重建、演练备份已清理。证据：`raw/check-101-stalled.txt`、`raw/check-101-after.txt`、`raw/drill-stop-remote.txt`、`raw/drill-restore-remote.txt`。

## 6. check 判定升级

- [x] 6.1 `checks/check.sh` 的 OS 判据由 `24\.04|26\.04` 收紧为**下限比较**（`ID=ubuntu` 且 `VERSION_ID >= HOST_BASELINE_OS_MIN`，比较走 `am_version_ge`；探针只回采原值，比较在控制侧做，[禁止] 在远端 probe 里复制一份比较逻辑）。验证：101 PASS；115 `OS版本` FAIL 且输出含期望下限与实测值；`26.04` 与 `26.10` 的桩样本均 PASS、`24.04` FAIL。
  - 结果（2026-11-07）：101 `PASS OS版本（实测 26.04（下限 26.04））`；`26.10` 桩 PASS、`24.04` 桩输出 `FAIL OS版本（实测 24.04，下限 26.04（低于要求））`（`tests/check-host-baseline.test.sh`）。
  - **口径变更（环境事实）**：115 已被机主侧升级到 `26.04`，其实跑结果同为 PASS（`raw/check-115.txt`），不再是天然负样本；负样本由上述 `24.04` 桩承担。原"115 FAIL"验证项作废并留痕，[禁止] 为凑负样本降级机器。
- [x] 6.2 新增 `内核基线`（`uname -r >= HOST_BASELINE_KERNEL_MIN`）与 `AppArmor`（`apparmor_parser --version >= HOST_BASELINE_APPARMOR_MIN`）两项，判据同为下限。验证：101 两项 PASS（`7.0.0-42` 与 `5.0.2`）；115 两项 FAIL；桩样本覆盖"等值即 PASS"与"低一位 FAIL"。
  - 结果（2026-11-07）：101 `PASS 内核基线（7.0.0-42-generic（下限 7.0.0））` / `PASS AppArmor（5.0.2（下限 5.0））`；桩覆盖 `26.04` 等值 PASS、`7.1.0-9` / `26.10` 更高 PASS、`6.8.0-142` + `4.0.1` 低一位 FAIL。
  - 同 6.1 的口径变更：115 升级后 `7.0.0-43-generic` / `5.0.2` 两项实跑 PASS（`raw/check-115.txt`），负样本由桩承担。
- [x] 6.3 新增 `系统版本监测` 项（读 `/var/lib/andops/host-baseline.state`，四分支）：文件缺失 → FAIL「未安装监测单元（`provision --only ensure-host-watch`）」；`CHECKED_AT` 超过 2 个周期 → FAIL「监测停摆」；状态文件与本次实测的 OS/kernel/apparmor 不一致 → FAIL「监测与实测不一致」（防监测脚本与 check 悄悄分叉）；`DRIFT=1` → PASS 且 detail 带 `DRIFT_FIELDS` 与前后值。验证：`tests/check-host-baseline.test.sh` 桩化状态文件覆盖四分支；101 实跑 PASS 且无漂移。
  - 结果（2026-11-07）：四分支各有实测或桩证据——缺文件＝115 实跑 `FAIL 系统版本监测（未安装监测单元（provision --only ensure-host-watch））`；停摆＝101 演练（11054s > 7200s）；分叉＝桩（状态 `24.04` vs 实测 `26.04`）；`DRIFT=1`＝桩（`PASS ... 漂移: KERNEL,APPARMOR`）；另有 `CHECKED_AT` 不可解析桩。101 复跑 `PASS 系统版本监测（距今 6s（≤ 7200s））`、`DRIFT=0`。`tests/check-host-baseline.test.sh` 40 项全绿。
- [x] 6.4 ingress **L2**：pods `Ready` 且 rollout 完成，并断言容器**实际生效**的 AppArmor 约束不是受限 profile（读 `/proc/1/attr/current` 或 `crictl inspect`，断言"非受限"而非断言某种具体机制——对 `disable_apparmor` 与 `appArmorProfile` 两种实现都成立）。验证：101 PASS；用受限标签的桩样本断言 FAIL 分支。
  - 结果（2026-11-07）：101 实跑 `PASS ingress-L2（pods 1/1、rollout 1/1/1、实际生效约束=unconfined）`；受限桩 `cri-containerd.apparmor.d` 判 FAIL、`?`/空集合 fail-closed、多容器任一受限判 FAIL。
  - **实现修正（现场踩坑）**：`crictl ps --name controller` 是**容器名** regex，实机会同时命中 `kube-controller-manager` 与 `calico-kube-controllers`，`head -n1` 会判到别的容器上（假红）。改为按 **pod 名 → `crictl pods -q --name` 取 pod id → `crictl ps -q --pod` 列该 pod 全部容器**；并同时识别两种约束字段形态（`apparmorProfile` 受限时=`cri-containerd.apparmor.d`、`apparmor_profile` 非受限时=`unconfined`），[禁止] 只认一种。
- [x] 6.5 ingress **L3**：取集群内首个 ingress 资源的 host，`curl -H 'Host: <host>'` 断言非 5xx；并扫描 ingress 日志断言 `Error reloading NGINX` 计数为 0；集群内无 ingress 资源时记 **SKIP**（不记 FAIL，避免空集群假红，且 SKIP 不计入就绪达标）。验证：101 PASS；桩样本覆盖 FAIL（500 / 命中错误日志）与 SKIP（无资源）两分支。
  - 结果（2026-11-07）：101 实跑 `PASS ingress-L3（mynewapi-master.192.168.56.101.nip.io 返回 200；日志无 Error reloading NGINX）`；桩覆盖 5xx FAIL、日志命中 FAIL、`000` 不可达 FAIL、无资源 SKIP（且 SKIP 不判红）；115 现场的 `SKIP ingress-L3（集群内无 ingress 资源（不判红））` 为真实 SKIP 样本。`tests/check-ingress-probe.test.sh` 35 项全绿。
- [x] 6.6 新增 `tests/check-ingress-probe.test.sh`：桩化 probe 输出验证三态判定逻辑，**不在共享机上制造故障**（不在 101 上把 patch 改回 `RuntimeDefault` 来"验收"探针）。验证：该测试退出 0。
- [x] 6.7 `references/machine-standards.md` §4.7（对外可达端点四闭合）补一句判据梯度实例：「`ingressclass` 对象存在（L1）在本次故障期间为绿、数据面为红，故 [禁止] 以 L1 单独作为对外可达的判定依据」。验证：该句可检索；`check_skill_contracts.py` 退出 0。

## 7. 集成验收与副本同步

- [x] 7.1 副本同步：`python skills/_shared/local_copy_sync.py`，随后 `python skills/_shared/tests/check_skill_copy_sync.py` 退出 0（否则运行期读的是旧契约）。
- [x] 7.2 `bash -n` 全部改动脚本，并跑 `skills/and-machine-manage/tests/*.test.sh` 全绿（含 §1/§2/§3/§4/§5/§6 新增用例）。验证：失败数 0。
- [x] 7.3 全量 `provision`（**目标机由 101 改为 115**，经人裁决 2026-11-07）：`ensure-k8s` 是 init 型幂等（`kubeadm reset` + 重建），全量供给必然抹掉该机集群内全部 ns/workload/PVC——101 有租户 `mynewapi-master`（newapi + cache + 1 个 Bound PVC），115 只有 ingress-nginx（1 Pending + 1 Terminating）与 local-path、无 PVC，且 `.opencode/machines/active` = 115。收敛后运行态与仓库一致（CRI `disable_apparmor = true`、ingress 三字段、两处 nerdctl 参数、`ensure-host-watch` 已装）。验证：随后 `check` 的宿主基线四项与 `系统版本监测`、ingress L1/L2/L3 全 PASS（`ingress-L3` 无 ingress 资源时按 SKIP 口径）；证据落 `dev-notes/test-reports/pin-host-baseline-and-gate-provision/`。**执行须过 G7 机主闸门两段式**（确认单 + `--owner-confirm <回执码>`）。
  - 结果（2026-11-07）：G7 两段式走完——首跑出确认单即 `exit 3` HOLD（零写流量，现场仅空壳 ns `andops-feature-fix-anchor-line-pairing`、2 个卡住的 ingress pod、local-path，无 Bound PVC），机主放行后携 `--owner-confirm og-d528f5be` 重跑，**rc=0**：17 个能力单元全 PASS（含 `ensure-k8s` / `ensure-host-watch` / `ensure-registry-ui` / `ensure-buildkit`），末段 `PASS 就绪判定（所有判定项通过）`，判定项 54 行 = **52 PASS + 2 SKIP + 0 FAIL**。SKIP 两项均非本变更缺陷：`ingress-L3（集群内无 ingress 资源（不判红））`（新建集群无 ingress 资源）与 `外部入口泛解析:advisory`（该机无外部 DNS，属基础设施结果）。运行态与仓库一致：CRI `disable_apparmor = true`、`/buildkit/cpu.max = 400000 100000`、`ensure-host-watch` 已装且 `系统版本监测（距今 1923s（≤ 7200s））` PASS。
  - **实施期暴露并修复三个存量缺陷**（真机才可见，均已补测试）：
    1. `configure-runtime.sh` 的 CRI 段 awk/sed 用行首锚定 `^\[`，而 `containerd config default` 输出的**嵌套子表带 2 空格缩进**（实测 v1.7.35：`  [plugins."io.containerd.grpc.v1.cri"]`）→ 一条都改不到，随后取值断言 `die`。修复：段头匹配容忍前导空白（awk 与取值断言各一处），并补「真实 awk 程序跑缩进 fixture」的功能桩断言。
    2. 同上脚本停运行时后**任何 `die` 都会把机器留在 containerd 已停**的状态（本次即如此，机器随后连 registry 都起不来）。修复：停之前备份配置 + 挂 `EXIT` 哨兵（未走到重启即还原配置并兜底 `enable --now containerd`），重启成功后解除哨兵并清备份。
    3. `configure-buildkit.sh` 的 quota 脚本只等 `/sys/fs/cgroup/buildkit`（executor 首次构建才按需 `mkdir`，守护进程启动后永远等不到，实测等满 20s）→ 修复为**主动 `mkdir -p`** 后写 `cpu.max`（`machine-standards.md` §4.11 同步补「根级目录必须主动创建」）。实测预建后构建成功、构建期子 cgroup 落在该目录下。
  - 另：首跑在 ingress rollout 期被 SSH 死连检测打断（`ServerAliveCountMax=2` → 10s 无响应即判死，rollout 恰好卡在 `kubectl wait`）；该次重跑以 `AM_SSH_OPTS` 把 `ServerAliveCountMax` 放到 12 通过。属取证侧参数，不改默认判死阈值。
  - 验证：`raw/g7-sheet-115.txt`（确认单）、`raw/provision-full-115.txt`（全量 rc=0）、`raw/probe-115-containerd-cri.txt`、`raw/probe-115-containerd-down.txt`、`raw/recover-115-containerd.txt`、`raw/probe-115-buildkit-cgroup-create.txt`。
- [x] 7.4 行为复验（**目标机 115**）：`crictl exec <cid> cat /proc/1/attr/current` 抽全部容器实际标签非受限；`dmesg` 中 `apparmor="DENIED" operation="signal"` 在 ≥10 分钟窗口内为 0；对 ingress 触发一次 reload（改 configmap 或 `rollout restart`）后日志出现 `Backend successfully reloaded` 且 `Error reloading NGINX` 计数为 0。验证：三项输出留存于证据目录。
  - 结果（2026-11-07）：三项全达成。
    1. **实际标签**：容器内 `cat` 对 distroless 镜像不可用（`crictl exec` 失败），改按**权威路径**取证——由容器 id 定位 `cri-containerd-<id>.scope`，读该 scope 的 `cgroup.procs` 首行得宿主 pid，再读 `/proc/<pid>/attr/current`（[禁止] 用 `crictl inspect` 的 `pid` 字段，那是 namespace pid = 1）。11 个运行中容器**逐个**为 `unconfined`，`非 unconfined = 0`；CRI 段 `disable_apparmor = true` 已写入，`ingress controller` 容器内取证对照同为 `unconfined`。
    2. **reload**：改 controller ConfigMap 的 `worker-processes`（空 → `2`），03:02:58.969 出现 `Configuration changes detected, backend reload required`、03:02:59.001 出现 `Backend successfully reloaded`；随后删除该键（03:03:24）再次 `Backend successfully reloaded`。两次均无 `Error reloading NGINX`（计数 0），取证用配置已还原。
    3. **dmesg 窗口**：10 分钟窗口（610s）内 `apparmor="DENIED" operation="signal"` = **0**、任何 `apparmor="DENIED"` = **0**；历史累计 313 条全部早于本次收敛（改配置前），非新增。
    4. 监测面：`host-baseline-watch.timer` = `enabled/active`，状态文件 `CHECKED_AT=2026-11-07T03:00:04Z`、四字段与实测自洽。
  - 验证：`raw/behavior-115-labels-authoritative.txt`、`raw/behavior-115.txt`、`raw/behavior-115-reload-precise.txt`、`raw/probe-115-labels-hostside.txt`。
- [x] 7.5 115 反向验证（**口径已调整**，2026-11-07）：原方案「全量 `provision` 预期 `exit 4` + 执行前后 `dpkg -l` / `systemctl list-units` 快照 diff 为空」在 115 上已不可执行——机主侧已把 115 升到基线（`26.04` / `7.0.0-43-generic` / `5.0.2`），全量供给在合规机上必然放行；真跑全量还会在共享机产生写流量（重启 containerd、重放清单），与"不重建/不升级机器"的边界冲突。改为**同一门禁函数在同一台真机上两态对比**：
  - 真实基线 → `rc=0`，五项全 OK、`deviations=0`；
  - 注入抬高下限（`OS_MIN=26.10` / `KERNEL_MIN=7.1.0` / `APPARMOR_MIN=5.1`）→ `rc=1`，逐项点名 `OS版本|26.10|26.04`、`内核基线|7.1.0|7.0.0-43-generic`、`AppArmor|5.1|5.0.2`；
  - 两次前后 `dpkg -l` 与 `systemctl list-units --type=service` 的 md5 快照完全一致 → **零写流量实证**；
  - `provision.sh` 把门禁 1 → `exit 4` 的接线由 `tests/host-baseline-gate.test.sh`（29 项）覆盖。
  - 另：`check --machine 115` 现状留存（四项基线全 PASS、`系统版本监测` 因未装单元而 FAIL＝fail-closed 生效、`测试runner镜像` / `ingress-L2` / 算力限额 / 执行器指标为 115 自身就绪缺口，[禁止] 记到本变更账上）。
  - 验证：`raw/gate-115.txt`、`raw/check-115.txt`、`raw/probe-115.txt`。
- [x] 7.6 债务登记：§4.15 写入「115 长期不合规（24.04 / 6.8.0 / AppArmor 4.0.1）+ 三条出路（升级基线 / 重建 / 长期仅 `--only`）+ 关闭条件（任一机器回到基线后该条目移出）」。验证：该条目可检索且含关闭条件。

## Workflow follow-up

- 归档前按 `./norms/AGENTS-test.md` 产出测试计划与测试报告，落 `dev-notes/test-plans/` 与 `dev-notes/test-reports/pin-host-baseline-and-gate-provision/`。
- 归档后执行 `and update` 在 master 主工作树再生正源副本（与 7.1 的本地镜像互补）。
