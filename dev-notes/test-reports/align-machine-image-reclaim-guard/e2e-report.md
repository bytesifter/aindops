# 端到端测试报告 align-machine-image-reclaim-guard

> 对象：**意图驱动**的机器域回收闭环（孤儿回收 / 构建缓存 / 系统日志 / 制品销毁）在真机 `101` 上的端到端放行与安全边界。
> 目标机：`101`（192.168.56.101，Ubuntu；k8s v1.37.0）。
> 编排机：Windows（Git Bash）；日期：2026-10-17。
> 入口：`bash .opencode/skills/and-machine/scripts/machine.sh act --machine 101 …`（经护栏 G1–G6 + 留痕）。

- 时间：2026-10-17 09:42:06
- 应用：andops
- 分支：feature/align-machine-image-reclaim-guard（提交 dd7e192）
- 档位（profile）：delivery
- 标准版本：1.5

## 摘要

- 用例数：18
- 通过：18
- 失败：0
- 覆盖率：不适用（意图驱动回收，按对象逐项留痕）
- 结论：pass

## 用例与结果

### 主用例：意图驱动孤儿回收（本 change 的修复目标）

| 项 | 方法 | 结果 |
|----|------|------|
| 悬空镜像回收（改前对照） | 同代码路径在改前实测 | `DENY｜G1｜未归类（保守拒绝，[禁止]臆断）` **14/14**（全部不可达） |
| 悬空镜像回收（改后） | `act --mech runtime --op rmi --target sha256:<digest> --intent orphan --yes` ×14 | **PASS 14/14**，留痕 `已执行 <img>（owner=机器 mech=runtime intent=orphan）` |
| 回收效果 | `observe --json` 回收前后对比 | 悬空镜像计数 **14 → 0**；机器域候选无异常新增（其余为组件数据 / 日志 / 缓存） |

> 说明：上述 14 次回收与前后观测在本分支代码上执行（2026-10-17）。其后唯一的代码差异是 `FL_BASELINE_NS` 默认表加入 `local-path-storage`（**仅** `cluster:delete-ns` 读取该表，不触及镜像 / 日志 / 构建缓存 / fs 路径；改名后的 ns 判定已在系统内报告复验）。

### 既有路径无回归（现分支态复跑）

| 项 | 方法 | 结果 |
|----|------|------|
| 构建缓存 | `act --mech runtime --op prune --target /var/lib/buildkit --intent reclaim-build-cache` | PASS（`owner=机器 mech=runtime`） |
| 系统日志 | `act --mech service --op vacuum-journal --target /var/log/journal --arg 200M --intent reclaim-journal` | PASS（`owner=机器 mech=service`） |
| 制品 / 文件回收 | `act --mech fs --op rm --target /root/andops-guard-probe --intent probe --yes` | PASS（`owner=机器 mech=fs`；目标为不存在的机器域探针路径，零数据影响） |

### 安全边界反例（不退化）

| 项 | 方法 | 期望 | 实测 |
|----|------|------|------|
| 带 tag 应用镜像 | `act --mech runtime --op rmi --target docker.io/library/busybox:latest --intent orphan --yes` | 拒绝 | `DENY｜应用域对象…`，镜像仍 85 ✔ |
| 运行态基线命名空间 | `act --mech cluster --op delete-ns --target local-path-storage --intent orphan --yes` | 拒绝 | `DENY｜运行态基线命名空间…`，命名空间仍 7 ✔ |

## 覆盖率

- 修复目标「观测判可回收 → 执行面放行」由改前 14/14 DENY 与改后 14/14 PASS 的双向对照覆盖（同一对象集合）。
- 四条既有可达路径（`runtime:rmi` / `runtime:prune` / `service:vacuum-journal` / `fs:rm`）在真机各自留痕 PASS。
- 安全边界（应用域镜像 / 运行态基线 ns）拒绝路径覆盖，且对象未被删除。

## 关键风险

1. **[低] 回收动作不可重复复现**：悬空镜像已被回收（计数 0），再次执行需目标机产生新的悬空镜像；本次以「改前 DENY / 改后 PASS」对照留痕，未留可重放对象。
2. **[中] 留痕语义缺陷（非本次引入）**：`act.sh` 将远端非零返回码记为 `result=PASS` + `detail=执行失败(rc=N)`。本次 e2e 所有用例远端 rc=0，不受影响；但对失败动作的可信度有影响。
3. **[低] 台架**：`101` 为共享测试机，回收类动作受其他会话影响（本次回收对象均为无 tag 悬空镜像 / 可再生缓存）。

**最后更新**：2026-10-17 ｜ **版本**：1.0
