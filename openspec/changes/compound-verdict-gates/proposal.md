# Proposal

## Why

现行"完成度 / 处置"判定把**一元状态当成一票否决**，造成两类僵局：

1. **门禁僵局**：change 只要有任一未勾任务（尤其"归档后才有结论"的任务），`and-verify` 前置门禁与 `and-integrate` 归档门控就硬拦，feature 既出不去、change 也归档不了（死锁）。
2. **回收僵局**：治理处置里"change in-progress"一票否决，导致**已合并 master 的 feature 分支永远回收不了**（积灰）。

而事实上：`openspec` 本身不区分任务阶段，`openspec archive -y` 对未完成任务只警告不拦——**硬拦全部来自我们自己的两处门禁**。仓库历史也表明"归档阶段任务"是既有写作惯例（多个 archive change 带未勾任务归档）。因此应把"一票否决"改为**复合判定 + 人判**。

## What Changes

- **`and-verify` 前置门禁**：未完成任务 → **列出清单 + 交人判**（apply 没做完=停 / archive 阶段=放行），不再机械硬停。
- **`and-integrate` 归档门控**：未完成 → 列出 + 人判；**归档组任务 = `openspec archive` 通过即达成**（不再要求全勾）。
- **治理处置复合化**：`worktree_classify` 对"已合并 master + 干净 + change in-progress"**并入会话信号**——会话活跃 → `keep`；会话闲置 → `recycle`（删沙箱+会话，**保留分支**）。
- **共享引擎与契约**：`worktree_merge_check` 完成度只报数、不直接 `allowed=false`；`classify-contract.md` 处置表/判定顺序同步。
- **文档**：`docs/ops-skills-manual.md` 停止纪律措辞同步（如涉及）。

## Capabilities

### New Capabilities
（无）

### Modified Capabilities
（无——本 change 只改 skill 内部 `references/`、共享引擎与契约；各运维 skill 的 spec 是"采用声明+指针"，本不复述行为正文，故无 spec 级行为变更，`.openspec.yaml` 已置 `skip_specs: true`。）

## Impact

- **skills/_shared/**：`worktree_classify.py`（复合格判定）、`references/classify-contract.md`（处置表 + 判定顺序）、`worktree_merge_check.py`（完成度只报数）。
- **skills/and-verify/**：`SKILL.md` + `references/`（前置门禁改"列 + 人判"）。
- **skills/and-integrate/**：`SKILL.md` + `references/`（归档门控改"列 + 人判"；归档组任务达成口径）。
- **docs/ops-skills-manual.md**：停止纪律措辞（如涉及）。
- **.opencode/skills/**：上述镜像同步（`and update` 或等价）。
- **不涉及**：openspec 工具本身、`tasks.md` 格式、分支模型（不引入 dev）、skill 改名、历史报告/归档。
