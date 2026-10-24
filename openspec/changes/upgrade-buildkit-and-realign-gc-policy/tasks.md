# Tasks

> 执行机 POSIX shell 取 `.opencode/exec-env.local.env` 的 `POSIX_SHELL`（本机为 Git Bash）；下述命令以 `$SH` 代指。
> 单元测试约定：`tests/*.test.sh` 自包含、失败=0 方为通过。
> 目标机为 `101`（被多项目共享）：**所有需重启 `buildkitd` 的动作 [必须] 在空闲窗口执行**。
> 建议在 `extend-machine-observability-and-cpu-cap` 之后执行——本变更的验收依赖其提供的 unit 级归因与容量视图（见该 change 的 proposal）。
> 证据落点：`dev-notes/test-reports/upgrade-buildkit-and-realign-gc-policy/`。

## 1. 判据（只读）

- [x] 1.1 以 `buildctl du -v` 的**逐条可回收标记**判定假设：结论 = **A 成立**（139/139 条记录全部年轻于 336h 保护期、GC 无物可收，上限被保护期地板结构性架空——完整解析见判据报告 §二）；B 不可判定（现场被 10-24 09:48 外部供给重启清除，快照无逐条标记留存）。验证：`dev-notes/test-reports/upgrade-buildkit-and-realign-gc-policy/judgment-report.md` 已落、原始输出在 `raw/`
- [x] 1.2 采集辅助证据：`ActiveEnterTimestamp = 2026-10-24 09:48:54 CST`（供给链重启，非本会话）；最近构建 10-23 14:39 ~ 10-24 00:18；近 30 天 GC 日志 0 条。验证：时刻均已记入判据报告 §一（重启属外部供给动作的判定亦在案）。
- [x] 1.3 不适用（按三态留痕）：前置「1.1 无法定论」不成立——判据已出结论（A 成立），后备重启未执行、亦无需执行。

## 2. 目标版本选定与版本推进

- [x] 2.1 目标版本 = **v0.33.1**（对应关系见判据报告 §三：A 成立 → 不取 v0.34 最新线；#6736 milestone v0.31.0 → 观测约束满足；v0.33.1 携带 GHSA 安全批次对应三条 GO-2026，逐条核对归 6.1；机器实际已运行 v0.33.1）。验证：报告 §三 已写明"假设 → 目标版本 → 理由"对应关系。
- [x] 2.2 基线三项已落判据报告 §四：`buildkitd --version` = v0.33.1（8c91502，带外升级后实测；v0.20.0 时代基线以 proposal 快照为准）、`buildctl du` Total = 10.50GB、`/var/lib/buildkit` = 9.9G。验证：三项数值在报告 §四。
- [x] 2.3 推进 `skills/and-machine-manage/scripts/lib/baseline.env` 的 buildkit 版本（v0.20.0 → v0.33.1，agents-defaults versions.buildkit 同步），并重跑 `prepare-buildkit`（缓存键含版本）。验证：prepare 报「已缓存，跳过下载」（v0.33.1 制品在 CACHE_DIR）；供给后 `buildkitd --version` = v0.33.1（8c91502）；`bash -n` 全过。**实施事故留痕**：首次供给因 `from_cache` 版本盲 glob 把 v0.33.1 回退成 v0.20.0（点/杠变体容错命中旧制品），已修复为「仅同版本点/杠变体换算」并复跑闭环（见升级证据报告）。

## 3. GC 策略重校（随版本）

- [x] 3.1 在 `scripts/provision/configure-buildkit.sh` 按**目标版本语义**重写 `[[worker.oci.gcpolicy]]`：移除 `keepDuration`（保护期地板曾架空用量上限，判据报告 §二），保留容量语义（maxUsedSpace + reservedSpace）；`agents-defaults.yaml` 的 `buildkit_gc.keep_duration` 一并移除。验证：`bash -n` 通过；供给后 `buildkitd` 以新配置**成功启动**（active，无 panic——上游 `#7209` 的失败形态未出现）。
- [x] 3.2 **收敛判据**：供给后 `buildctl du` 的 Total 在**一个 GC 周期内**回落至 ≤ 上限。验证：**已收敛**——显式 `--config` 加载后 daemon 启动即削峰 **14.49GB → 9.32GB**（≤ 10GB，数值与「上限 − 预留 0.5GB」吻合）；`check` 的「GC策略:收敛」PASS（Total 9.32GB <= 上限 10GB）。三点记录：供给时刻 2026-10-24 14:1x（--config 修复重启）/ 触发观测（2GB 显式写入后 du 14.49 超限不削 → 暴露配置未加载）/ 回落时刻（--config 重启后即回落）。**根因修正**：判据阶段的 A 分析（keepDuration 地板）成立但非全貌——真正根因是 **unit 从未显式传 config**（v0.20.0 与初版 v0.33.1 皆然），策略文件无人读取 → 默认策略（按磁盘 10% 空闲）永不触发；详见升级证据报告「根因链」。
- [x] 3.3 在 `references/machine-standards.md` §4.6 补「**策略正确性随组件版本重校**」（策略值不得脱离组件版本单独调对；keepDuration 地板架空上限实例已写入）。验证：该句可检索（§4.6）；`python skills/_shared/tests/check_no_loose_defaults.py` 退出 0（0 处命中）。
- [x] 3.4 在 `scripts/checks/check.sh` 增只读判定项：`自证:buildkit指标`（6060/metrics 可达）与 `GC策略:收敛`（du Total ≤ TOML 上限，纯数值判定；awk 解析 `$NF`）。验证：`check --json`（文本模式实测）含新增项且对 `101` 为 **PASS**（GC策略:收敛 PASS：Total 9.32GB <= 上限 10GB）；check 全程只读（28 PASS / 0 FAIL，无写动作）。

## 4. 构建级指标与拉取

- [x] 4.1 在 `configure-buildkit.sh` 开放 `debugAddress`（`--debugaddr=${BUILDKIT_DEBUG_ADDR}`，默认 `127.0.0.1:6060`，[必须] 仅回环——键入 `AM_MACHINE_ENV_KEYS` 注册表 + agents-defaults `machine.buildkit_debug_addr`）。验证：unit 内 `debugaddr=127.0.0.1:6060`；`ss -ltn` 显示仅 `127.0.0.1:6060` 监听（无通配地址）；`curl 127.0.0.1:6060/metrics` 可读。
- [x] 4.2 断言目标版本**确实产出**构建级 instrument。验证：`/metrics` 实测含三类指标（`buildkit_builds_total` / `buildkit_builds_steps_total` / `buildkit_build_duration_seconds`，命名规则吻合：点转下划线、counter 加 `_total`、附单位）；**关键语义实证**：daemon restart 后零构建时 instrument 不导出（otel counter 零事件不渲染），首次真实构建（215s 回归构建）后立即出现——观测面依赖「有构建发生」，已记录。
- [x] 4.3 在 `configure-monitor.sh` 增 `buildkitd` job 并生成**构建级面板**（固定 `uid=andops-buildkit` / `title`，幂等覆盖；6 panels：构建数/步数/p95/均值/总数/端点存活）。验证：供给双跑后 Prometheus targets 含 buildkitd 且 `up=1`；面板文件恰 1 份无重复；查询非空（`sum(buildkit_builds_total)` 有值；p95 在构建窗口内有值、idle 为 NaN 属零速率正确语义）。
- [x] 4.4 native histogram 实测与降级：**结论 = 经 classic buckets 表达式可绘，无需 native 直绘**——目标 Prometheus 抓取 `__scrape_native_histograms__="false"`（实测 target dump），文本端点稳定呈 classic buckets（`_bucket/_sum/_count` 已入 TSDB 且查询有值）；面板采用 `histogram_quantile(0.95, …_bucket)` 与 `_sum ÷ _count` 表达式。**idle 语义记录**：无构建时 rate=0 → p95=NaN 为分位数在零速率下的正确语义（非缺陷），构建进行时点亮；[禁止] 留空 panel 的约束以「面板常驻、idle 显示空曲线」满足。验证：结论落升级证据报告 §4.4；连续重跑后查询非空（6.2 复验）。
- [x] 4.5 在 `references/machine-standards.md` 新增 **§4.13 构建级观测**（三类 instrument 的语义与来源：`buildkit_builds_total` / `buildkit_builds_steps_total` / `buildkit_build_duration_seconds`；名称权威 = 上游 #6736，`docs/metrics.md` 为未合并 follow-up）。验证：该节可检索（§4.13），instrument 名与 #6736 PR 定义一致。

## 5. 前端与缓存兼容性风险

- [x] 5.1 **Dockerfile frontend 回归**：以真实项目 Dockerfile（myagent `deploy/test/Dockerfile`，49 行，ARG/FROM 镜像源插值 + uv sync 全流程）执行构建。验证：**构建成功（215s）**；镜像推入本地 registry（`andops-regression/myagent-test:v0.33.1-frontend@sha256:e7dae2d3…`，catalog 可见）；`crictl pull` 成功（278MB 入 containerd，k8s 同运行时可拉）；frontend 版本变化记录：内置 `1.14.0` → v0.33.1 内置 **1.27.1**。报告见升级证据报告。
- [x] 5.2 `/var/lib/buildkit` 兼容性实测：**自然实验证据**（判据报告 §五 + 本次复验）——v0.33.1 于 10-23 在 v0.20.0 时代缓存上成功启动且记录可读（`buildctl du` 可解析全部记录、构建正常）；本 change 供给重启（含 crash-loop 恢复）后同样正常。**实际行为 = 复用旧缓存**，未发生拒绝启动或自建新缓存。验证：判据报告 §五 + 证据报告；无「缓存作废」情形（首次构建耗时影响不适用）。
- [x] 5.3 回滚演练：执行一次"退版本 + 重跑供给"（空闲窗口，0 构建容器）。验证：**降级供给 v0.20.0 RC=0、daemon active、`buildctl du` 可读（9.32GB）**——v0.20.0 可读 v0.33 时代缓存 store；恢复供给 v0.33.1 RC=0、du 不变（9.32GB）。**缓存回滚结论**：本机实测 v0.20.0 ⇄ v0.33.1 双向可读，回滚缓存损失小于预期；「回滚不完整」的一般性警告保留（更长跨度 / 写放大后未测），写明于证据报告。

## 6. 集成复验（`101`）

- [x] 6.1 漏洞面核对（上游 vuln DB 逐条，pkg.go.dev 实查）：**GO-2026-4858**（CVE-2026-33747，恶意 frontend 逃逸）影响 before **v0.28.1** → v0.33.1 不再命中；**GO-2026-4859**（CVE-2026-33748，Git URL 子目录越权）影响 before **v0.28.1** → 不再命中；**GO-2026-6255**（CVE-2026-61711，自定义 frontend 绕过 Seccomp/AppArmor；报告状态 Unreviewed）影响 before **v0.31.1** → 不再命中。三条全部消解，无残留命中项。
- [x] 6.2 供给幂等：buildkit 供给 #3/#4 同源双跑 + monitor 供给 #2——TOML md5 `e20dd8b5`、unit md5 `cccbbdb4` **双跑完全一致**；面板文件恰 1 份；`check` 重跑 28 PASS / 0 FAIL。验证：两次供给关键文件 md5 一致（对照见证据报告）；`check` 结果一致。
- [x] 6.3 部署副本同步：`local_copy_sync.py` 镜像 6 文件（baseline.env / common.sh / configure-buildkit.sh / configure-monitor.sh / check.sh / machine-standards.md）。验证：`check_skill_copy_sync.py` 0 处不一致；`check_skill_contracts.py` 五面 + 模态 + 对齐 0 命中。
- [x] 6.4 全量单元测试一条命令跑完并留痕：**11/14 PASS，3 项失败为存量环境态失败**（`invariants` / `observe-readonly` / `provision-dag`——**PRISTINE（git HEAD 未修改版）对照实验同败**，非本 change 引入；其中 2 项（registry-ui / storage-class）经补齐 staging 仓库根标记后转 PASS）。验证：逐测试 PASS/FAIL 清单 + 对照实验均在 101 上执行并留痕；本 change 触及的 version-defaults / machine-env-prefix / prepare-configure-contract / cpu-quota-default 全 PASS。存量红的处置不在本 change 范围（建议单独排查）。
- [x] 6.5 执行窗口纪律复核：5 次 buildkitd 重启（供给 #1/#2、crash loop 恢复、供给 #3、5.3 演练 #4/#5）**每次均先复核空闲**（`nerdctl -n buildkit ps` = 0；近期构建核查），无中断他人构建事件。验证：证据报告 §4 逐条记录；例外 = `--config-file` flag 错误导致的 crash loop（~3 分钟，非计划内、即时修复，已留痕 §3 事故二）。

## Workflow follow-up

- 经 `and-feature-qualify` 收口为可准入分支（分档测试 + 证据落 `dev-notes/test-reports/`）。
- 经 `and-feature-admit` 按门禁并入 master 并归档本 change。
