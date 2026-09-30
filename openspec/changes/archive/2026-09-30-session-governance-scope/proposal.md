# Proposal

## Why

`and-worktree-governance` 的会话处置依赖「挂靠 worktree 对象」的间接模型,导致两类会话不在治理范畴:master worktree 上的会话被整个 master 对象连带保护(即使闲置超过 `session_idle_days` 也永不回收,过度保护),而游离会话(directory 为空或不属于任何 git worktree)没有任何处置分支,既不回收也不保护(漏网)。会话闲置回收只对「挂在 feature/游离 worktree 对象上」的会话生效。

## What Changes

- 会话成为一等治理对象:新增两类纯会话治理对象——**master worktree 非当前会话** 与 **游离会话**(无有效 worktree 归属),按会话闲置时间驱动处置(闲置超 `session_idle_days` → 回收,活跃 → 保留)。
- 新增「纯会话回收」动作:只执行 `opencode session delete`,不删除任何 worktree/分支;**豁免「先固化后回收」前提**(只删会话不删代码载体,零代码损失)。现有 recycle(删沙箱+会话、保留分支)仍保留先固化前提。
- 当前会话保护从目录级升级为**会话 id 级**无条件保护(即使闲置超阈值也保留,防止治理自删入口)。
- 游离会话判定口径统一:directory 为空,或不属于任何 git worktree,均视为游离会话,纳入治理。
- 修复 master 会话的 first-wins 可见性问题:master 上多个会话各自独立成行,不再只有第一个可见。
- 会话删除不可逆纪律与「git 拒绝即停」纪律延续到纯会话回收。

## Capabilities

### New Capabilities

无(不引入新能力,行为变更落在既有能力上)。

### Modified Capabilities

- `and-worktree-governance`:新增「纯会话治理范畴」需求——master 非当前会话与游离会话纳入会话闲置驱动的治理,纯会话回收豁免固化前提,当前会话按会话 id 无条件保护。

## Impact

- **共享引擎**(`skills/_shared/`):
  - `worktree_classify.py`:新增会话对象循环(master 非当前 + 游离),读 `gate.current_session` 做会话 id 级保护;master worktree 对象不再吸收会话处置。
  - `worktree_inventory.py`:游离会话定义扩展至空 directory;会话增加类别标记(master / orphan / 挂 worktree)。
  - `worktree_gate.py`:自保护元数据与执行链路对齐(如需要)。
  - `references/*.md` 三份契约文档同步。
- **行为契约**:`openspec/specs/and-worktree-governance/spec.md` 新增需求与场景。
- **治理规范**:`norms/AGENTS-worktree-governance.md` 补充会话分类与固化豁免口径。
- **skill 定义**:`skills/and-worktree-governance/SKILL.md` Step 6 新增纯会话回收动作与报告标注。
