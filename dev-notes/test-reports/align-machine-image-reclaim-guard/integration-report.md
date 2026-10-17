# 系统内测试报告 align-machine-image-reclaim-guard

> 对象：机器域**观测面 observe** 与**执行面 act** 的域判定一致性（本 change 核心），在真机 `101` 上以**只读 / 受控护栏**方式驱动。
> 目标机：`101`（192.168.56.101，Ubuntu；k8s v1.37.0）。
> 编排机：Windows（Git Bash）；日期：2026-10-17。
> 入口：`bash .opencode/skills/and-machine/scripts/machine.sh <observe|act> --machine 101`。

- 时间：2026-10-17 09:42:06
- 应用：andops
- 分支：feature/align-machine-image-reclaim-guard（提交 dd7e192）
- 档位（profile）：delivery
- 标准版本：1.5

## 摘要

- 用例数：10
- 通过：10
- 失败：0
- 覆盖率：不适用（域判定为确定性判定，用例覆盖见下）
- 结论：pass

## 用例与结果

| 项 | 方法 | 期望 | 实测 |
|----|------|------|------|
| 观测·镜像域判定归位 | `observe --machine 101 --json` | 悬空镜像（无 tag）→ 机器域候选 | 本会话回收前：14 个 `sha256:*` 全部 `owner=机器`、`evidence=悬空镜像(无 tag;机器自证)` ✔ |
| 观测·应用域隔离 | 同上 | 带 tag 节点/应用镜像 → 只读清单（owner=入口） | 85 个带 tag 镜像全部落只读清单 `owner=入口` ✔（未被判入机器域） |
| 观测·候选构成 | 同上（回收后现态） | 机器域候选不含镜像 | 机器域候选 24（其中镜像 0）；只读清单 176（其中镜像 85）；未归类 13 ✔ |
| 观测·只读性（静态） | `tests/observe-readonly.test.sh` 法 (a) | 观测 payload 无变更动词 | PASS ✔ |
| 观测·只读性（行为） | 同上 法 (b)：连续两次观测 path 集合一致 | 无状态改变 | 集合一致 PASS ✔ |
| act·G1 带 tag 镜像 | `act --mech runtime --op rmi --target docker.io/library/busybox:latest --intent orphan --yes` | 拒绝（应用域） | `DENY｜应用域对象（归入口），机器域禁触碰：带 tag 的节点/应用镜像（归入口，[禁止]机器域选择性删除）` ✔ |
| act·G1 带 tag 镜像（本地 registry） | `act ... --target 192.168.56.101:5000/etcd:3.7.0-0 --yes` | 拒绝（应用域） | `DENY｜同上` ✔ |
| act·G1 基线命名空间 | `act --mech cluster --op delete-ns --target local-path-storage --intent orphan --yes` | 拒绝（运行态基线） | `DENY｜运行态基线命名空间（归入口，[禁止]机器域回收）` ✔ |
| act·G1 基线命名空间（系统） | 同上 `--target kube-system` | 拒绝 | `DENY｜运行态基线命名空间…` ✔ |
| act·对象完好 | 上述拒绝后复查 | 目标未被删除 | 只读镜像仍 85；命名空间仍 7（未减） ✔ |

## 覆盖率

- 观测面：域判定在真机覆盖「无 tag 镜像 = 机器域 / 带 tag 镜像 = 应用域」两侧；只读性两法均过。
- 执行面：非路径对象的**拒绝路径**在真机覆盖（带 tag 镜像 ×2、基线命名空间 ×2），且对象完好（无误删）。
- 放行路径见端到端报告。

## 关键风险

1. **[低] 真机 ns 无「无主」样本**：101 上 7 个命名空间全部属基线或活动，故「非活动非基线 → 机器域」分支无真机样本，仅由单元层覆盖（`floor.test.sh`）。
2. **[低] 平台差异**：编排机 Windows（Git Bash）、目标机 Ubuntu；`fl_guard` 判定为纯函数，路径 / 字符串处理不依赖平台。

**最后更新**：2026-10-17 ｜ **版本**：1.0
