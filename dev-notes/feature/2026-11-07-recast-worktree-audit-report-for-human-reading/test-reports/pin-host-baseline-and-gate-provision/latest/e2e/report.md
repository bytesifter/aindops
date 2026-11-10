# e2e 层测试证据 pin-host-baseline-and-gate-provision / 整个项目

- 时间：2026-11-07T11:12:00+08:00
- 层：e2e
- 被测单位：整个项目（端到端恒项目一份，义务清单见 `deploy/project.yaml` 的 `test_units`）
- 分支：master
- 档位（profile）：delivery
- 代码指纹：`ec4212522625`
- 标准版本：2.4

## 摘要

| 项 | 值 |
|----|----|
| 用例数 | — |
| 通过 | — |
| 失败 | — |
| 错误 | — |
| 跳过 | — |
| 未执行 | — |
| 结论 | pass |

> 端到端证据按 `AGENTS-test.md` §3.2 不采集计数桶（`counts` 全 `null`），判定以场景与实测输出为准，逐项留证于 `../raw/`。

## 场景与实测

| 场景 | 结果 | 证据 |
|------|------|------|
| G7 机主闸门两段式：首跑出确认单即 `exit 3` HOLD，零写流量 | 通过 | `../raw/g7-sheet-115.txt` |
| 携回执重跑全量 `provision --machine 115`（17 能力单元） | 通过（rc=0；52 PASS / 2 SKIP / 0 FAIL；`PASS 就绪判定（所有判定项通过）`） | `../raw/provision-full-115.txt` |
| 运行态与仓库一致：CRI `disable_apparmor = true`、`/buildkit/cpu.max = 400000 100000`、`ensure-host-watch` 已装 | 通过 | `../raw/provision-full-115.txt`、`../raw/behavior-115-labels-authoritative.txt` |
| 行为面：11 个运行中容器实际生效标签逐个 `unconfined`（非 unconfined = 0） | 通过 | `../raw/behavior-115-labels-authoritative.txt` |
| 行为面：`apparmor="DENIED" operation="signal"` 在 610s 窗口内为 0 | 通过 | `../raw/behavior-115.txt` |
| 行为面：ingress reload 出现 `Backend successfully reloaded` 且 `Error reloading NGINX` = 0（两次，含取证配置还原） | 通过 | `../raw/probe-115-labels-hostside.txt`、`../raw/behavior-115.txt` |
| 宿主基线四项 + `系统版本监测` 判定 | 通过 | `../raw/provision-full-115.txt` |
| ingress L1/L2 判定 | 通过（L2：pods 1/1、rollout 1/1/1、实际生效约束=unconfined） | `../raw/provision-full-115.txt` |
| ingress L3 | SKIP（集群内无 ingress 资源，按 SKIP 口径不判红） | `../raw/provision-full-115.txt` |

## 关键风险

- **目标机由 101 改为 115**：`ensure-k8s` 是 init 型幂等（`kubeadm reset` + 重建），全量供给会抹掉目标机集群全部 ns/workload/PVC；101 有租户 `mynewapi-master` 与 1 个 Bound PVC，115 只有空壳 ns 与无 PVC。该裁决经人确认并留痕于 `tasks.md` 7.3。
- **115 不是基线负样本**：机主侧已升级到基线，反向验证改为同一门禁函数两态对比（注入抬高下限 → rc=1 且逐项点名），见 `tasks.md` 7.5；[禁止] 为凑负样本降级任何机器。
- **L3 为 SKIP 而非 PASS**：新建集群无 ingress 资源，按「空集群不判红、SKIP 不计入达标」口径处理；L1/L2 已 PASS，不构成假绿（101 的 L3 曾实测 PASS，证明判据在真实数据面可用）。
- **实施期修复三个存量缺陷**（containerd 子表缩进锚定、停运行时后 `die` 留下停机态、buildkit 执行器根 cgroup 只等不建），均已由 unit 层功能桩锁住。
- **SSH 死连检测**：首跑在 ingress rollout 期被 `ServerAliveCountMax=2`（10s）打断，取证重跑以 `AM_SSH_OPTS` 放到 12；默认判死阈值未改。
