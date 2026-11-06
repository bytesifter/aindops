# Proposal

## Why

项目工作现场（worktree / 功能分支 / 会话）的价值盘点目前只能手工完成。本次探索会话实际盘了一遍：逐现场核对分支领先数、change 完成度、master 归档核销与会话元数据，才得出「7 个现场中约 1.5 个有价值」的结论。人工盘点暴露了四个机械判定防不住的陷阱：

1. 「未完成」作价值门槛会漏掉最有价值的现场——`add-runner-go-image` 四个 change 全部完成、证据齐全，但未合并，恰恰是最该先跑的；
2. 「未合并」不等于有价值——`feature/rebind-andops-115-draft` 领先 3 个提交，但内容自述已被正式分支取代，价值只是一次人工裁决；
3. worktree 内的 change「未完成」可能是滞后副本——`upgrade-buildkit` 在 worktree 显示 0/23、master 归档实为 23/23；`add-owner-gate` 同理（12/13 vs 13/13）。必须拿 master 归档核销，不能信本地状态；
4. 会话标题不可单独充当主要内容——`add-runner-go-image` 现场的会话标题是「and-machine-manage 修复任务」，与现场实际内容不符。

and-env-tidy 已有盘点，但它是状态面快照（服务回收 / 固化决策），不产出价值判定与主要内容摘要。盘点需求重复出现，且结果直接决定「接下来跟进哪个现场」的人工决策，应沉淀为可复用的只读能力。

## What Changes

- 新增**只读 skill `and-worktree-audit`**：对项目全部工作现场（全部 worktree，含 master 执行入口）及全部关联会话做一次价值盘点，每个现场输出「会话标题 | 主要内容 | 价值档位 | 建议下一步 | 证据指针」。
- **价值定义**：未完成 + 未收口 + 探讨型产出，且未被 master 取代。分四档：
  - **A 可直接推进**：未合并 + change 全完成 + 阻塞已解除 → 下一步 and-feature-qualify / and-feature-admit；
  - **B 实质未完成**：经 master 核销后仍有任务缺口或实质未提交工作；
  - **C 待裁决档**：自述被取代 / 留档待裁决 → 人工裁决（保留或 and-feature-discard）；
  - **D 探讨·决策残留**：产出是方案、规范探讨、裁决结论（多为 docs 或纯会话），尚未落为能力或正式决定。
  另设**非价值对账清单**（不进价值榜）：已并入 master + 干净、detached 旧 master 无未提交、worktree 注册表幽灵 / 无会话孤儿、经核销的滞后镜像残留。
- **判定流水线**：L0 采集（复用 `skills/_shared/worktree_inventory.py`，扩展领先提交主题、ahead/behind、逐 worktree change 完成度）→ L1 状态排除（机械）→ L2 master 归档核销（防滞后副本假信号）→ L3 价值分级与主要内容合成（AI 推理，主要内容 = 领先提交主题 + change proposal Why/What + 会话标题仅参考）。
- **反触发边界**：环境收敛 / 回收 / 会话闲置回收 → `and-env-tidy`；受控废弃 → `and-feature-discard`；feature 侧准出与 master 收口 → `and-feature-qualify` / `and-feature-admit`。本 skill 只读不自动修。

## Capabilities

### New Capabilities

无。依 `AGENTS.md` §六.9，本项目 `openspec/` 仅作变更工作台、不设 specs，能力行为归 `skills/` 随包文件（SKILL.md + references/）；`.openspec.yaml` 已声明 `skip_specs: true`。

### Modified Capabilities

无 spec 级行为变更（纯新增能力，无既有行为改动）。

## Impact

- 新增 `skills/and-worktree-audit/`（SKILL.md + references/audit-standards.md）。
- `skills/_shared/`：扩展 `worktree_inventory.py` 采集字段或新增核销 / 主题采集共享模块（脚本做机械层，价值分级留 LLM）。
- `.opencode/commands/` 命令面由 CLI 再生（`and update`），feature worktree 侧经 `local_copy_sync.py` 镜像自举。
- 运行依赖与 `_shared` 现状一致：git / python / opencode API / openspec CLI，无新增外部依赖。
- 分发型 skill（默认随 CLI 分发），任何 andops 目标项目可用；消费方为人工决策，报告亦可被 and-env-tidy / and-feature-discard 引用。
