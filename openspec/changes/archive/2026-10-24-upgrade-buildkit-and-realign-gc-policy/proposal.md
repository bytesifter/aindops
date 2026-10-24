# Proposal

## Why

目标机的构建组件被钉在 **`buildkit v0.20.0`**（`scripts/lib/baseline.env`，2025-02-19 发布），而上游稳定版为 **v0.34.0**（2026-10-07）——落后 **14 个 minor / 约 20 个月**。这个落差恰好落在三件与本次机器域工作直接相关的事上：

1. **构建级指标不可得**：`buildkit.builds` / `buildkit.builds.steps` / `buildkit.build.duration` 三个原生 OTel instrument 于 #6736（2026-06）合入；`v0.20.0` 上 `--debugaddr` 的 `/metrics` **只有进程 / API 指标**。于是"构建成功率 / 耗时 / cache 命中比例"无从观测，构建级面板也就无从谈起。
2. **缓存记录「在用」泄漏**：`v0.34.0` 修复 *"Fix issue where some cache records could remain in use after build completion with an error"*（#7223）。buildkit 的 GC **不回收「正在使用中」的记录**——若记录被永久留在"在用"态，缓存占用会**突破上限且不回落**。现场证据（`101`）：`buildctl du` 报 `Total: 22.29GB`，配置上限为 `10GB`，且 buildkitd 日志**无任何 GC 记录**——形态吻合。**这是假设，尚未验证**。
3. **已知漏洞**：上游 vuln DB 将 `v0.20.0` 标注为**受影响**——GO-2026-4858（恶意 frontend 造成 storage root 外文件逃逸）、GO-2026-4859（Git URL 子目录越权访问受限文件）、GO-2026-6255（自定义 frontend 绕过 Seccomp / AppArmor）。该机器**被多项目共享、构建他人推送的 Dockerfile**，暴露面不可忽略。

即：**升级有独立于监控的正当理由（安全 + 时效）**；而"GC 超标是否由此修复"是一条**待判定假设**——[禁止] 把升级当作未经证实的修复手段。同时，**GC 策略配置的正确性本身依赖组件版本**（上游 `v0.34.0` 另修 "Avoid panic from misconfigured GC policy"，#7209），故策略与版本**不能分期独立完成**。

## What Changes

- **判据先行**：以只读证据分辨两条假设——**(A)** `keepDuration(336h)` 保护期架空了用量上限（策略配置问题）；**(B)** 缓存记录"在用"泄漏（版本缺陷）。判据 [禁止] 以打断在跑构建为代价。
- **构建组件版本演进**：依判据结论选定目标版本并推进 `baseline.env`。判据指向 (B) 时须取到含 #7223 的版本；指向 (A) 时可取较保守的受支持版本（降低跃迁风险）。
- **GC 策略重校**：策略在**目标版本**上重校并**证明收敛**（就绪判定可判）；[禁止] 在旧版本上"先调对、再升版本"。
- **构建级指标与拉取**：开放 `buildkitd --debugaddr`、加入 Prometheus job、供**构建级面板**（3 个原生 instrument）。面板由**供给生成**（配置即代码），[禁止] 引入外置面板资产。
- **风险处置与验收**：内置 Dockerfile frontend 跨版本跃迁（`1.14.0` → 目标版本）的行为回归；`/var/lib/buildkit` 缓存格式兼容性**实测**；回滚口径（版本可退，**缓存不一定可退**）与执行窗口（避免打断在跑构建）。

**非目标（Non-goals）**：

- 不改监控栈的解耦 / unit 级归因 / 算力上限（归 `extend-machine-observability-and-cpu-cap`）。
- 不改回收面 / 执行面 / 应用域边界。
- 不引入第三方构建指标 exporter（`buildkit-metrics-agent` 等）——其面板绑定**自有指标名**，与原生 instrument 不兼容；仅在其确有必要时重新评估。
- 不做多平台 / rootless / 其他与本次无关的构建能力扩展。

## Capabilities

### New Capabilities

无。

### Modified Capabilities

无。本次是**机器声明面的版本值 + 供给实现 + 存量策略重校准**，不改变采用声明的范围枚举，也不引入新的行为类别（构建级指标仍属供给枚举内的 `监控` / `buildkit` 内容）。按 `openspec/specs/and-machine-manage/spec.md` 的 `Scenario: 行为标准变更不同步 spec`，本变更 SHALL NOT 产生 spec delta；`.openspec.yaml` 声明 `skip_specs: true`。

## Impact

**改动面（源仓库 `skills/`，须同步部署副本 `.opencode/`）**

| 文件 | 改动 |
|------|------|
| `skills/and-machine-manage/scripts/lib/baseline.env` | buildkit 版本推进（目标版本依判据选定） |
| `skills/and-machine-manage/scripts/provision/prepare-buildkit.sh` | 新版本制品获取（缓存键含版本，旧 tarball 不自动清） |
| `skills/and-machine-manage/scripts/provision/configure-buildkit.sh` | 开放 `debugAddress`；GC 策略按**目标版本语义**重写（含 `keepDuration` 与用量上限的关系） |
| `skills/and-machine-manage/scripts/provision/configure-monitor.sh` | 增 `buildkitd` job + **构建级面板** |
| `skills/and-machine-manage/scripts/checks/check.sh` | 增只读判定项：建构组件指标端点可达、**GC 策略已收敛** |
| `skills/and-machine-manage/references/machine-standards.md` | §4.6 补「策略正确性随组件版本重校」；§4.x 补构建级观测 |
| `skills/and-machine-manage/tests/` | 供给 DAG / 策略用例 |
| `.opencode/skills/and-machine-manage/**` | 部署副本同步（`check_skill_copy_sync.sh` / `check_skill_copy_sync.py` 守护） |
| `dev-notes/test-reports/upgrade-buildkit-and-realign-gc-policy/` | 判据结论、升级与收敛证据 |

**不改**：CLI（`cli/`）、`openspec/specs/**`、其他 skill、`nodes/` 规范体系。

**风险**：

- **内置 Dockerfile frontend 跃迁**（`1.14.0` → 目标版本）：解析 / 校验行为可能变——须以真实 Dockerfile 回归。**这是本变更的主要风险**，不在 buildkit 本体。
- **`/var/lib/buildkit` 缓存格式兼容性**：跨 14 个 minor 可能要求重建 → 缓存作废、首次构建变慢；且**回滚不完整**（退回旧版本不一定能取回旧缓存）。须实测并写入验收。
- **目标版本越新风险越高**：#7223 只落在 `v0.34.0`。判据结论直接决定是否需要吃这个风险。
- **升级窗口**：`buildkitd` 重启会打断在跑构建；机器被多项目共享，[必须] 在空闲窗口执行。
- `CACHE_DIR` 内旧版本 tarball 残留（prepare 段"只增不清"）。
