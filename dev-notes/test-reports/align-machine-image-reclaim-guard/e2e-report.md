# 端到端测试报告 align-machine-image-reclaim-guard

> 对象：**意图驱动**的机器域回收闭环（孤儿回收 + 构建缓存 + 系统日志 + 文件回收）在真机 `101` 上的端到端放行与安全边界。
> 目标机：`101`（192.168.56.101，Ubuntu；k8s v1.37.0）。
> 编排机：Windows（Git Bash）；日期：2026-10-18。
> 入口：`bash .opencode/skills/and-machine-manage/scripts/machine.sh act --machine 101 …`（经护栏 G1–G6 + 留痕）。

- 时间：2026-10-18 11:40:15
- 应用：andops
- 分支：feature/align-machine-image-reclaim-guard（提交 2c90867）
- 档位（profile）：delivery
- 标准版本：1.6

## 摘要

- 用例数：21
- 通过：21
- 失败：0
- 覆盖率：不适用（意图驱动回收，按对象逐项留痕）
- 结论：pass

## 用例与结果

### 主用例：意图驱动孤儿回收（本 change 的修复目标）

| 项 | 方法 | 结果 |
|----|------|------|
| 改前对照（同代码路径） | 修复前实测 | `DENY｜G1｜未归类（保守拒绝，[禁止]臆断）` **14/14**（全部不可达） |
| 悬空镜像回收（本提交态） | `act --mech runtime --op rmi --target sha256:<digest> --intent orphan --yes` ×16 | **PASS 16/16**，留痕 `已执行 <img>（owner=机器 mech=runtime intent=orphan）` |
| 回收效果 | `observe --json` 回收前后对比 | 悬空镜像计数 **16 → 0**；机器域候选无异常新增 |

> 说明：16 个悬空镜像为本提交态真机新积累（上一轮已回收的 14 个 + 期间新产生的），改后一次性全部放行并回收——即同一动作在**改前必拒、改后必成**。

### 既有路径无回归（本提交态）

| 项 | 方法 | 结果 |
|----|------|------|
| 构建缓存 | `act --mech runtime --op prune --target /var/lib/buildkit --intent reclaim-build-cache` | PASS（`owner=机器 mech=runtime`） |
| 系统日志 | `act --mech service --op vacuum-journal --target /var/log/journal --arg 200M --intent reclaim-journal` | PASS（`owner=机器 mech=service`） |
| 文件回收 | `act --mech fs --op rm --target /root/andops-guard-probe --intent probe --yes` | PASS（`owner=机器 mech=fs`；目标为不存在的机器域探针路径，零数据影响） |

### 安全边界反例（不退化）

| 项 | 方法 | 期望 | 实测 |
|----|------|------|------|
| 带 tag 应用镜像 | `act --mech runtime --op rmi --target docker.io/library/busybox:latest --intent orphan --yes` | 拒绝 | `DENY｜应用域对象…`，只读镜像仍 159 ✔ |
| 运行态基线命名空间 | `act --mech cluster --op delete-ns --target local-path-storage --intent orphan --yes` | 拒绝 | `DENY｜运行态基线命名空间…` ✔ |

## 覆盖率

- 修复目标「观测判可回收 → 执行面放行」由改前 `DENY 14/14` 与改后 `PASS 16/16` 的双向对照覆盖（同一代码路径、同一对象类）。
- 四条既有可达路径（`runtime:rmi` / `runtime:prune` / `service:vacuum-journal` / `fs:rm`）在真机各自留痕 PASS。
- 安全边界（应用域镜像 / 运行态基线 ns）拒绝路径覆盖，且对象未被删除。

## 关键风险

1. **[中] 留痕语义缺陷（非本次引入）**：`act.sh` 将远端非零返回码记为 `result=PASS` + `detail=执行失败(rc=N)`。本次 e2e 全部用例远端 rc=0，不受影响；但该缺陷会削弱失败动作的可信度（建议单开 change）。
2. **[低] 台架共享**：`101` 为共享测试机，回收对象与计数受其他会话影响（本次对象为无 tag 悬空镜像 / 可再生缓存）。

**最后更新**：2026-10-18 ｜ **版本**：2.0
