# Design

## Context

三处读取面各自缺一格，且缺的方式不同（动机见 `proposal.md` — Why）：

- `skills/_shared/worktree_inventory.py` 只枚举**本机** git 事实（`git_worktrees` / `feature_branches`）与**目标机工作树**（经 `worktree list` 求差在消费方做），没有目标机 bare 仓的 ref 面。
- `skills/_shared/dsh_sessions.py` 的 `build_sessions` 把 `archived is True` 直接丢弃 —— 归档态在宿主账里是**可恢复的终态**，但在盘点面等于不存在。
- `git stash` 是仓库级状态，既不属 worktree 也不属分支，现有契约没有任何字段承载它。

约束：

- 全部为**只读**枚举；`skills/_shared/references/safety-redlines.md` 的删除通道与强度不变，本 change [禁止] 新增任何写动作。
- 盘面失败必须**可与空集区分**（`F-28` 的教训：降级时把空集当真实空集）。
- 目标机坐标取自机器声明面（指针 `./norms/AGENTS-deploy.md` §五 / §九），不在此写死。
- 产物 [禁止] 写死计数（数量随轮次变化），一律「按现值核对」。

## Goals / Non-Goals

**Goals:**

- 三类对象能进入盘点 JSON，且「被工作树占用 / 无工作树已合并 / 无工作树未合并」「可删归档会话」「stash 及可否还原」可机械判定。
- 三类对象能进入治理报告与废弃候选的**稳定小节**，使「没清」与「不存在」可区分。
- 五段跨 skill 近重复收敛为单一正文，SKILL 只留钩子，降低四处漂移。

**Non-Goals:**

- 不删除任何对象（含 stash、归档会话、目标机分支 ref）；不新增删除通道或授权档位。
- 不改 `worktree_classify.py` / `worktree_gate.py` 的判定与门禁语义（本 change 只加**观测**，处置仍归既有引擎与 skill）。
- 不改 `norms/` 正文；不改部署域入口与 ns / 镜像派生。
- 不解决 `F-51`（C 表 `archived` → `deleted` 的记账回写），只在报告口径里标注边界。

## Decisions

**D1 三类由「字段投影」而非「三个数组」承载。**
`target_branches` 每行带 `worktree_attached` + `merged_to_master`，三类由二元组投影得出（`attached` / `!attached && merged` / `!attached && !merged`）。
理由：一份真相，避免三个数组与 `for-each-ref` 结果三处漂移；报告侧只需过滤。
替代：拆 `attached_branches` / `orphan_merged` / `orphan_unmerged` —— 拒，第三个类名事实上是前两个的补集，重复维护。

**D2 失败语义用 `null` + `*_source`，不用 `[]`。**
`target_branches_source` ∈ `observed` / `unobserved:<reason>`；未观测时 `target_branches: null`。
理由：与 `F-28` 对齐 —— 空集是事实，未观测是记因；报告侧据此写「未观测（原因）」而不是「空集」。
替代：沿用 `[]` + `source_reasons` 旁注 —— 拒，消费方极易误读为「已清理干净」。

**D3 `dsh_sessions` 单次扫描、双出口。**
抽出内部 `_scan(project_dir)` 一次遍历产出 `(top_level, archived)`；`build_sessions` 保持返回 `(sessions, reasons)` 不变，新增 `build_archived_sessions(project_dir, home=None)` 返回 `(archived_sessions, reasons)`。
理由：目录扫描与 zstd 首帧解析是同一份 I/O，不能为新增出口付两遍；`build_sessions` 的既有调用方（`worktree_inventory.py`）零改动。
替代：给 `build_sessions` 加第三返回值 —— 拒，破坏既有索引式调用与测试。

**D4 stash 的「可由 git 还原」用可达对象集判定。**
对每条 stash：`git stash list` 取 ref 与 message，`git show --name-status <ref>` 取改动文件面；对每个文件现算 blob（`git rev-parse <ref>:<path>` / `git hash-object`），与 `git rev-list --objects --all` 的可达集合比对。
理由：`skills/_shared/references/safety-redlines.md` §三 的判据是「内容可由 git 还原」，可达对象集是它的机械投影；与 2026-11-16 废弃轮实际采用的定谳口径同源（可复核）。
替代：只列 `git stash list` 文本 —— 拒，无法回答「删了会不会丢」。

**D5 三个小节的落点与稳定性。**
插入位置：`## 已合并载体残留（无主）` 之后、`## 生命周期对象清单` 之前；稳定名 `## 目标机分支残留（无主）` / `## 已归档会话（可删候选）` / `## stash 残留`；空集 [必须] 落一行说明，[禁止] 省略小节。
理由：与既有三个契约小节同层聚集（交接面），消费方可按名取；只增不改，存量报告不受影响。
替代：并入 `## 已合并载体残留（无主）` 的表格 —— 拒，列语义不同（分支 ref 无「未收敛项」、会话无 SHA），混表会破坏既有的「禁改列语义」纪律。

**D6 tidy 的盘点委托改「复用优先、缺失自跑并记因」。**
解析顺序：最近一份 `dev-notes/analysis/<YYYYMMDD>-worktree-audit-*/report.md`（按目录名排序 + 头部标识校验，[禁止] 用 mtime）→ 命中则复用并在报告 `数据面` 行记 `inventory_source=reuse:<路径>`；未命中则自跑 `worktree_inventory.py` 并记 `inventory_source=self-run:<reason>`。
理由：规则与实态对齐 —— 现状是两轮都直接跑引擎，「无报告即停」名存实亡；而不加约束地复用又会吃过期快照（tip 漂移）。
替代：保持「无报告即停」—— 拒，会让 tidy 在无审计轮的常规治理里不可用。

**D7 五段收编到一份新正文，安全红线只留指针。**
新增 `skills/_shared/references/closeout-orchestration.md` 承载：门禁三件套（入口 / 前置 / 迭代↔change 双向一致）、长动作异步、内容面审计路由、标准驱动、与共享模块的协作边界；每份 SKILL 各留一行钩子 + §锚。安全红线**不搬**：正文仍在 `skills/_shared/references/safety-redlines.md`，SKILL 只留指针。
理由：红线是安全地板（有「永久」语义），搬进编排正文会制造第二个权威；四段编排事实是可复用的流程知识。
替代：把五段全并入 `safety-redlines.md` —— 拒，安全地板会被流程细节稀释。

**D8 计数纪律。**
三份 artifact、模板与标准中 [禁止] 出现「固定条数」作为判据；观测快照可引用但 [必须] 标日期与「按现值核对」。验收一律写成结构性断言（如「三类投影之和 = `target_branches` 行数」）。

## Risks / Trade-offs

- **[目标机不可达或 ssh 慢] → 单次连接（`BatchMode` + `ConnectTimeout` ≤ 10s）、只取 `refs/heads`；失败记 `unobserved:<reason>` 并继续其余对象**，不阻塞治理链。
- **[bare 仓分支多导致枚举变慢] → 只跑一条 `for-each-ref` + 一条 `worktree list --porcelain`，祖先判定在**本机**对象库做（不逐条 ssh `merge-base`）**；能显著减少往返，代价是依赖本机已 fetch 的对象。
- **[本机缺对象 → 祖先判定不可得] → 记 `merged_to_master: null` + `undecidable` 原因，[禁止] 默认 `false`**（与 fail-closed 一致）。
- **[会话标题泄露敏感信息] → 报告只落 id / title / 目录 / 大小**；title 本身是宿主可见面，不额外展开正文。
- **[新增「可删候选」被误读为授权] → 小节标题写明「可删候选」，标准同步声明：候选 ≠ 授权，仍按 `skills/and-feature-discard/references/discard-standards.md` 的逐对象授权与复验执行**。
- **[模板增小节破坏既有消费方] → 只增不改；既有三个契约小节的名称、列语义、位置全部不动**。
- **[收编导致 SKILL 丢失硬约束] → 每份 SKILL 保留钩子行 + 指向 §锚，并用 `check_skill_contracts.py` 断言钩子存在**。
- **[F-51 未解] → 本 change 只产候选、不删；`archived → deleted` 的 C 表记账仍在台账 F-51 名下，报告中标注为已知边界**。

## Migration Plan

无数据迁移。落地顺序（每步可独立回滚）：

1. 引擎（`worktree_inventory.py` / `dsh_sessions.py`）与单测 —— 只增字段与函数，旧调用方零改动。
2. `inventory-contract.md` 的输出结构与降级三态 —— 让字段有契约依据。
3. 报告模板三小节 + 填写规则。
4. `governance-standards.md` / `discard-standards.md` 候选来源同步。
5. 四份 SKILL 的五段收编与 tidy 委托口径。
6. 下一轮 `and-env-tidy` 实跑，产出首份含三小节的报告。

Rollback：`git revert` 上述提交即可（纯读取面增量，无外部状态变更）。存量报告不回改。

## Open Questions

- 目标机分支枚举结果是否要落 `evidence/` 快照（而非每轮现采）——可延后，不影响字段与验收。
- stash 若出现多父（非常规 stash），当前判据按单父处理；遇多父记 `undecidable` 即可，待真实出现再定。
