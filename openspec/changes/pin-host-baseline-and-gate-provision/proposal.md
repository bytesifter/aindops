# Proposal

## Why

2026-11-06，101 的 ingress-nginx 数据面中断 4 小时：宿主内核由 unattended-upgrade 从 `7.0.0-38` 升到 `7.0.0-42`（同一版本线，patch 级跳变），重启后 AppArmor 5.0.2 拒绝 ingress 容器内的进程间 SIGHUP，nginx reload 失败 → `/healthz` 500 → readiness 摘除 → 80/443 无服务；期间 `check` **全绿**，因为它只判 `ingressclass` 对象存在。

根因不在某一台机器，而在机器域缺四件东西，四者互为因果：

- **宿主基线没有声明**——`check.sh` 的 OS 判据接受 `24\.04|26\.04`（"两套都行"等于没规定），内核与 AppArmor 版本无人看守；
- **初始化没有门禁**——任何系统版本的机器都能被 `provision` 供给成"看起来就绪"的机器；
- **基线只在 t=0 判一次**——供给当天机器必然符合它被装成的样子，而事故发生在 t=+3d：`apt-daily-upgrade.timer` 每日 07:00 前后自跑（11-03 装 `7.0.0-42`、11-06 22:16 重启生效），仓库对 apt 策略零声明；机上 20 个 timer 无一项是本仓的判定，`check` 只在人或 AI 手动调用时运行；
- **配置正确性没有行为断言**——判定停在"对象存在"，不到"数据面通"。

继续按需修 101 只能消掉这一次的症状：任何人重跑 `provision` 都会把手工 patch 覆盖回 `RuntimeDefault`，故障原样复发。

## What Changes

- **宿主基线成为显式默认值，且是下限而非单值**：`norms/agents-defaults.yaml` 增 `machine.host_baseline`（`os_family: ubuntu` / `os_min: "26.04"` / `kernel_min: "7.0.0"` / `apparmor_min: "5.0"`）。判据是「**大于等于**即合规」。理由：等值判据会把每一次合规的 patch 升级判成不合规（101 从 `-38` 到 `-42` 无须改判据），并要求随每个点版本扩表，最终长成一张追不完的支持矩阵。
- **provision 入口新增宿主基线门禁**（纯静态、零写流量）：
  - 全量供给（不带 `--only`）低于下限 → **硬拦**，独立退出码与 `1`（执行失败）、`3`（机主 HOLD）并列；
  - `--only <单元>` 定向修复 → **软告警放行**（否则不合规机器既不能初始化也不能被救援 = 不可救援）；
  - 门禁不进 `capabilities.tsv`：能力单元会被 `--only` 排除，门禁必须无法被跳过。
- **新增「系统版本监测」能力单元** `ensure-host-watch`：
  - systemd timer（开机 2min 后 + 每小时，`Persistent=true`）把 `os-release` / `uname -r` / `apparmor_parser --version` 写成快照状态文件，并同步写 node_exporter textfile 指标；
  - **独立单元，不并入 `configure-monitor`**——`MONITOR=off` 会把 `ensure-monitor` 从计划里排除，版本监测不能随之消失；
  - 判据分裂：三项基线判定（`OS版本` / `内核基线` / `AppArmor`，低于对应下限 → FAIL）与 `系统版本监测`（状态文件缺失或过期 → FAIL）；**漂移只记不判红**（115 一直不合规不该每小时响一次，漂移要走指标而非判定项）。
- **统一容器侧 AppArmor 收敛（两处，各一行）**：
  - `configure-runtime.sh` 生成 `/etc/containerd/config.toml` 处置 CRI `disable_apparmor = true`（覆盖全机全部 k8s 工作负载，含同机租户）；
  - `configure-runtime.sh` 与 `configure-registry-ui.sh` 两处 `nerdctl run` 增 `--security-opt apparmor=unconfined`（覆盖 registry / registry-ui，CRI 开关管不到它们）。
- **ingress 配置显式化（中档：只接管影响可用性的五项，不 fork 上游清单）**：
  - `configure-k8s.sh` 的 patch 块由单一 `hostNetwork` 扩为 `hostNetwork` + `appArmorProfile: Unconfined` + `dnsPolicy: ClusterFirstWithHostNet`（现值 `ClusterFirst` 是 `hostNetwork: true` 之后未跟上的半套配置）；
  - rollout 超时不再静默降级为一句提示，改为失败（本次 6 分钟 Pending 无人知晓）；
  - 单副本 + `hostNetwork` + `terminationGracePeriodSeconds: 300` 的更新语义（每次 ingress 变更必然产生断服窗口，长度≈优雅期）写入脚本注释与本 change 的 design，不再作为"运气"观测。
- **check 补多项断言**：`OS版本` / `内核基线` / `AppArmor` 三项下限判定、`系统版本监测`（新鲜度与自洽）；ingress 由"对象存在"（L1）加"就绪且运行态未被 AppArmor 受限"（L2）与"数据面 HTTP 非 5xx + `Error reloading NGINX` 归零"（L3）；基线断言与 provision 门禁共用同一份断言清单。

**非目标**：不安装/升级操作系统；不做 `do-release-upgrade`；不重建或升级任何机器（含 115）；不为不合规机器开 per-host 例外；不接管整份 ingress-nginx 上游 manifest（避免承担上游跟进与三方合并）；不冻结内核包；**不做包集合全量指纹**（只监测基线三键，理由见 design D11）；**不做告警路由与值班**（本变更只把状态与指标落成可被判定的形状，告警通道不在范围）；不自动升级、不自动回滚。

## Capabilities

### New Capabilities

- 无。本仓 `openspec/` 按 `AGENTS.md` §六.9 仅作变更工作台、不设 specs 目录，行为标准随能力落在 `skills/and-machine-manage/references/`；故 `.openspec.yaml` 置 `skip_specs: true`。

### Modified Capabilities

- 无（同上；本次的规范增量落在 `references/machine-standards.md` 与 `norms/agents-defaults.yaml`，不产生 spec 目录）。

## Impact

- **脚本**：`provision.sh`（入口门禁 + 退出码 + `--only` 分级）、`capabilities.tsv`（新增 `ensure-host-watch`）、新增 `provision/configure-host-watch.sh`、`configure-runtime.sh`、`configure-registry-ui.sh`、`configure-k8s.sh`、`lib/common.sh`（基线键转发 + `am_pipe_payload` 增发新 lib）、新增 `lib/host-baseline.env`（断言清单，provision 与 check 共用）、新增 `lib/version-compare.lib.sh`（`am_version_ge`，控制侧与目标侧同一实现）、`checks/check.sh`。
- **规范/默认值**：`norms/agents-defaults.yaml`（`machine.host_baseline`）、`skills/and-machine-manage/references/machine-standards.md`（宿主基线与监测两节）。
- **机器**：101 变合规（其现值为 26.04 / 7.0.0-42 / AppArmor 5.0.2，无需改造；但需以新配置重跑供给把运行态收敛到仓库）；115 变唯一不合规机器——全量供给被拦、`check` 的 `系统版本合规` 长期红，登记为可见债务，不重建、不开例外；但 115 仍可经 `--only ensure-host-watch` 装上监测（硬拦不等于不能用它监控自己）。
  - **实施期事实更新（2026-11-07）**：115 已由机主侧升级到 `ubuntu 26.04` / `7.0.0-43-generic` / AppArmor `5.0.2`，四项基线全 PASS，债务按关闭条件移出（见 machine-standards.md §4.15 与 design D8 的环境事实更新）。本变更自身 [禁止] 认领该升级；负向路径证据改由桩测承担，115 不再是天然负样本。
- **兼容性（BREAKING）**：`provision` 在低于 26.04 的机器上拒绝全量供给；调用方若依赖"任意 Ubuntu 都能供给"的旧行为会中断，需改走 `--only` 或升级机器。高于 26.04 的机器（例如未来 28.04）会通过门禁——这是下限语义的已知代价，由行为断言与漂移监测兜底，见 design D9。
- **安全面**：机器级放弃 AppArmor 这一层（runAsNonRoot / capabilities drop ALL / seccomp `RuntimeDefault` / 内网专测 / 机主闸门仍在）。理由与回退条件写入 design，避免后来者把 `disable_apparmor = true` 当"配置错误"改回去。
