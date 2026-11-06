# 迭代技术方案：rebind-andops-machine-115（决策摘要）

迭代 `rebind-andops-machine-115` 的技术方案总览。完整推演见落地层 `openspec/changes/rebind-andops-machine-115/design.md`（Decisions 1–5），本文件为迭代层权威摘要；两层冲突时以迭代层为准。

## 决策摘要

| 决策 | 内容 | 关联需求 |
|------|------|---------|
| D1 键集整体照抄 + IP 勘误 | `115.env` 键集整体照抄 `101.env`，仅机器特定值不同（HOST / REGISTRY / BUILD_HOST = 192.168.31.115）；`OWNER_GATE=on` 照抄（双租户共享机语义）；目标地址勘误 56.115 → 31.115 由探底定案（check 证实该机上一世代即按 31.115 供给，addressing 清单已按 31.115 配置） | R-1 |
| D2 保留 `101.env` 只翻 `active` | and-machine-manage 治理 101（观测 / 修复 / 退役）仍需该声明；newapi 仍以 101 为宿主；改绑是纯声明操作，不新增「切换 / 改绑」能力（能力属过度设计） | R-2 |
| D3 善后先于合并 | and-env-tidy [必须] 在 master worktree、master active 仍是 101 时执行；合并后入口回收动词无机器维度（`HOST` [禁止] 运行时覆盖），101 的 andops 派生对象即成不可回收盲区 | R-3 |
| D4 供给探底裁决（重 scope） | 供给用显式 `--machine 115`；探底裁决：平台面 28/28 PASS、零供给缺口，供给已收敛到基线，不执行 provision——ensure-k8s 是唯一 risk=env 单元且语义为无条件 kubeadm reset + 重建集群，此刻零收敛收益而有实损；真实 provision 押后至出现实际供给缺口时按机主闸门（确认单 + 回执）流程执行；实核 8 核 → `BUILDKIT_CPU_QUOTA=400%` 与 101 同比例照抄 | R-4 |
| D5 指针传播走既有闭环 | 分支 → admit 合并 → master，在飞分支靠主干同步自然获得新指针；未同步旧分支在 115 部署会被机器寻址清单核对拦下（fail-closed，报两个值）——可见失败，不静默错机，不为此加传播机制 | R-5 |

## 实施约束

- 零引擎 / 脚本代码变更：norms / cli / deploy 不动；skills/ 树唯一变更为 capability-selection 单测夹具补桩（任务 4.2 裁决：(d) 段漏挂假 ssh 桩，真 ssh 打夹具值 `--machine 101` 在 115 网段不可达；两处 PATH 前缀补上回归其自述「离线」契约，夹具值保留）。
- 供给为用户指令驱动（机主闸门 G7）：risk=env 动作一律确认单 + 回执两段式，一段式 `--yes` 不构成放行。
- 改动命中 `skills/` → 验证前运行 `local_copy_sync.py` 镜像同步（测试的 skill = 本轮改的 skill）。
- 分层测试全部经标准入口 `deploy/deploy.sh` 在目标机 115 的集群 ns Job 内执行（执行机薄基线，[禁止] 本地兜底）。
