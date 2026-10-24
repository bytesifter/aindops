# 升级证据报告：upgrade-buildkit-and-realign-gc-policy

- 执行窗口：2026-10-24 11:30 – 14:2x CST（目标机 101，ubuntu26-101）
- 执行者：AI（宿主会话，eager-engine worktree）经 ssh root@192.168.56.101
- 伴生报告：`judgment-report.md`（判据 + 时间线 + 根因）、`raw/`（原始输出与 payload 快照）

## 1. 结果总览

| 项 | 结果 |
|----|------|
| buildkit 版本 | v0.20.0 → **v0.33.1**（8c91502），经正源流水线（baseline.env v0.33.1 + prepare 缓存键 + configure 供给） |
| GC 策略 | keepDuration 移除；**显式 `--config=/etc/buildkit/buildkitd.toml`**；实测削峰 14.49GB → 9.32GB ≤ 上限 10GB |
| 构建级指标 | `--debugaddr=127.0.0.1:6060`（仅回环，ss 验证）+ Prometheus job `buildkitd`（up=1）+ 供给生成面板 `andops-buildkit`（6 panel，双跑恰 1 份） |
| 漏洞面 | GO-2026-4858 / 4859（fixed v0.28.1）、GO-2026-6255（fixed v0.31.1）→ **v0.33.1 三条全部不再命中** |
| frontend 回归 | myagent 真实 Dockerfile（49 行，ARG/FROM 插值 + uv sync）构建成功 215s，镜像推送 registry 并 crictl pull 入 containerd（278MB）；内置 frontend 1.14.0 → 1.27.1 |
| 缓存兼容 | 复用旧缓存（v0.33.1 读 v0.20 时代 store 正常；降级方向 v0.20.0 亦可读） |
| 供给幂等 | buildkit 供给 #3/#4 同源双跑：TOML md5 `e20dd8b5`、unit md5 `cccbbdb4` 双跑一致；面板恰 1 份；check 28 PASS / 0 FAIL |

## 2. 根因链（本 change 最重要的实证发现）

**原始异常（22.29GB 超限不回落、零 GC 日志）的完整因果链**：

```
unit 从未显式传 config（v0.20.0 与带外升级后的 v0.33.1 皆然）
  → /etc/buildkit/buildkitd.toml 是否被读取不可依赖
  → daemon 运行于【默认 GC 策略】（按磁盘 10% 空闲 ≈ 50GB 门槛）
  → 10GB 上限从未生效 → 22.29GB 自然增长、永不回收
```

**修正过程实证**：
1. 判据阶段：keepDuration 地板分析（A 成立）——在「配置若被加载」前提下成立；
2. 显式 2GB 写入触发：du 冲至 14.49GB 且 GC 依旧零动作 → 暴露配置未加载（keepDuration 已被带外移除仍不收敛，排除保护期解释）；
3. ExecStart 加 `--config-file` → **flag 不存在**（v0.33.1 无此 flag，见 §4 事故二）；
4. 改 `--config` → daemon 携配置启动，**启动即削峰 14.49 → 9.32GB**（≈ 上限 − 预留 0.5GB）→ 策略生效实证。

**对判据结论的修正**：keepDuration 地板（判据 A）是「配置被加载后仍会超标」的叠加层；真正根因是**配置加载链断裂**。两层已分别由「移除 keepDuration」与「显式 --config」闭合。

## 3. 实施事故留痕（均已修复）

| # | 事故 | 根因 | 处置 |
|---|------|------|------|
| 一 | 首次供给把 v0.33.1 **降级回 v0.20.0** | `from_cache` 变体容错 glob 版本盲（点/杠变体命中旧制品，`head -1` 取字典序更小者） | 修复为「仅同版本点/杠变体换算」（`${1/linux-${ARCH}/linux.${ARCH}}` 双向尝试，无 glob），复跑闭环 |
| 二 | `--config-file` flag 不存在 → daemon crash loop（Restart=always） | v0.33.1 无该 flag（正确名 `--config`；配置路径 env 化是 v0.34.0 #7144） | 改 `--config`，供给恢复；crash loop 期间约 3 分钟（14:03:06 起） |
| 三 | `--opt no-cache=true` 未生效（1s 全缓存命中） | buildctl 前端 opt 语法偏差 | 改用 2GB 显式写入触发 GC（更决定性） |

## 4. 执行窗口纪律（6.5）

全部重启 `buildkitd` 的动作前均确认空闲（`nerdctl -n buildkit ps` = 0 容器；histories 无近期构建）：

1. 12:04 供给重启 #1（发现 from_cache 降级事故前）
2. 12:1x 供给重启 #2（from_cache 修复后，v0.33.1 落回）
3. 14:03 crash loop（--config-file flag 错误，非计划内；持续 ~3 分钟后修复）
4. 14:1x 供给重启 #3（--config 修复后，配置首次生效）
5. 14:08 供给重启 #4 + #5（5.3 回滚演练：降级 v0.20.0 → 恢复 v0.33.1）

每次重启前空闲复核：0 在跑容器；无中断他人构建事件。

## 5. 分任务证据索引

| 任务 | 证据 |
|------|------|
| 1.1-1.3 判据 | judgment-report.md §一二（139/139 记录全在保护期；A 成立；B 不可判定） |
| 2.1-2.3 版本 | 判据报告 §三（A → v0.33.1 决策链）；prepare「已缓存跳过下载」；供给后版本 v0.33.1 |
| 3.1-3.2 策略 | TOML 无 keepDuration；启动无 panic；削峰 14.49 → 9.32 ≤ 10GB（根因链见 §2） |
| 3.3-3.4 标准/判定 | machine-standards §4.6 重校条；check 新两项（指标端点 PASS / GC 收敛 PASS）；check 28 PASS / 0 FAIL |
| 4.1-4.5 指标 | unit debugaddr 仅回环（ss）；instrument 三类实测（构建后 14 行）；job up=1；面板 andops-buildkit 6 panel 双跑 1 份；§4.4 classic buckets 决策（target `__scrape_native_histograms__=false` 实测；idle P95=NaN 为零速率正确语义）；§4.13 标准 |
| 5.1-5.3 风险 | frontend 回归 215s 成功 + 推送 + crictl pull；缓存复用（判据报告 §五）；回滚演练双向可读（§本报告上方记录） |
| 6.1-6.5 集成 | 漏洞三条消解（fixed v0.28.1/v0.28.1/v0.31.1）；幂等双跑指纹一致；副本同步 0 不一致 + 契约守卫 0 命中；单测 11/14（3 项 PRISTINE 对照同败，存量非本 change 引入）；窗口纪律如上 §4 |

## 6. 遗留与建议（不在本 change 范围）

1. **存量单测红**：`invariants` / `observe-readonly` / `provision-dag` 在 HEAD 与本 change 下同败（staging/环境态），建议单独排查。
2. **unit 的 ExecStart 模板与历史偏差**：供给 #1 前的 unit 与 #3 后内容不同（--config 新增）——属本 change 预期变更，非漂移。
3. `CACHE_DIR` 中 v0.20.0 tarball（82MB）残留——按 design 属「只增不清」，归既有回收档。
4. Prometheus 抓取 buildkitd 的 native histogram 支持（`__scrape_native_histograms__=false`）：如未来需要原生直绘，需评估开启 protobuf 协商——当前 classic buckets 路径已满足面板需求。
