# 系统内测试报告 align-machine-image-reclaim-guard

> 对象：机器域**观测面 observe** 与**执行面 act** 的域判定一致性，在真机 `101` 上以**只读 / 受控护栏**方式驱动。
> 目标机：`101`（192.168.56.101，Ubuntu；k8s v1.37.0）。
> 编排机：Windows（Git Bash）；日期：2026-10-18。
> 入口：`bash .opencode/skills/and-machine-manage/scripts/machine.sh <observe|act> --machine 101`。

- 时间：2026-10-18 11:40:15
- 应用：andops
- 分支：feature/align-machine-image-reclaim-guard（提交 2c90867）
- 档位（profile）：delivery
- 标准版本：1.6

## 摘要

- 用例数：6
- 通过：6
- 失败：0
- 覆盖率：不适用（域判定为确定性判定，用例覆盖见下）
- 结论：pass

## 环境层说明

本仓 `.opencode/andops.yaml` 声明 `env: "skip"`（规范 / 工具仓，无部署、无环境层测试）→ **项目运行时层记为「不适用（已声明 skip）」**，不部署、不跑入口 `build`/`up`。本报告承载的是**机器域**（`and-machine-manage`）在真机上的系统内证据——机器域是独立于项目运行时的能力面，其目标机即测试机自身。

## 用例与结果

| 项 | 方法 | 期望 | 实测 |
|----|------|------|------|
| 观测·镜像域判定归位 | `observe --machine 101 --json` | 无 tag 悬空镜像 → 机器域候选（owner=机器） | 16 个 `sha256:*` 全部落机器域候选、`evidence=悬空镜像(无 tag;机器自证)` ✔ |
| 观测·应用域隔离 | 同上 | 带 tag 节点/应用镜像 → 只读清单（owner=入口） | 159 个带 tag 镜像全部落只读清单 `owner=入口` ✔（未被判入机器域） |
| 观测·候选构成 | 同上 | 机器域候选含组件数据 / 日志 / 缓存与悬空镜像 | 机器域候选 40（其中镜像 16）；只读清单 247（其中镜像 159）；未归类 10 ✔ |
| act·G1 带 tag 镜像拒绝 | `act --mech runtime --op rmi --target docker.io/library/busybox:latest --intent orphan --yes` | 拒绝（应用域） | `DENY｜应用域对象（归入口），机器域禁触碰：带 tag 的节点/应用镜像（归入口，[禁止]机器域选择性删除）` ✔ |
| act·G1 运行态基线命名空间拒绝 | `act --mech cluster --op delete-ns --target local-path-storage --intent orphan --yes` | 拒绝（运行态基线） | `DENY｜运行态基线命名空间（归入口，[禁止]机器域回收）` ✔ |
| 观测·只读性（两法） | `tests/observe-readonly.test.sh`（静态无变更动词 + 连续两次观测 path 集合一致） | 无写动作 | 两法均 PASS ✔ |

## 覆盖率

- 观测面：真机覆盖「无 tag 镜像 = 机器域 / 带 tag 镜像 = 应用域」两侧；只读性两法均过。
- 执行面：非路径对象的**拒绝路径**在真机覆盖（带 tag 镜像、运行态基线命名空间），且对象完好（无误删，只读镜像仍 159）。
- 放行路径见端到端报告。

## 关键风险

1. **[低] 真机 ns 无「无主」样本**：101 上 7 个命名空间全部属基线或活动，故「非活动非基线 → 机器域」分支无真机样本，仅由单元层覆盖。
2. **[低] 平台差异**：编排机 Windows（Git Bash）、目标机 Ubuntu；`fl_guard` 为纯函数，路径 / 字符串处理不依赖平台。

**最后更新**：2026-10-18 ｜ **版本**：2.0
