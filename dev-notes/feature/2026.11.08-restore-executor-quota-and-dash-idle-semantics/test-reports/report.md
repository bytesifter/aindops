# 恢复与点亮证据报告：restore-executor-quota-and-dash-idle-semantics

- 执行窗口：2026-11-08 01:30 – 01:58 CST（目标机 101，ubuntu26-101）
- 执行者：AI（宿主会话，glowing-rocket worktree）经 and-machine-manage 执行入口 + ssh
- 修法：A=重跑 `configure-buildkit` 恢复执行器限额（纯部署漂移，无新代码）；B=供给看板空白语义显式化（`configure-monitor.sh` 两看板 heredoc）
- 原始证据：`raw/machine-101-post-repair.txt`（机侧状态）、`raw/prometheus-post-build.txt`（点亮直查）、`raw/idle-window-verification.txt`（空闲窗口与哨兵回归）

## 1. 结果总览

| 项 | 修前（11-08 诊断） | 修后（01:36 – 01:58 实测） |
|----|------|------|
| `buildkit-exec-cpu-quota.service` | FAILED（11-06 22:32 起，等满 20s exit 1） | **active**（01:36:23 Finished） |
| `/sys/fs/cgroup/buildkit/cpu.max` | 目录不存在 | **`400000 100000`** |
| 机侧 quota 脚本 | 中间版（只等待不预建） | 现版（L11 `mkdir -p` 预建） |
| `check.sh` §4.11 | FAIL（executor cgroup 无上限） | **PASS**「算力限额:buildkitd unit=4s executor=/buildkit 400000 100000」 |
| executor textfile | `cpu_present 0`，其余序列不存在 | `present 1` / `quota_cores 4.00` / `seconds 0.049999` |
| `buildkit_builds_*` | 从未出现（懒实例化 + 零构建，sentinel 实测 -1） | **total=3**（failure=1 success=2）、steps=6、duration_sum=0.512 |
| 看板空白语义 | 六面板大面积空白无解释 | P1/P2/P5(obs P5/P6) 兜底 + sentinel mapping + 文案，实测逐项在位 |
| 宿主基线 | — | 5 项全 OK（ubuntu/26.04/7.0.0-42/AppArmor 5.0.2/amd64） |

## 2. 修前断点证据

1. **oneshot 开机即失败**：journal 实录 `2026-11-06T22:31:59 Starting → 22:32:25 Failed to start`（等待 `/sys/fs/cgroup/buildkit` 出现，20s 超时；修后对照同一 journal 文件里 `2026-11-08T01:36:23 Finished`，见 `raw/machine-101-post-repair.txt`）。
2. **根因 = 部署漂移**：机 101 部署的 `buildkit-exec-cpu-quota.sh` 为中间版（循环等待 cgroup 目录，无预建）；仓库现版脚本注释明确「executor 根 cgroup 是 buildkit 首次构建时按需 mkdir 的……实测预建后构建成功」。重跑供给部署现版即修复——验证了 proposal 的「纯部署漂移，无需新代码」判定。
3. **executor 观测序列消失**：textfile 仅 `cpu_present 0`（采样管线本身健康：`buildkit-exec-metrics.timer` 15s 周期 active）。
4. **构建级序列从未出现**：buildkitd 自 11-06 22:32 启动零构建，原生 instrument 懒实例化未触发；`sum(buildkit_builds_total) or vector(-1)` 实测返回 -1。

## 3. 修后恢复证据

### 3.1 机器恢复（repair --only ensure-buildkit）

- 闭包 = {ensure-network, ensure-runtime, ensure-buildkit}（`--plan` 预核拓扑序）；执行前确认 101 空闲（近 15min 无构建日志、无在途进程）——窗口纪律照抄 upgrade-buildkit change。
- 注入面 = `norms/agents-defaults.yaml` machine 段 43 键经 env 注入 + 机器 env 自 source（沿用 upgrade-buildkit 报告同款手工合成形态）。
- oneshot active、`cpu.max = 400000 100000`、机侧脚本含 `mkdir -p`（三项断言全过，`raw/machine-101-post-repair.txt`）。
- 执行器观测面随首个采样 tick 恢复：textfile `present 1 / quota_cores 4.00`；check「自证:执行器指标」由 FAIL（先于首个 tick 的竞态）转 PASS（9100 暴露 `andops_buildkit_executor_*`）。

### 3.2 看板部署（repair --only ensure-monitor）

- `configure-monitor` 完成：自带看板 6 个 + 供给生成面板 `andops-observability` / `andops-buildkit` 各恰一份。
- 机侧 JSON 内容断言（scp 拉回本机 `json.loads` 逐面板核验）：buildkit P1/P2、observability P5/P6 各含 1 个 `absent(...)` 兜底 target；P5 sentinel `expr=sum(buildkit_builds_total) or vector(-1)` + mapping `-1 → 尚无构建`；两份 JSON 解析合法。
- 离线守卫（Task 1.4）与副本同步（Task 1.5）：`dashboard-idle-semantics.test.sh` 全 PASS（负向注入被拒）；`local_copy_sync` mirrored=2、`check_skill_copy_sync` 0 处不一致。

### 3.3 check §4.11 独立复核

`checks/check.sh --machine 101`：**PASS**「算力限额:buildkitd（unit=4s executor=/buildkit 400000 100000）」（修复前该判据 FAIL「executor cgroup 无上限」，断点见 §2）。

## 4. 构建触发实录（Task 3.1）

| # | 路径 | 结果 |
|---|------|------|
| 1 | `buildctl build --frontend dockerfile.v0 --local context=...` | 失败：`no access allowed to dir "dockerfile"`（本机 buildctl v0.33.1 直调 frontend 的调用形态不可用；仓内无此路径消费方，仅记录） |
| 2 | `nerdctl -n k8s.io build`（FROM scratch + COPY，仓内规范构建路径） | 成功；构建计数 +1，但 executor CPU 不增（纯 COPY 无 OCI 负载，`usage_usec 0`） |
| 3 | `nerdctl build`（FROM busybox + RUN，基座镜像本就位） | 成功；`/buildkit/cpu.stat usage_usec 49999` → 执行器真实进 cgroup |

点亮后 Prometheus 直查（`raw/prometheus-post-build.txt`，01:46 CST）：

- `sum(buildkit_builds_total)` = **3**（按状态 failure=1 success=2——#1 的 frontend 失败也如实计入）
- `sum by (kind) (buildkit_builds_steps_total)`：cached=0 completed=6 warnings=0
- `buildkit_build_duration_seconds_sum` = 0.512 / `_count` = 2（P3/P4 数据源就位）
- `andops_buildkit_executor_cpu_seconds_total` = 0.049999（与 cgroup `usage_usec 49999` 一致）、periods=5
- P1/P2 同款表达式 `rate(...) * 60` 有值 → 面板出数

**观测语义确认**：执行器 CPU 只随 OCI 负载（RUN 步骤）增长，纯 COPY 探针不产生执行器用量——后续以此判读面板平线。

## 5. 空闲语义与哨兵回归（Task 3.2 / 3.3）

构建停止 >5 分钟后直查（`raw/idle-window-verification.txt`，01:57 CST）：

| 断言 | 实测 | 判定 |
|------|------|------|
| P3 p95 idle 形态 | 序列在、值 **NaN** | ✅ 与 design D2 预测逐字吻合：quantile 输出 NaN 且向量非空，`absent()` 确不触发——「P3/P4 只用标题/描述承载」的取舍获实证 |
| P4 均值 idle 形态 | **NaN** | ✅ 同上；面板标题「无构建时空白属预期」与实测形态一致 |
| P5 sentinel | 值 **3**（非 -1） | ✅ 显示累计值，mapping 未触发 |
| executor 兜底线 | `absent(...)*0` → **0 条序列** | ✅ 哨兵静默 = 序列常驻 = 健康 |
| `cpu_present` | **1** | ✅ 观测面常驻 |

**面板截图**：Grafana 13.2.2 匿名访问实测 401；供给输出虽打印 admin/admin，实登失败（「Invalid username or password」，实际口令已非缺省）。口令重置属机器写动作、超出本变更范围，按预案以 Prometheus API 直查证据替代——上表全部断言均可经 `http://192.168.56.101:9090/api/v1/query` 独立复跑。

## 6. 残留 FAIL 与 follow-up（均非本变更目标）

| 项 | 现状 | 归属 |
|----|------|------|
| `registry-ui 不可达(:5001)` | 容器整体缺失（nerdctl ps 仅 registry）；ensure-registry-ui 单元漂移，本次闭包不含该单元 | 另案：重跑 ensure-registry-ui 或查 REGISTRY_UI 声明面 |
| `GC策略:收敛 FAIL`（10.72GB > 10GB） | buildkitd 刚重启，GC 收敛需时间；upgrade-buildkit change 已知残留观察点 | 观察；若持续超标另案 |
| Prometheus 00:32 重启原因未明（TSDB 全新） | 诊断期发现，非本次动作所致 | open question |
| 机 115 部署漂移未查 | 同款中间版脚本是否在位未验证 | open question（只读检查） |
| check 巡检节奏未建立 | 本次漂移靠人工发现（§4.11 判据本可早一天抓出） | open question |
| `buildctl build` 直调 frontend 失败 | 本机调用形态问题；仓内构建统一走 nerdctl build，无消费方受影响 | 仅记录 |
| CLI 固化「声明面 → env」注入合成器 | 43 键手工合成再次实证易漏（upgrade-buildkit 报告同款 SUGGESTION） | 建议项 |

## 7. 证据文件清单

```
raw/machine-101-post-repair.txt   机侧状态：cpu.max / oneshot active / journal 前后对照 / textfile / 看板清单 / 服务四 active
raw/prometheus-post-build.txt     构建点亮直查：builds/steps/duration/executor 全序列 + sentinel + 兜底线
raw/idle-window-verification.txt  空闲窗口：P3/P4 NaN + P5 sentinel=3 + 兜底线 0 序列 + present=1
```
