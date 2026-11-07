# 迭代需求：restore-executor-quota-and-dash-idle-semantics

- 分支：feature/restore-executor-quota-and-dash-idle-semantics
- 批次：2026.11

## 需求清单

- R-1 看板确定性面板空白语义显式化：buildkit P1/P2、observability P5/P6 加 `absent(...)*0` 兜底线，P5 sentinel `sum(buildkit_builds_total) or vector(-1)`（mapping -1 → 尚无构建），序列缺失时面板显示 0 / 尚无构建而非无解释空白
- R-2 P3/P4 NaN 边界语义承载：不加兜底，面板标题 / 描述显式声明「无构建时空白属预期」，与实测 NaN 形态一致
- R-3 表达层防回归锁：离线守卫测试（四面板兜底 / sentinel+mapping / 留空判定 / 负向注入被拒）+ 部署副本双面同步
- R-4 机 101 执行器算力限额恢复：oneshot 恢复 active、`cpu.max = 400000 100000`、巡检 §4.11 由 FAIL 转 PASS（纯部署漂移，零新代码）
- R-5 构建点亮与空闲语义验证：`buildkit_builds_total` 从 0 到正、executor 序列常驻且与 cgroup 用量一致、空闲期哨兵回归，证据落盘可复核

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-4 | P0 | 执行器算力无上限属资源失控风险，巡检判据已 FAIL 立案，恢复动作锁死既有供给单元、风险最低 |
| R-1 | P1 | 用户可见语义缺陷：空白面板被误读为故障，直接损害看板可观测价值 |
| R-3 | P1 | heredoc 表达层无运行时测试覆盖，防回归锁决定本迭代成果能否守住 |
| R-5 | P1 | 验收证据链是准出前提；点亮同时验证观测管线端到端健康 |
| R-2 | P2 | NaN 边界文案属语义补全，实测确认兜底在该边界永不生效，无功能风险 |

## 判据摘要

- R-1：机侧 JSON 每个确定性面板恰 1 个 `absent(...)` 兜底 target，P5 sentinel 表达式与 mapping 就位；空闲期兜底线 0 条序列（静默 = 健康）、哨兵显示累计值而非 -1
- R-2：空闲期直查 P3/P4 输出 NaN 且向量非空、`absent()` 不触发；面板标题文案「无构建时空白属预期」在位
- R-3：`dashboard-idle-semantics.test.sh` 全 PASS 且负向注入被拒；`local_copy_sync` mirrored、`check_skill_copy_sync` 0 处不一致
- R-4：`buildkit-exec-cpu-quota.service` active；`/sys/fs/cgroup/buildkit/cpu.max = 400000 100000`；`check.sh --machine 101` §4.11 PASS
- R-5：`sum(buildkit_builds_total)` > 0、executor `cpu_present=1` 且 `seconds_total` 与 cgroup `usage_usec` 精确一致；构建停止 >5 分钟后 P3/P4 NaN、P5 显示累计值；证据落迭代 `test-reports/`（report + raw 原始件）

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无 | 否 | 无 |
