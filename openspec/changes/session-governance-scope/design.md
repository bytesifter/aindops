# Design

## Context

`and-worktree-governance` 的会话处置目前是「挂靠 worktree 对象」的间接模型:会话按 `location.directory` 挂到 git worktree 对象上,只有随对象进入 `cleanup`/`recycle` 才被删除。这造成两类真空——master worktree 会话被整个 master 对象(恒 `keep`)连带保护,永不回收;游离会话(directory 为空或不属于任何 git worktree)在 `worktree_classify.py` 中没有任何处置分支。动机与范围见 proposal.md。

关键现状约束:
- 会话删除只经 worktree 对象的 `cleanup`(D3)/`recycle`(R2)两个动作到达,会话不是一等处置对象。
- `worktree_classify.py` 目前没有 `--session` 参数;skill 的 Step 3 管道 `gate --session <id> | classify --stdin` 让 classify 能读到 `gate.current_session`(但当前未读)。
- `worktree_inventory.py` 的 `orphan_sessions` 要求 `directory` 非空,空目录会话完全隐身。
- 规范 `norms/AGENTS-worktree-governance.md` §五要求会话删除前「先固化后回收」;spec「master worktree 执行入口」禁止修改 master worktree 工作区——两者叠加会让 master 会话固化死锁。

## Goals / Non-Goals

**Goals:**
- 会话成为一等治理对象:master worktree 非当前会话 + 游离会话纳入闲置驱动治理。
- 新增「纯会话回收」动作(仅 `opencode session delete`),豁免「先固化后回收」前提。
- 当前会话升级为会话 id 级无条件保护。
- 修复 master 多会话 first-wins 可见性问题(每个 master 会话独立成行)。

**Non-Goals:**
- 不改变 feature/游离 worktree 会话的既有处置(仍挂 worktree 对象)。
- 不执行 feature→master 合并(合并边界不变,仍交审核)。
- 不新增会话相关 CLI 命令,复用 `opencode session delete`。
- 不改动 `session_idle_days` 默认值与 `agents-defaults.yaml`。

## Decisions

### D1 纯会话回收豁免「先固化后回收」前提

纯会话回收只删会话记录,不删 worktree/分支——代码不存在于会话中,删除无代码损失,前提失去意义;且 master 会话的「代码工作」在共享 master 工作区、受 spec 禁止改动,前提字面执行即死锁。因此对纯会话回收豁免前提,直接按闲置判定。现有 recycle(删沙箱+会话、保留分支)删除代码载体,保留前提。

- 备选:不豁免 → master 会话固化永不满足,新规则无法落地(否决)。
- 落点:规范 §五、行为 spec「会话闲置回收」划出豁免。

### D2 当前会话保护粒度:worktree 对象级 → 会话 id 级

现有保护靠 `is_master`(目录匹配),master 会话一旦独立成对象,必须能识别「正在跑治理的会话」,否则当前会话会被当作 master 非当前会话回收。classify 从 stdin 收到的门禁输出已含 `gate.current_session`,直接读取即可,无需改调用链。

- 备选:给 classify 加 `--session` 参数 → 需改 skill Step 3 调用,侵入更大(否决)。
- 落点:classify 读取 `gate.current_session`,`session_id == current_session` → 无条件 `keep`。

### D3 新对象分类与处置态

`object_type = "session"`,仅两类,处置态只有 `keep`/`recycle`(无 solidify/cleanup/pending_merge/stuck):

```
分类判定(每个项目会话):
  1. session_id == current_session          -> keep  (入口保护,无条件)
  2. directory ∈ feature/detached worktree  -> 挂 worktree 对象(现有行为不变)
  3. directory == master_dir (非当前)       -> category=master, 闲置判定
  4. 无有效 worktree 归属(空 / ∉ 任何 worktree) -> category=orphan, 闲置判定
```

- master 与 orphan 分类仅用于报告展示,处置逻辑相同。
- master worktree 对象保持 `keep`(入口),不再吸收会话处置;master 会话全部独立成行,解除 first-wins。
- 落点:classify 新增会话对象循环,在 worktree 循环与 feature 分支循环之后执行。

### D4 游离会话判定口径统一

游离会话 = directory 为空,或不属于任何 git worktree。空目录会话(从未记录 location)当前连盘点都看不见,必须纳入,否则继续隐身。风险为零:无 worktree 即无代码载体。

- 落点:inventory 的 `orphan_sessions`(及 classify 内部按目录归属判断)扩展为含空目录。

### D5 与既有 spec 兼容

纯会话回收不碰 master 工作区,与「SHALL NOT 修改 master worktree 工作区」兼容;不新增对运行中会话的处理逻辑——闲置超阈值的会话视为无活动,`session delete` 若被拒,沿用「git 拒绝即停」纪律停下报告,不使用强制手段。

## 实现架构

数据流与处置动作:

```
gate --session <id> --inventory <gated.json>
  -> classify --stdin --idle-days <N>
     objects = [
       worktree 对象(现有, master 恒 keep),
       feature 分支对象(现有),
       [新] session 对象: master(非当前) / orphan
     ]
  -> skill Step 6:
     现有 recycle:  R1 worktree remove + R2 session delete   (保留先固化前提)
     [新] 纯会话回收: session delete <id>                      (豁免固化前提)
  -> 报告: 回收表新增类别列(master 会话 / 游离会话)
```

## Risks / Trade-offs

- **孤儿会话 time_updated 缺失被当作过期直接回收** → 沿用现有 `session_active` 语义(缺失视为过期);孤儿会话无代码载体,风险低,报告标注「时间戳缺失按过期处理」。
- **运行中会话被误删(理论上闲置>15 天仍在运行)** → 闲置超阈值即视为无活动;`session delete` 被拒则停下报告(拒绝即停),不强制。
- **master 会话回收与当前会话冲突** → 当前会话 id 级保护优先(无条件 keep),保证治理不会自删入口。
- **行为 spec 与实现漂移** → spec delta、规范、契约文档、SKILL 四层同步更新,由本 change 的 tasks 显式覆盖。

## Migration Plan

- 无外部依赖/数据迁移。部署顺序:先落行为 spec 与规范(口径先行)→ 改共享引擎(inventory/classify)→ 同步契约文档与 SKILL → 实测一轮治理验证 master 非当前会话与游离会话进入回收。
- 回滚:共享引擎改动可单独 revert;规范与 spec 属文档,回滚即还原文本。
