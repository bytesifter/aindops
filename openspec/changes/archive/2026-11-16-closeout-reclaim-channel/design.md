# Design

## Context

现状的三段活锁与判据文本位置：

- 判据正文在 `skills/_shared/references/safety-redlines.md` §三：「会话 / 工作树删除前 [必须] 证明其内容可完全由 git 还原。可判定口径（三条全满足才可删）：① 无未跟踪文件；② 每个修改文件的工作区内容等于某 ref 可达的 blob；③ 被删除的文件在 HEAD 中受跟踪。」
- 回收侧投影在 `skills/_shared/references/reclaim-contract.md` §二（判据表：「本地工作树 / 目标机工作树 = 内容可完全由 git 还原（三条）+ 删除终态四项核查」）与 §三（四态账）。
- 消费方：`skills/and-feature-admit/SKILL.md` 的「合并后回收获分支生命周期临时对象」、`skills/and-feature-discard/references/discard-standards.md` §五「乙档删除序列（已合并载体，无损）」。

约束（本 change 不能违反的既有边界）：

- `git worktree remove` 是唯一合法载体动作，`--force` / `-D` 全面禁止（`and-feature-discard` 甲档未合并对象例外）。
- 目标机「git 归 skill（base clone / fetch / worktree 建删）」，`[禁止]` skill 操作目标机**非 git 文件**；集群侧仍只读。
- 判据正文单一权威：`safety-redlines.md` 定删除前置判据与终态核查，`reclaim-contract.md` 定判据表与四态账投影，`lifecycle-object-contract.md` 定对象 / 动作 / C 表。其余处只许写指针（`AGENTS.md` §六.7 / §六.4 引用方向条件）。
- 同批 change 的边界：盘点枚举与报告小节归 `closeout-residue-surface`；qualify / admit 两份标准正文的编排化归 `refactor-closeout-standards`。本 change 只动**判据与删除通道**。

## Goals / Non-Goals

**Goals:**

- 让「已合并 + 内容可还原」的工作树有**一条合法、可审计、零丢失**的删除路径，断开 admit → discard → tidy 活锁。
- 判据从「文件存在性」改为「内容可还原性」，并把忽略文件纳入判定（当前盲区）。
- 把 `--force` 禁令的判据从「合并状态」改为「是否跳过内容判定」，使白名单清理名正言顺、而 `--force` 仍全面禁止。
- 删除路径收敛成三条通道，判据正文只在两处权威文件，消费方只写指针。

**Non-Goals:**

- 不改盘点枚举、报告小节与候选来源（归 `closeout-residue-surface`）。
- 不重写 qualify / admit 两份标准正文的编排化与豁免语义（归 `refactor-closeout-standards`）。
- 不引入第五种回收态，不放宽「已合并对象的派生残留只经入口回收」。
- 不在本 change 内执行任何真实删除；tasks 是计划。

## Decisions

### D1 判据①改写为「无不可还原内容」，并同步改写判据③

判据①从「无未跟踪文件」改为「无**不可还原**内容」；判据③从「被删除的文件在 HEAD 中受跟踪」改为「每条被删内容都有 ref 可达的落点（`HEAD` 受跟踪，或满足 ① 的可还原证据）」。不同步改③的话，「清理未跟踪件」永远过不了「被删文件在 HEAD 中受跟踪」，规则自相矛盾。

逐件判定 [必须] 产出两条证据之一（**按强度降序**，优先取强证据）：

1. `same-path-equal`：`<ref>:<同路径>` 存在且 `git hash-object <file>` 与该 blob 相等（最强：路径语义也一致，属「过期副本」）；
2. `blob-reachable`：该 blob 出现在 `git rev-list --objects --all` 的可达对象集内（内容不丢，但路径语义可能已变，如落点迁移 / 写坏目录名）。

**忽略文件 [必须] 一并判定**（`git status --porcelain --ignored` 取 `!!` 项），理由是实测（见 D3 spike 3）：只含忽略文件的现场 `git worktree remove` 会**直接成功并把忽略文件连带销毁**，判据不覆盖就是静默丢件。

否决的替代方案：
- 保留①、另开「白名单豁免」：两套判据并存，消费方必然只读其一，漂移风险高于收益。
- 直接允许 `worktree remove --force`：`--force` 跳过判定，等于把「可还原」降格为「人认为可还原」，与本 change 目标相反。

### D2 `--force` 禁令按「是否跳过内容判定」收窄（解释性收窄，不是放宽）

禁令的本意是「不得绕过内容可还原性判定」。据此分两类：

- **白名单驱动**的 `git clean -fd -- <路径>` / `git restore -- <路径>`：**先逐件判定、再定向动手**，路径集来自取证结果并落报告，不构成跳过判定 → 不属 `--force`。
- `git branch -D` / `git worktree remove --force` / `push --force`：跳过判定 → 仍全面禁止。

配套硬约束（写成判据正文）：`[禁止]` 使用 `git clean -x`（会把忽略文件一并清掉，绕开 D1 的忽略文件判定）；`[禁止]` 用 `rm` / `Remove-Item` 等非 git 手段代替；白名单 [必须] 逐条来自逐件取证，[禁止] 用手写通配或目录级猜测。

### D3 删除路径三条通道，且通道 1 的「对齐」被 spike 判定不可行

- **通道 1「已干净」**：无未跟踪 / 未忽略 / 未修改件 → `git worktree remove` → `git branch -d`。
- **通道 2「白名单清理」**（主通道）：有未跟踪 / 已修改件但逐件可还原 → 取证 → `git clean -fd -- <白名单>`（未跟踪）/ `git restore -- <路径>`（已修改）→ `git worktree remove` → `git branch -d`。
- **通道 3「甲档」**：含不可还原件 → 不删，出丢失清单，逐对象人工授权（`and-feature-discard` 甲档）。

**spike 证据（本 change 在 plan 阶段实跑，结论即决策依据）**：

1. **spike 1（指定样本，本地 `dsh-712307ae-1487`）**：分支 `feature/machine-pinning-guard` @ `f0a24373`、已合并、18 件未跟踪（全在写坏的目录名 `D<U+F03A>codeandopsdev-notesgovernance20261114-092523 2/` 下，master 无此路径）。执行 `git merge --ff-only master` → **成功**（fast-forward `f0a24373..f2c85873`），未跟踪件原样保留；**执行后工作区仍脏 18 件**，`git worktree remove` 依旧会拒。结论：对齐动作「能跑通」但**不产生干净工作区**，对可删性零帮助。
   - 副作用与恢复：该 spike 使分支尖端前移到 master 尖端。为避免污染治理报告的 SHA 台账（下一轮 discard 复验会判「漂移」），已在同一目录执行 `git reset --hard f0a24373` 回退；复核 `head=f0a24373`、`branch=feature/machine-pinning-guard`、`dirty=18`，与 spike 前一致；未删除任何文件。
2. **spike 2（忠实复现：同路径、内容逐字节相同的未跟踪件）**：在仓外临时库（提交 1 建 `a.txt`；`master` 提交 2 建 `b.txt`；回到旧分支后手写内容完全相同的未跟踪 `b.txt`）执行 `git merge --ff-only master` → **拒绝**：`error: The following untracked working tree files would be overwritten by merge: b.txt` / `Please move or remove them before you merge. Aborting`，退出码 1，工作区无变化。结论：git 判的是**目标路径是否待写**，**不做内容比对**；「先 merge 对齐成干净」在真实样本上必然失败。
3. **spike 3（忽略文件）**：临时库中工作区只含一个被忽略的 `x.log` → `git status --porcelain --ignored` 报 `!! x.log`；`git worktree remove` **退出 0 且目录连同 `x.log` 一并消失**。结论：忽略文件不阻断移除、但被静默销毁（D1 的覆盖依据）；另测「未跟踪 + 忽略」现场 `worktree remove` 退出 128（`contains modified or untracked files`）。

**因此按预授权 fallback 执行**：原设计的「通道 1 对齐优先」整档退到通道 2 —— 通道 1 只保留「本来已干净」这一退化情形，不再含任何对齐动作；所有「脏但可还原」的对象一律走通道 2。design 层保留本条记录，避免后人重试 merge 对齐。

### D4 目标机侧复用同一通道，边界是「git 载体动作」而非「非 git 文件」

目标机工作树的取证与清理同样按 D1 / D3 执行，经 ssh 直驱目标机 git：`git hash-object`（取证，只读）→ 白名单 `git clean -fd -- <路径>` → `git worktree remove` → `git -C <bare> branch -d`。

边界澄清（写入判据正文）：

- `git clean` / `git restore` / `git worktree remove` / `git branch -d` 属「git 归 skill」的 git 载体动作，**不属**「操作目标机非 git 文件」；
- `[禁止]` `rm` / `Remove-Item` / shell 通配删除等非 git 手段；`[禁止]` `--force`；
- 任一对象 git 拒绝 → 该对象停、记原因，继续其他对象（不阻断整套流程）。

### D5 判据正文单一权威，消费方只写指针

- 判据与通道正文只落在 `safety-redlines.md` §三（前置判据 / 终态核查 / 通道）与 `reclaim-contract.md` §二 / §三（判据表 / 四态投影）。
- `and-feature-admit/SKILL.md` 的回收义务句、`and-feature-discard/references/discard-standards.md` §五 只写「按 §三 通道 1/2 执行」+ 指针，不复述判据。
- 引用方向自检：承载义务的引用必须保证「读 A 即读 B」，故消费方句子用「[必须] 按 `safety-redlines.md` §三 的通道执行」，不在本地重写判据内容（避免第二份判据）；判据正文里不再回指消费方。

### D6 四态账补「对齐可回收」路径，但不新增第五态

`reclaim-contract.md` §三 的四态是闭集（`已回收` / `已不存在` / `不应删` / `失败`）。通道 2 的记账仍落在 `已回收`，但 [必须] 附两个新字段：

- `path` ∈ `clean`（通道 1，无需清理）/ `whitelist`（通道 2，清理后回收）/ `authorized`（通道 3 甲档经授权）；
- `proof` ∈ `same-path-equal` / `blob-reachable`（逐件证据的最高强度）。

「对齐可回收」是**路径标签**而不是状态值，这样既不破坏闭集，又能在报告里区分「直接删的」与「清理后删的」。

### D7 条件性收口：F-53 / F-36 / F-51

三项都有独立触发条件，不满足时记原因跳过、不阻断本 change 的验收：

- **F-53（入口 `prune`）**：`deploy/deploy.sh` 的 usage 与分发闭集无 `prune`。补动词（`prune [--env <env>]`，幂等、以机器侧 registry 画像为输入）后，治理标准的「经入口 prune」才有执行通道。条件：入口未暴露即记原因，不对应用制品做任何直接操作。
- **F-36（`recycle` 误删共享 runner 镜像）**：`recycle` 对含 Running pod 的 ns 判「无引用」。判据改为「运行态 ns 拒收回」+「集群共享镜像保留集（runner 镜像）不进入候选」，并把回归断言落在 `deploy/tests/`。条件：与部署域其他在途改动冲突时，只落判据指针、实现后置并记原因。
- **F-51（C 表 `blocked` 行终态）**：`lifecycle-object-contract.md` 需给出 `blocked → reclaimed/deleted` 的 owner 与触发器（`audit` 发现对象已消失 → `reclaimed`；经授权的 `delete` 完成 → `deleted`），并明确「C 表归档后冻结不回改」与「行状态仍需可推进」的边界：推进写在同一行的 `state` 字段上，不改历史行语义。条件：若与 `closeout-residue-surface` 对会话候选面的改动冲突，以对方为主、本 change 只落 owner 与触发器。

## Risks / Trade-offs

- **白名单漏件 → 安全失败（可接受）**：漏掉一件时 `git clean` 后工作区仍脏，`worktree remove` 继续拒 → 对象停在该轮，不产生误删。代价是需要重取一次证。
- **白名单多件 → 误删（需防）**：白名单必须逐条来自逐件取证并落报告；`[禁止]` 通配、`[禁止]` `-x`。评审时以「报告里的白名单条数 = `clean` 实际移除条数」为复核点。
- **忽略文件是新的判据面**：会把一批「看似干净」的现场（含 `*.log` 等忽略件）从通道 1 拉到通道 2/3，吞吐短期下降；这是把静默丢件换成显式判定，属预期取舍。
- **目标机举证成本**：每对象逐件 `hash-object` 有一次 ssh 往返；批量脚本可摊薄，但对象多时会拉长单轮耗时。
- **与同批 change 的触点**：`integration-standards.md` 的回收段可能被 `refactor-closeout-standards` 改写；本 change 只改 `SKILL.md` 义务句与 `discard-standards.md` §五，若两处冲突以 refactor 的编排结构为准、本 change 提供判据指针。
- **F-36 反向风险**：保留集过宽会让真残留镜像不回收；只加「运行态 ns 拒收回 + 共享 runner 保留集」两项，并以回归固定。
- **spike 已产生一次真实副作用**（通道口径未落地前动了候选尖端），已回退并留痕（D3）；说明「在候选上做实验」本身有台账污染风险，后续 spike 优先在仓外临时库复现（spike 2/3 即如此）。
