# Design

## Context

andops 当前声明双机（`.opencode/machines/101.env` + `115.env`），`active=115`。101 侧关键现状（判据见 proposal.md Why 与 Impact）：

- `active` 指针入库 → 改绑是随分支版本化的入库变更，经 qualify → admit 进 master；消费方全图见探索结论（deploy.sh:223、`am_machine_name()`、and-env-ready C1/C2、收口 / 看管三件套），无本地覆盖机制，「缺省目标机 = active」的翻转只能走版本化指针。
- 101 的 andops master 环境自 11-06 改绑起保留（`andops-master` ns + 目标机 master worktree，治理报告 `dev-notes/governance/20261106-093222.md` 只清了派生对象）——101 的 master 侧部署面应直接可用。
- 101 已知存量债务三条（buildkitd 算力限额 / GC 收敛 10.72GB > 10GB / 执行器指标自证，`dev-notes/2026.11.08-align-machine-dashboard-catalog/test-reports/qualify-report.md` 记账），是否阻塞 qualify 部署未核实。
- 101 为共享宿主：`mynewapi-master` / `myagent-master` ns 在住；`101.env` 声明 `OWNER_GATE=on`。

## Goals / Non-Goals

**Goals:**

- 过渡期内 andops 的部署 / 测试 / 看管缺省全链路落在 101，临时态**可发现、可回滚、可回程**（回归条件与回程义务成文入库）。
- 115 的声明与既有对象**零改动**（回归目标：回来即用，不清场不重建）。
- 翻转决策可审计：为什么临时、何时回、盲区在哪，全部留痕于 `dev-notes/analysis/`。

**Non-Goals:**

- 不清理 115 上 andops 既有对象（与 11-06 R-3 相反的有意裁决——回归目标清了要重建；残影 worktree 处置维持 2026-11-08 治理裁决）。
- 不给入口 / 声明面加任何覆盖机制（探索已裁决：per-person 本地覆盖口被「gitignored 文件不跨 worktree 传播」与「第二真相源」双否决）。
- 不执行 provision（尤其 `ensure-k8s`：无条件 reset 重建会摧毁 101 上全部租户 ns）。
- 不处理 myagent / mynewapi 仓自身的声明（各仓指针独立，互不影响）。
- 不执行回程（回程是独立 change，本 change 只成文义务）。
- 不动 101 存量债务本身（属 and-machine-manage 职责；本 change 只核实其是否阻塞）。

## Decisions

1. **版本化翻转指针，而非本地覆盖口**。备选：per-person 覆盖（`*.local.env` gitignored 或环境变量）——拒绝：gitignored 文件不跨 worktree 传播（已实证：`exec-env.local.env` 仅 master worktree 存在），多 worktree 工作方式下逐 checkout 维护且会话间机器口径不一致；环境变量则跨仓泄漏且不可审计。版本化翻转传播免费、仓永远说真话、master 历史即审计轨迹。
2. **临时翻转裁掉 11-06 仪式的两项**：R-1 不需要（`101.env` 在）；R-3 反向（不清 115——清了回程要重建，盲区改为显式记账口径）。R-5 顺带：本分支 qualify 即 101 上的全量套件证据，不单独跑。
3. **探底前置**：翻指针前 `check --machine 101` + and-env-ready 配置面。备选：先翻后探——拒绝：qualify 半路撞存量债务的重排成本高于前置一次探底；探底若判债务阻塞，先按机器域流程处置（显式 `--machine 101`，机主闸门语义）再翻。
4. **[禁止] 本 change 触发 provision**：`ensure-k8s` 是无条件 kubeadm reset + 重建，101 上有 mynewapi / myagent 租户在住——比 11-06 的 115 场景更硬的红线；若探底暴露 k8s 层问题，处置走机主闸门（确认单含租户证据 + 回执），不在本 change 内自动执行。
5. **盲区口径显式化**：临时期间 115 非缺省，tidy / audit / 观测默认看不到 115 侧 andops 对象——需要时显式 `--machine 115`；口径写入临时改绑说明，不新增自动双看管机制（一次性过渡期不值得新机制）。
6. **回程义务成文而非靠记忆**：临时改绑说明记录回归条件（115 可用性恢复并验证）与回程形状（对称小 change：指针翻回 + 101 派生对象对账清理，镜像 tag / 外部入口 host 按 11-06 tidy 先例清点）。备选：靠 openspec 归档目录留痕——拒绝：归档后可发现性差，过渡期内需要一份活文档。

## Risks / Trade-offs

- [101 三租户资源互踩（构建配额 / GC 上限）] → 探底前置核实；qualify 部署失败回机器域处置（显式 `--machine 101`）后续跑；GC 收敛超标对 Job 静态检查类负载影响有限（2026-11-08 qualify 已在双机带债全绿）。
- [临时变永久（翻转惯性漂移）] → 回归条件 + 回程义务成文于 `dev-notes/analysis/`；worktree 盘点 / 治理报告对账可见。
- [镜像与寻址两机分裂] → 期间镜像落 101:5000，115 旧镜像不动；回程 change 对账清理 101 侧派生对象（11-06 先例「镜像 tag 与外部入口 host 零残留」）。
- [遗漏的 `active=115` 硬编码假设] → 全量套件 + 101 首次部署当场暴露，逐个按意图裁决；11-06 反向检索先例为「实现面零命中」，预期同样。
- [证据跨机窗口（115 旧证据 + 101 新证据）] → 指纹寻址不受影响；不为一次性过渡窗口给证据加机器字段（11-06 同款裁决）。
- [过渡期 115 侧残留累积] → 115 已无在飞迭代（2026-11-08 治理后仅剩已裁决保留的残影），累积风险低；口径允许随时显式观测。

## Migration Plan

执行序（与 proposal「What Changes」一致，任务化见 tasks.md）：

1. 探底：`and-machine-manage check --machine 101` + and-env-ready 配置面诊断，裁决存量债务是否阻塞。
2. 分支上落声明：`active` 115 → 101 + 临时改绑说明落 `dev-notes/analysis/`。
3. 暴露核查：全仓检索 `active=115` / `192.168.31.115` 假设并裁决 + 本分支全量测试套件。
4. 本分支 qualify（部署即落 101，端到端验证）→ admit 合并（master 的 active 翻转为 101）。

回滚：任一步失败或翻转后异常，`active` 改回 `115` 并提交（或 revert 合并提交）即回到改绑前状态；101 侧过渡期产生的派生对象经入口 `recycle` 处置。声明面回滚不影响 115 原有声明（本 change 不动 `115.env`）。

## Open Questions

- 101 存量债务（buildkitd 配额 / GC 收敛 / 执行器指标）是否阻塞 qualify 部署——由任务组 1 探底裁决后关闭。
- 115 恢复的具体判据（哪些卡点修复算「可用性恢复」）——回程 change 立项时由用户裁决；本 change 只记「恢复并验证后翻回」的方向性条件。
