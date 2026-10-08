# Design

## Context

见 `proposal.md` - Why。约束（来自本仓既有设计）：

- 三件套按**场景**（执行入口 × 职责）切分，能力可共享（`skills/_shared/`）；模式（`profile`、`only`）只可改「证据强度 / 范围 / 严格度」。
- `safety-redlines.md` 明文：「永久生效，`[禁止]` 随档位（profile）放宽」。
- `and-tidy` 的不变式：只删「已合并 master + 干净」的对象，`[禁止]` `git branch -D` / `--force`——即**从不使一条提交不可达**。
- `and-tidy` 报告落 `dev-notes/governance/<ts>.md`，设计上「独立于被删会话存在」。
- skill 行为正文在 `skills/<s>/references/`；`openspec/specs/<s>/` 只留采用声明与指针。

## Goals / Non-Goals

**Goals:**

- 给「已判无价值且未合并」的迭代对象一条**受控废弃**路径（确认链 + 审计 + 红线）。
- 修正「已合并但被 `git branch -d` 误拒」的分支删除姿势，不用 `-D` / `--force`。
- `and-discard` 与 `and-tidy` 边界清晰：同 master 入口，硬顺序于其后，候选来源为 tidy 报告。

**Non-Goals:**

- 不改 `skills/_shared/*.py` 判定逻辑（不新增处置类型；discard 复用 inventory / 报告产物）。
- 不自动移除未合并分支（永远人拍板）。
- 不做快照 / 墓碑（本次决策：直接丢弃；能力层可留后续扩展点，不实现）。
- 不处理已合并对象的删除（归 `and-tidy` / `and-admit`）。
- 不做生产发布 / 远端仓库治理。

## Decisions

### D1 新增 skill `and-discard`，不做 `and-tidy` 模式

- **理由**：discard 唯一的新动作是「删未合并分支/远端」——即**允许丢提交**；它必须 (a) 逐对象阻断等人工，(b) 放松红线。而合法模式 `[禁止]` 跨红线，tidy 的模型又要求「连续执行、少用阻断」。跨红线的变化只能是**场景**（自带另一条红线），不能是模式。
- **备选**：`and-tidy --mode discard`（省一个 skill，但破「红线不随模式放宽」这条体系级规则，代价大于收益）；纯 CLI 程序（discard 需 AI 语义判断「是否已被 master 取代」，纯机械不够）。

### D2 入口与硬顺序

- 入口 = **master worktree**（与 `and-admit` / `and-tidy` 同层，`git -C` 定向）。
- **硬顺序**：候选只来自 **最近一份 `and-tidy` 治理报告**；无 tidy 报告 → 停、提示先跑 `and-tidy`。
- 报告定位：取 `dev-notes/governance/` 最新且头部标识为 `and-tidy` 产的报告（该目录混有 `and-admit` 报告）；若当前上下文已有 tidy 贴出的报告链接，用它精确定位。
- **报告 = 菜单，非通行证**：删除前对每个对象**复验实时状态**（`merged_to_master` / `dirty` / 远端 ref），与报告不符 → 停、重报。该复验也消化「报告过期」风险，故不设报告保鲜期。

### D3 已合并分支的删除姿势（tidy + admit 共享）

- 现象：`git branch -d` 在分支配有 upstream 时按 **upstream** 判「是否全并入」，上游分叉/落后即拒——即使该分支**已并入 master**（活样本 `feature/deploy-monitoring-init`：`merge-base --is-ancestor` 通过，`-d` 因领先上游 1 被拒）。
- 姿势：对象**已证并入 master** 时，先探上游、有则 `git branch --unset-upstream <b>`，再 `git branch -d <b>`（此时 git 判据回退为 HEAD = master）。
- **安全**：`-d` 仍在把关（未合并 → 仍拒 → 停），红线本体不变；`origin/feature/<b>` 提交仍在远端，不因本地删分支丢失。
- **备选**：证 merged 后用 `-D`（需改红线措辞，放弃）；`git update-ref -d`（绕过全部守卫，更差）。
- **落点**：`and-tidy/references/governance-standards.md` §四 兜底、`and-admit/references/integration-standards.md` §四 均改用该姿势（两处同坑）。

### D4 `and-discard` 的对象与动作

- 对象（一个迭代可含多者）：本地 worktree / 本地分支 / 远端分支（`origin/feature/<b>`）/ 会话 / seed 派生（目标机 worktree + ns + 镜像 tag）。
- 流程：读报告候选 → **逐对象归纳**（主要内容 + 删丢什么 + 是否已被 master 的 change 取代）→ 人挑选 → 复验 → 受控删除 → 报告。
- 已合并对象 `[禁止]` 由本 skill 处理（归 tidy/admit）；本 skill `[禁止]` 自主发现并删除。

### D5 破坏性红线（与三件套并列，写入 `safety-redlines.md`）

- `[禁止]` 自主发现并删除；候选必须来自 tidy 报告。
- `[必须]` 逐对象人工授权（对象 + 理由），删除前展示丢失清单。
- `[必须]` 远端删除单独确认（本地先行、远端后置）。
- `[禁止]` 触碰已合并对象。
- `[必须]` 删前复验对象当前状态与报告一致，不一致即停。

## Risks / Trade-offs

- [报告为 markdown，解析脆] → 只按头部识别产家 + 逐对象复验实时状态兜底；不复用报告里的动作结论。
- [`--unset-upstream` 在无上游时报错] → 先探 `%(upstream)`，有才摘。
- [远端删除不可逆且无 git 守卫] → 单独确认、后置执行。
- [误删当前会话所在 worktree] → 排除当前会话（同 `and-tidy` 规则）。
- [消费方副本未同步导致新旧契约混用] → 落地后跑 `and update`，以 `check_skill_copy_sync.py` 守护。
- [tidy「只溢出不删除」使未合并分支永久堆积] → 正是本能力的存在理由（人工泄洪口）。
