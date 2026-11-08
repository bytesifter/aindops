# Tasks

## 1. 看板表达层（configure-monitor.sh）

- [x] 1.1 `andops-buildkit.json` heredoc：P1/P2 各增 `absent(<原表达式>) * 0` 兜底 target（legend「自启动尚无构建」），P3/P4 标题与 description 承载「idle NaN 属零速率正确语义」；验证：heredoc 生成的 JSON 可 `python -m json.tool` 解析，四面板原 `expr` 与改动前逐字一致（仅增 target 与文案）
- [x] 1.2 `andops-buildkit.json` P5 构建总数 stat 改 sentinel：`expr` 改 `sum(buildkit_builds_total) or vector(-1)`，`fieldConfig.defaults.mappings` 增 `-1 → 尚无构建`（附描述说明 sentinel 语义）；验证：`json.tool` 解析通过 + expr 与 mapping 键在位（grep 断言）
- [x] 1.3 `andops-observability.json` heredoc：执行器 CPU / 限流两面板各增 `absent(<原序列>) * 0` 兜底 target（legend「执行器 cgroup 不存在——查 buildkit-exec-cpu-quota.service / 重跑供给」）+ 面板 description 补语义；验证：`json.tool` 解析通过 + 两面板 target 数各 = 原有 + 1
- [x] 1.4 新增离线守卫测试 `skills/and-machine-manage/tests/dashboard-idle-semantics.test.sh`：断言 ①四个面板的 absent 兜底 target 在位 ②sentinel expr 与 `-1` mapping 在位 ③§4.13「[禁止] 留空 panel」（每面板 ≥1 个非空 expr）④负向注入（删一个 absent target / 清空一个 expr）守卫必须 FAIL；验证：本机 `bash tests/dashboard-idle-semantics.test.sh` 全 PASS，负向注入被拒
- [x] 1.5 同步部署副本：运行 `python skills/_shared/local_copy_sync.py`，`.opencode/skills/and-machine-manage/**` 随源仓更新；验证：`check_skill_copy_sync.py` 过绿（无副本漂移）

## 2. 机器恢复（机 101）

- [x] 2.1 经 and-machine-manage 供给/repair 路径重跑 `configure-buildkit` 能力单元（执行窗口避开构建时段，见 design Risks）；验证：`systemctl is-active buildkit-exec-cpu-quota.service` = active，`cat /sys/fs/cgroup/buildkit/cpu.max` = `400000 100000`，机器上 `/usr/local/lib/andops/buildkit-exec-cpu-quota.sh` 含 `mkdir -p` 预建行（与仓库现版一致）
- [x] 2.2 经同一供给路径重跑 `configure-monitor` 能力单元部署新看板；验证：机侧 `/var/lib/grafana/dashboards/andops-buildkit.json` 含 sentinel expr 与 absent 兜底 target，`andops-buildkit.json` / `andops-observability.json` 各恰一份，`systemctl is-active grafana-server` = active
- [x] 2.3 运行 `checks/check.sh` §4.11 判据；验证：「算力限额:buildkitd」不再 FAIL（修复前实况为 FAIL「executor cgroup 无上限」，留前后输出作对照证据）

## 3. 点亮与语义验证（机 101）

- [x] 3.1 触发一次构建（runner 基座构建或任意 `and` deploy 路径）；验证：Prometheus `sum(buildkit_builds_total)` 有值，`andops-buildkit` P1/P2/P5 面板出数，executor 三序列出现且空闲期呈 rate=0 平线（`andops_buildkit_executor_cpu_present = 1`）
- [x] 3.2 构建停止 5 分钟后观察 P3/P4 的 idle 形态（NaN/空白实测，design D2 的不可实测边界在此补证）；验证：实测形态与面板文案一致，截图留证
- [x] 3.3 空闲期哨兵回归：executor 两面板兜底线**不**出现（序列常驻即健康）、P5 sentinel 显示累计值而非「尚无构建」；验证：Prometheus 直查 + 面板截图
- [x] 3.4 落测试报告 `dev-notes/test-reports/restore-executor-quota-and-dash-idle-semantics/`：修前断点证据（journal FAILED / cpu.max 缺失 / 序列缺失查询）、修后恢复证据（check 输出 / cpu.max / 面板截图 / idle 形态实测）；验证：报告落盘、证据可复核

## Workflow follow-up

- 收口与归档按项目入口流程执行（feature 侧准出 → master 侧准入），archive 前以本报告为证据基线。
- Open questions 跟进（不阻塞本变更）：Prometheus 00:32 重启原因确认；机 115 部署漂移只读检查；check 巡检节奏是否建立。
