# change↔代码一致性核对报告：rebind-machine-115-entry-address

- 判定档位（profile）：`delivery`
- **可复核 CRITICAL 数：0**
- 核对基线：`HEAD` = `92c5510f`（本分支；`git merge master` 后 master 同步为 `Already up to date`）
- 核对方式：openspec 自带一致性核对能力（本 change `skip_specs: true` → 规范覆盖 / 需求映射 / 场景覆盖三项**不适用**；实核任务完成度、设计遵循、代码模式）

## 结论

本 change 为「声明面 + 规范读法 + 机械守卫」三面变更，无运行时行为新增。逐项核对后**未发现 CRITICAL / WARNING / SUGGESTION**；任务完成度 18/18；实现与 design 的 5 条决策逐条一致。

## Findings

### CRITICAL（带 `<file>:<lines>` 证据）

（无）

### WARNING

（无）

### SUGGESTION

（无）

## 逐项证据

| 维度 | 结论 | 证据 |
|---|---|---|
| 任务完成度 | 18/18 complete（`worktree_merge_check --completeness-only`：`verdict=complete`，无 window / cross_domain 项） | `openspec/changes/rebind-machine-115-entry-address/tasks.md` |
| 规范覆盖 / 需求映射 / 场景覆盖 | **不适用**（`skip_specs: true`，本仓不设 specs） | `.openspec.yaml` |
| 设计遵循 D1（只翻 `HOST`，服务地址留旧址） | 一致 | `.dsh/machines/115.env:11-15`（`HOST=10.126.126.1`、`REGISTRY=192.168.31.115:5000`、`BUILD_HOST=192.168.31.115`） |
| 设计遵循 D2（不 reset k8s） | 一致（本轮只跑 `ensure-addressing`，零 `kubeadm` / 零容器重启） | 供给日志 `能力:ensure-addressing:configure-addressing（完成）`；`check` 中 `k8s节点 1 Ready` 保持 |
| 设计遵循 D3（规范补读法） | 一致 | `norms/flow/readiness-standards.md` §B 子条（同一载体、地址可不同）+ 元数据 1.5 / 2026-11-28 |
| 设计遵循 D4（机械守卫） | 一致 | `skills/_shared/tests/env-ready-read-face.test.sh` 用例 (9)：`C2 记 PASS`，套件 `pass=21 fail=0` |
| 设计遵循 D5（机器侧只跑 `ensure-addressing`，pre 闭包含 `ensure-network`） | 一致 | `--plan`：`ensure-network → ensure-addressing`；`ensure-network` 因 DNS 可解析而空操作（未写 netplan） |
| 代码模式一致性 | 一致：声明注释沿用「地址分工」体例；规范子条沿用 §B 缩进体例；测试用例沿用 `(n) 描述 → 断言` 体例 | 同上三文件 |
| 声明面暴露核查 | 实现面无 IP 硬编码新增（唯一值变更在机器声明面）；`machines/active` 未动（仍 `101`） | `git diff --stat`：3 文件（`115.env` / `readiness-standards.md` / `env-ready-read-face.test.sh`） |

## 不构成 finding 的已知事实（记录，不判缺陷）

- 机器声明 `NODE_IP` 已指向新地址、而集群身份仍在旧地址（声明新 / 运行态旧的已知漂移）：`ensure-k8s` 会在机主闸门后收敛并重建集群，属 design 明示的取舍（D2），非本轮缺陷。
- 目标机 `registry-ui`（:5001）与 buildkit GC 两条红项为**既有**（切换前后一致，见机器就绪基线/复查），非本轮引入。
