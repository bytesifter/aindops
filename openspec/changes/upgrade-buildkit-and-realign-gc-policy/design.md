# Design

> 动机见 `proposal.md`；行为正文的唯一权威是 `skills/and-machine-manage/references/machine-standards.md`，本文件只记录**技术取舍**。

## Context

见 `proposal.md`。塑造本设计的现状与约束：

- **版本面**：`scripts/lib/baseline.env` 钉 `buildkit v0.20.0`（2025-02-19）；上游稳定版 `v0.34.0`（2026-10-07）。
- **供给面**（`configure-buildkit.sh`）：systemd unit（`--oci-worker --addr --allow-insecure-entitlement…`，**无 `debugAddress`**）+ `buildkitd.toml`（`[[worker.oci.gcpolicy]]` `maxUsedSpace=10GB` / `keepDuration=336h` / `reservedSpace=512MB`，加本机 registry plain HTTP）。
- **现场证据**（`101`）：`buildctl du` 报 `Total: 22.29GB`（上限 10GB），64 条记录，buildkitd 日志**无任何 GC 记录**。
- **上游事实（已核实）**：buildkitd 用**一个** OTel `MeterProvider` 同时驱动 `--debugaddr` 的 `/metrics`（pull）与 OTLP（push）；原生构建级 instrument 为 `buildkit.builds`（counter，`status` / `error_code`）、`buildkit.builds.steps`（counter，`kind`）、`buildkit.build.duration`（histogram，`status`），2026-06 由 #6736 合入；`#7223`（缓存记录"在用"泄漏）与 `#7209`（misconfigured GC policy 触发 panic）落在 `v0.34.0`；上游 vuln DB 将 `v0.20.0` 标为**受影响**（GO-2026-4858 / 4859 / 6255）。
- **推论**：`v0.20.0` 的 `--debugaddr` **只有进程 / API 指标** → 构建级面板的价值**依赖版本**，故与版本演进同属一个变更。

**约束**：就绪判定只读；供给幂等；策略值以机器声明面为准；版本值属机器基线清单（`baseline.env`，"Q2-不变"，由机器主人维护）。

## Goals / Non-Goals

**Goals**

- 用**只读证据**分辨"GC 为何不收敛"的两条假设，并据此选定目标版本。
- 让构建缓存**可收敛**，且**就绪面可判**。
- 让构建级指标（3 个原生 instrument）可观测。
- 消解 3 条已知漏洞的暴露面。

**Non-Goals**

- 不引入第三方构建指标 exporter。
- 不改监控栈其余部分（解耦 / unit 级归因 / 算力上限归 change-1）。
- 不做 rootless / 多平台 / 其他构建能力扩展。

## Decisions

### D1 · 判据优先于动作，且必须**非侵入**

**选择**：以 `buildctl du -v` 的**逐条可回收标记**为主判据——只读、当场可判；`buildkitd` 启动时刻与最近构建时间戳为辅助证据。

**替代**：`systemctl restart buildkitd` 后观察空间是否回落（in-use 是**进程内状态**，重启即清）——**侵入**：机器被多项目共享，可能正有在跑构建。

**理由**：判据结论同时决定 **(a)** 升级是否为修复手段、(b) 目标版本（见 D2）。把它放在动作之前，可避免"升完再猜"。重启仅在**非侵入判据无法定论**且**机器空闲**时才作为后备手段。

### D2 · 目标版本由判据分支决定

**选择**：

| 判据结论 | 目标版本 |
|---|---|
| **B** 缓存记录"在用"泄漏 | [必须] 含 `#7223`（即 `v0.34.0`），接受"最新版"风险 |
| **A** `keepDuration` 保护期架空上限 | 取**受支持但非最新**的版本，降低跃迁风险 |

**替代**：无条件升到最新——把两条假设的风险并成一条，失败时无法归因。

**理由**：风险必须与证据对应；`#7223` 只落在最新线，只有假设 B 成立才值得吃这个风险。

### D3 · GC 策略随版本重校，[禁止]「先调后升」

**选择**：策略在**目标版本**上重写，并由就绪判定断言其**已收敛**；[禁止] 先在 `v0.20.0` 上调整 `keepDuration` / 上限再谈升级。

**理由**：上游 `v0.34.0` 修 "misconfigured GC policy" 触发的 panic（#7209）——策略**语义随版本演进**，跨版本自由调值不可验证。

**收敛判据**：供给后 `buildctl du` 的 Total 在**一个 GC 周期内**回落至 ≤ 上限。

**实施期补充（实证涌现，2026-10-24）**：策略重校的前提是**策略文件被 daemon 读取**——现场发现 unit 的 ExecStart 从未显式传 config（v0.20.0 与初版 v0.33.1 皆然），v0.33.1 又无 `--config-file` flag（正确名 `--config`），策略实际从未生效（默认策略按磁盘 10% 空闲 ≈50GB 门槛，永不触发——22.29GB 异常的完整根因）。故本决策落地为两件事：① 移除 keepDuration（判据 A 的叠加层）；② **ExecStart 显式 `--config=/etc/buildkit/buildkitd.toml`**（加载链修复）。收敛实测：显式加载后启动即削峰 14.49GB → 9.32GB ≤ 上限。

### D4 · 构建级指标走**原生** `--debugaddr`，不引入第三方 exporter

**选择**：开放 `debugAddress` + Prometheus job；面板由供给生成（配置即代码）。

**替代**：`BuilderHub/buildkit-metrics-agent`——其面板查询其**自有指标名**（`buildkit_builds_succeeded_total` / `buildkit_cache_size_bytes` / `buildkit_workers_total`…），与原生 instrument（`buildkit_builds_total{status,error_code}` / `buildkit_builds_steps_total{kind}` / `buildkit_build_duration_seconds{status}`）**名字与标签均不兼容**；且需额外常驻进程。

**理由**：原生指标存在之后，第三方 exporter 的边际价值转为负（多一个组件 + 指标名冲突）。

**待实测**：`buildkit.build.duration` 导出为 **Prometheus native histogram**，上游明确"requires a scraper that negotiates the Prometheus protobuf format"。本机 Prometheus 3.14 是否需 `--enable-feature=native-histograms`、Grafana 是否可绘——**实测**；若不成立，降级为只绘计数类（`builds` / `steps`）。

### D5 · 缓存格式兼容性作为**一等风险**处理

**选择**：升级前记录缓存基线（`buildctl du`）；升级后若 `/var/lib/buildkit` 格式不兼容（组件拒绝启动 / 自建新缓存），按"重建"处置，并在验收中显式记录**回滚不完整**。

**理由**：跨 14 个 minor 的缓存复用是**未验证前提**；把它当作"顺手就有"会使验收口径失真。

### D6 · 执行窗口与回滚口径

**选择**：升级 / 重启 [必须] 在**空闲窗口**执行；回滚 = `baseline.env` 退回 + 重跑供给，并声明**缓存可能不可回退**。

**理由**：打断他人正在跑的构建，代价由他人承担。

## Risks / Trade-offs

| 风险 | 缓解 |
|------|------|
| 内置 Dockerfile frontend `1.14.0` → 目标版本，解析 / 校验行为变化 | 以真实 Dockerfile 回归（构建成功 + 镜像可部署）。**主要风险在此，不在 buildkit 本体** |
| `/var/lib/buildkit` 格式不兼容 → 缓存作废、首次构建变慢 | 升级前记基线；接受重建并写入验收；显式声明"回滚不完整" |
| 最新版（`v0.34.0`）风险最高 | 仅当判据指向 B 时才必须取它（D2） |
| native histogram 链路不可用 | 降级为只绘计数类指标（D4） |
| 升级打断在跑构建 | 空闲窗口执行（D6） |
| `CACHE_DIR` 内旧版本 tarball 残留 | 显式记录；必要时经既有回收档处理（不在本轮自动清理） |

## Migration Plan

1. **判据**（只读）→ 记录结论，定目标版本。
2. 记**基线**：当前版本、`buildctl du`、`/var/lib/buildkit` 规模。
3. 推进 `baseline.env` 版本 → 重跑 `prepare`（取新制品）→ `configure`（重写 unit / `buildkitd.toml` / job）。
4. **验收**：构建成功且镜像可部署；`buildctl du` 在上限内；`--debugaddr` 指标可见；漏洞面消解。
5. **回滚**：退版本 + 重跑供给；缓存按 D5 处置。

## Open Questions

- **判据结论（A / B）**——由 task 0 产出，直接决定目标版本（D2）。
- native histogram 与 Prometheus 3.14 / Grafana 的兼容性——实现期实测，已有降级路径（D4）。
