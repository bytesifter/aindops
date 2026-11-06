# Design

## Context

andops 当前仅声明一台机器（`.opencode/machines/101.env` + `active=101`）。机器声明面为每仓一份（`./norms/AGENTS-deploy.md` §九），所有消费方（入口 / and-machine-manage / 三件套 / and-env-ready）均只读「本仓 active + 对应 `<名>.env`」，无单机假设——改绑是纯声明操作，不涉任何代码。动机与范围见 proposal.md（Why）。

关键现状事实：

- `active` 指针入库（`.gitignore` 显式放行）→ 改绑是随分支版本化的入库变更，经 qualify → admit 进 master，在飞分支经「合入 master 同步主干」自然获得新指针。
- 入口回收动词无机器维度（`recycle --env <env> --branch <分支>`），`HOST` [禁止] 运行时覆盖（§3.2 / §4.1）→ 合并把 master 的 active 翻为 115 后，101 上的 andops 派生对象不可再经标准入口与 tidy 回收。
- `and-machine-manage` 供给为用户指令驱动（[禁止] 自动触发），显式 `--machine <名>` 或缺省取 active。

## Goals / Non-Goals

**Goals:**

- andops 的部署 / 测试 / 看管全链路落在 115，101 让位给 newapi 单租户。
- 101 上不留下 andops 无主对象（善后有通道、有执行序）。
- 115 声明一次到位：键集与 schema 经 and-env-ready C2 校验通过。

**Non-Goals:**

- 不新增「切换 / 改绑」能力、不动入口契约（无 `--machine` 参数）、不改任何 norms——探索结论：绑定机制原生支持多机，能力属于过度设计。
- 不处理 myagent / newapi 仓自身的声明（各自仓库的配置，另做）。
- 不处理 115 上的 myagent 租户接入（myagent 仓自己的迭代）。

## Decisions

1. **`115.env` 键集整体照抄 `101.env`，仅机器特定值不同**（HOST / REGISTRY / BUILD_HOST）。备选：为 115 裁剪键集——拒绝：同构载体键集一致最小化漂移，且 C2 校验以「必填键齐」为判据，两机同 schema 最省心。`OWNER_GATE=on` 显式落盘（115 将为 andops + myagent 双租户，与 101 的共享机语义相同）。
2. **保留 `101.env`，只翻 `active`**。备选：删除 101.env——拒绝：and-machine-manage 治理 101（观测 / 修复 / 退役）仍需该声明；newapi 仍以 101 为宿主。
3. **善后先于合并**：tidy 必须在 master worktree、且在 admit 合并本分支之前执行（此刻 master 的 active 仍是 101，看得见 101 上的 andops 对象）。备选：合并后切回去清 / 不清理——拒绝：前者要多一次人为改绑，后者留下永久看管盲区。
4. **供给用显式 `--machine 115`**，不依赖缺省。理由：执行时 master 侧 active 仍是 101，缺省解析有歧义风险；显式指认同时满足「用户输入驱动」语义。执行顺序上供给先于本分支 qualify（qualify 的 ensure-ready 会探 115，平台服务须已就绪；若未供给，先补供给再续跑）。**探底裁决（2026-11-06）**：check 28/28 全绿、零供给缺口，无需 provision——ensure-k8s 无条件 reset 重建，零收益有实损；真实 provision 押后至出现实际供给缺口时按机主闸门流程执行。
5. **指针传播走既有闭环，零新机制**：分支 → admit 合并 → master，在飞分支靠 qualify 的主干同步自然获得新指针。未同步的旧分支若在 115 上部署，会被 115 的机器寻址清单核对拦下（fail-closed，报两个值）——可见失败，不静默错机（§4.1），不为此加任何传播机制。

## Risks / Trade-offs

- [测试或脚本硬编码「本仓 active=101」] → 全量测试与 115 首次部署当场暴露；逐个按意图裁决（fixture 化或跟随声明面），不预先猜测。
- [115 不可达或未供给] → 供给前先 `and-machine-manage check --machine 115` 探底（ssh 可达性 / 已供给面）；provision 幂等，可安全重入；ensure-ready fail-closed 兜底。
- [115 核数与 101 不同导致 `BUILDKIT_CPU_QUOTA=400%` 失配] → 执行供给前核实 115 实核数，按同比例（约半机）校准后再落盘。
- [多租户同机的对象互踩] → ns / 镜像命名空间按 git remote 派生、项目间天然不撞名；101 的双租户模式已验证；OWNER_GATE=on 保留机主闸门。
- [改绑窗口内 andops 证据跨机（101 旧证据 + 115 新证据）] → 一次性窗口，指纹寻址不受影响；不为一次性窗口给证据加机器字段（探索结论：字段属 C 档，触发条件未满足）。

## Migration Plan

执行序（与 proposal「What Changes」一致，任务化见 tasks.md）：

1. 分支上落声明（115.env + active=115）。
2. master worktree 跑 and-env-tidy 清 101 上 andops 派生对象（合并前）。
3. `and-machine-manage check --machine 115` 探底 → 证实平台面 28/28 全绿、零供给缺口，供给已收敛到基线，无需 provision（机主裁决：ensure-k8s 无条件 reset 重建，零收益有实损；真实 provision 押后至出现实际供给缺口时按机主闸门流程执行）。
4. 本分支 qualify（部署即落 115，端到端验证）→ admit 合并（master 的 active 翻转为 115）。

回滚：任一步失败或改绑后异常，`active` 改回 `101` 并提交（或 revert 合并提交）即回到单机现状；115 上的残留对象经入口 `recycle` 或机器退役（`retire`）处置。声明面回滚不影响 101 原有声明（本 change 不动 101.env）。

## Open Questions

- （已关闭 2026-11-06）115 实际核数——实测 8 核（x86_64 / Ubuntu 24.04.3），`BUILDKIT_CPU_QUOTA=400%` 照抄成立（任务 3.2 校准，注释已落实测）。
- （已关闭 2026-11-06）115 是否已有部分供给面——探底证实平台面 28/28 全绿、零供给缺口，无需 provision（见 Decisions 4 探底裁决）。
