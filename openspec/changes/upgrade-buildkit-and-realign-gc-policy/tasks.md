# Tasks

> 执行机 POSIX shell 取 `.opencode/exec-env.local.env` 的 `POSIX_SHELL`（本机为 Git Bash）；下述命令以 `$SH` 代指。
> 单元测试约定：`tests/*.test.sh` 自包含、失败=0 方为通过。
> 目标机为 `101`（被多项目共享）：**所有需重启 `buildkitd` 的动作 [必须] 在空闲窗口执行**。
> 建议在 `extend-machine-observability-and-cpu-cap` 之后执行——本变更的验收依赖其提供的 unit 级归因与容量视图（见该 change 的 proposal）。
> 证据落点：`dev-notes/test-reports/upgrade-buildkit-and-realign-gc-policy/`。

## 1. 判据（只读）

- [ ] 1.1 以 `buildctl du -v` 的**逐条可回收标记**判定假设：**A** = 记录标可回收却不被清理（`keepDuration` 保护期架空上限）；**B** = 大量记录标**不可回收 / 在用**（`#7223` 的在用泄漏）。验证：产出明确结论（A / B / 无法定论）并落报告，附原始输出片段。
- [ ] 1.2 采集辅助证据：`systemctl show buildkitd -p ActiveEnterTimestamp` 与 `buildctl debug histories` 中最近构建的时刻。验证：两者时刻记入报告（用于判断"重启后是否仍不回落"）。
- [ ] 1.3 仅在 1.1 无法定论**且确认机器空闲**时，按 D1 后备手段执行：重启 `buildkitd` 后观察 `buildctl du` 是否回落（in-use 为进程内状态）。验证：回落与否记入报告；执行前 [必须] 确认无在跑构建（`buildctl debug workers` / `nerdctl -n buildkit ps`），否则不得执行。

## 2. 目标版本选定与版本推进

- [ ] 2.1 依 D2 由判据结论选定目标版本：指向 **B** → [必须] 含 `#7223`（`v0.34.0` 线）；指向 **A** → 取受支持但非最新版本。验证：报告的结论段写明"假设 → 目标版本 → 理由"的对应关系。
- [ ] 2.2 升级前记录基线三项：当前 `buildkitd --version`、`buildctl du` 的 Total、`/var/lib/buildkit` 规模。验证：三项数值落报告（作为 3.2 / 5.2 的对照）。
- [ ] 2.3 推进 `skills/and-machine-manage/scripts/lib/baseline.env` 的 buildkit 版本，并重跑 `prepare-buildkit`（缓存键含版本）。验证：新版本制品落入 `CACHE_DIR`；升级后 `buildkitd --version` 为目标版本；`$SH -n skills/and-machine-manage/scripts/provision/prepare-buildkit.sh` 通过。

## 3. GC 策略重校（随版本）

- [ ] 3.1 在 `scripts/provision/configure-buildkit.sh` 按**目标版本语义**重写 `[[worker.oci.gcpolicy]]`（用量上限与保留期之间的关系）。验证：`$SH -n` 通过；`buildkitd` 以新配置**成功启动**（无 panic——上游 `#7209` 的失败形态）。
- [ ] 3.2 **收敛判据**：供给后 `buildctl du` 的 Total 在**一个 GC 周期内**回落至 ≤ 上限。验证：报告记录"供给时刻 / 回落时刻 / 数值"三点；未回落即视为本任务未完成。
- [ ] 3.3 在 `references/machine-standards.md` §4.6 补「**策略正确性随组件版本重校**」（策略值不得脱离组件版本单独调对）。验证：该句可检索；`python skills/_shared/tests/check_no_loose_defaults.py` 退出 0。
- [ ] 3.4 在 `scripts/checks/check.sh` 增只读判定项：构建组件指标端点可达、**GC 策略已收敛**。验证：`check --json` 含新增项且对 `101` 为 PASS；`check` 段不产生任何写动作。

## 4. 构建级指标与拉取

- [ ] 4.1 在 `configure-buildkit.sh` 开放 `debugAddress`（[必须] 仅回环）。验证：`curl -s 127.0.0.1:<port>/metrics` 可读，且 `ss -ltn` 显示该端口不监听公网地址。
- [ ] 4.2 断言目标版本**确实产出**构建级 instrument。验证：`/metrics` 输出含构建计数 / 步数 / 时长三类指标（以实际导出名与命名规则 —— 点转下划线、counter 加 `_total`、附单位 —— 为准）；若目标版本不产出，须显式记录并据此调整 4.3 / 4.4。
- [ ] 4.3 在 `configure-monitor.sh` 增 `buildkitd` job 并生成**构建级面板**（固定 `uid` / `title`，幂等）。验证：`curl -s 127.0.0.1:9090/api/v1/targets` 中该 job 为 `up`；连续重跑两次后面板无重复且查询非空。
- [ ] 4.4 native histogram 实测与降级：确认 Prometheus 3.14 与 Grafana 对时长直方图的可绘性。验证：结论落报告；不可绘则降级为只绘计数类面板并写明理由（[禁止] 留一个空 panel）。
- [ ] 4.5 在 `references/machine-standards.md` §四 补**构建级观测**（三类 instrument 的语义与来源）。验证：该节可检索，且 instrument 名与上游 `docs/metrics.md` 一致。

## 5. 前端与缓存兼容性风险

- [ ] 5.1 **Dockerfile frontend 回归**：以项目真实 Dockerfile 执行构建。验证：构建成功、镜像推入本地 registry（`curl -s <REGISTRY>/v2/_catalog` 可见）并可被 k8s 拉取部署；报告记录 frontend 版本变化（`1.14.0` → 目标版本）。
- [ ] 5.2 `/var/lib/buildkit` 兼容性实测：观察升级后组件是复用旧缓存、拒绝启动、还是自建新缓存。验证：实际行为落报告；若需重建，明确记录"缓存作废 + 首次构建耗时影响"。
- [ ] 5.3 回滚演练：执行一次"退版本 + 重跑供给"。验证：回滚后 `buildkitd` 可运行、`buildctl du` 数值记录在案，且报告写明**缓存是否可回退**（预期：不完整）。

## 6. 集成复验（`101`）

- [ ] 6.1 漏洞面核对：查询上游 vuln DB 对**目标版本**的标注。验证：报告写明目标版本不再命中 GO-2026-4858 / 4859 / 6255；仍有命中项则写明影响与缓解。
- [ ] 6.2 供给幂等：连续两次供给后 unit 参数、`buildkitd.toml`、prometheus job 与面板内容一致。验证：两次 `check --json` 结果一致，关键文件二次 diff 为空。
- [ ] 6.3 部署副本同步：`.opencode/skills/and-machine-manage/**`。验证：`python skills/_shared/tests/check_skill_copy_sync.py` 通过。
- [ ] 6.4 全量单元测试一条命令跑完为绿。验证：`for f in skills/and-machine-manage/tests/*.test.sh; do "$SH" "$f" || exit 1; done` 退出码 0。
- [ ] 6.5 执行窗口纪律复核：所有重启 `buildkitd` 的动作均在空闲窗口执行并留痕。验证：报告含每处重启前的"无在跑构建"检查记录。

## Workflow follow-up

- 经 `and-feature-qualify` 收口为可准入分支（分档测试 + 证据落 `dev-notes/test-reports/`）。
- 经 `and-feature-admit` 按门禁并入 master 并归档本 change。
