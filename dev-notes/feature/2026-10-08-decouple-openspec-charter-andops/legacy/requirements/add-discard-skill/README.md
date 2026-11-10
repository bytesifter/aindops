# 迭代需求：add-discard-skill

> 本迭代给「迭代退出通道」补齐两件事：**已合并侧**修正被 `git branch -d` 误拒的删除姿势（`and-tidy` / `and-admit`），**未合并侧**新增受控废弃能力 `and-discard`（以 `and-tidy` 报告为候选，逐个归纳交人挑选，复验后删除未合并的迭代对象）。
> 本文件是**迭代层需求文档（权威）**；openspec change `add-discard-skill` 的 `proposal.md` / `design.md` 引用本文档（见 `norms/AGENTS-docs.md` §1.8「落地层引用迭代层文档而非替代」）。
> 最后更新：2026-10-08

## 一、概念对齐

- **迭代退出通道**：一轮开发的终局有二——并入主干（`and-qualify` → `and-admit`），或废弃（`and-discard`）。三件套只覆盖前者；后者是缺口。
- **未合并 vs 已合并**：已合并（内容已在 master）对象的删除零数据损失，归 `and-tidy` / `and-admit`；未合并（内容只在分支）对象的删除**会丢提交**，归 `and-discard`（人授权）。
- **报告 = 菜单，非通行证**：`and-tidy` 报告是本轮的候选来源与快照；`and-discard` 删除前 [必须] 对每个对象复验**实时**状态，与报告不符即停。
- **破坏性半边**：`and-discard` 与 `and-tidy` 同 master 入口、共享对象与机械，但它是一条**独立红线**（逐对象人工授权），不是 `and-tidy` 的模式。

## 二、需求清单

| 编号 | 需求 | 归属 | 优先级 | 判据摘要 |
|------|------|------|--------|----------|
| R1 | 新增受控废弃 skill | `and-discard` | P0 | skill 存在，含 SKILL.md + references/，行为标准唯一权威在 references |
| R2 | 入口与硬顺序 | `and-discard` | P0 | master 入口；候选只来自最新 and-tidy 报告；无报告即停；报告=菜单非通行证，删前逐对象复验 |
| R3 | 已合并分支删除姿势 | `and-tidy` / `and-admit` | P0 | 已证并入 master → 先摘上游配置再删本地分支；无 `-D`/`--force`；未合并仍拒 |
| R4 | 破坏性红线 | `and-discard` + `_shared` | P0 | [禁止] 自主发现并删除；[必须] 逐对象授权；远端删除单独确认；[禁止] 碰已合并对象 |
| R5 | and-tidy 溢出行为 | `and-tidy` | P1 | 未合并对象列为 discard 候选（只溢出、不自动移除） |
| R6 | 文档 / 副本 / 登记同步 | 全部 | P1 | 手册、愿景 §五、AGENTS §二 / glossary、`.opencode/` 副本一致 |

## 三、需求详情

### R1 新增受控废弃 skill（`and-discard`）

**需求**：新增 `skills/and-discard/`（`SKILL.md` + `references/`），承载环境收敛的受控废弃能力：以 `and-tidy` 治理报告为候选，逐个归纳主要内容与删除代价，交人挑选，复验实时状态后受控删除**未合并**的迭代对象。

**判据**：`SKILL.md` 含 frontmatter（`name`/`version`/`description` 含反触发/`metadata.requires.bins`）与章节（目标 / 执行入口 / 入参 / 安全红线 / 义务 / 停止 / 标准驱动 / 反触发 / 与共享模块协作边界）；行为标准唯一权威在 `references/`，`SKILL.md` 不复述正文。

### R2 入口与硬顺序

**需求**：`and-discard` 执行入口 = **master worktree**；候选来源 = **最近一份 `and-tidy` 治理报告**（`dev-notes/governance/` 中头部标识为 and-tidy 产的报告）；**硬顺序**——无 `and-tidy` 报告则停、提示先跑 `and-tidy`。报告是菜单非通行证：删除前对每个对象复验实时状态（`merged_to_master` / `dirty` / 远端 ref），与报告不符即停、重报。

**判据**：skill 明写入参/门禁（master + 需 tidy 报告）；references 明写报告定位规则、菜单口径、逐对象复验规则；不设报告保鲜期（由复验兜底）。

### R3 已合并分支删除姿势（`and-tidy` / `and-admit`）

**需求**：`and-tidy` 治理标准 §四兜底、`and-admit` 集成标准 §四 删本地分支，改为「对象已证并入 master 时，先探上游（`%(upstream)`），有则摘上游配置，再 `git branch -d`」；[禁止] `-D` / `--force` 不变；`git` 仍拒绝即停。

**判据**：两处序列一致；`-d` 仍把关（未合并仍拒）；全过程无 `-D` / `--force`；在临时仓库复现「已合并+领先上游」修复前后行为。

### R4 破坏性红线

**需求**：`skills/_shared/references/safety-redlines.md` 新增 `and-discard`（与三件套并列），并定义破坏性授权条款：[禁止] 自主发现并删除（候选必须来自 tidy 报告）；[必须] 逐对象人工授权（对象 + 理由）并展示丢失清单；[必须] 远端删除单独确认（本地先行、远端后置）；[禁止] 触碰已合并对象；[必须] 删前复验状态一致，不一致即停。并为「删已证并入 master 的本地分支」补允许姿势的正名。

**判据**：红线文件含 `and-discard` 与上述条款；`check_no_action_verbs.py` 退出 0（新增行不含非 `[禁止]` 的动作字面量）。

### R5 and-tidy 溢出行为

**需求**：`and-tidy` 对未合并对象（分支 / 其沙箱 / 会话）在报告中列为 `and-discard` 候选（作为候选来源），[禁止] 自动移除未合并分支本身。

**判据**：治理标准 / 报告模板出现「未合并 → discard 候选」表述；未合并分支清理仍被禁止。

### R6 文档 / 副本 / 登记同步

**需求**：`docs/ops-skills-manual.md`（一览表 + 生命周期）、`docs/process-vision.md` §五、`AGENTS.md` §二（如登记）与 `norms/AGENTS-glossary.md`（如需 pointer）同步；`.opencode/skills/**` 与 `.opencode/commands/and-discard.md` 经 `and update` / 标准入口同步。

**判据**：手册含 `and-discard` 行与流程位；愿景 §五 列入；`check_skill_copy_sync.py` 退出 0；`check_norms.py` 退出 0。

## 四、迁移与回滚

- **本仓（andops）**：纯文本改动（skill / 红线 / 文档），回滚 = `git revert`，无数据迁移。
- **外仓（消费方）**：副本经 `and update` 同步；未同步 → `check_skill_copy_sync.py` 拦截（新旧契约混用）。
- **无 BREAKING 代码接口**：`skills/_shared/*.py` 判定逻辑不变。

## 五、引用关系

- 本文档为迭代层权威需求（`norms/AGENTS-docs.md` §1.8）。
- openspec change `openspec/changes/add-discard-skill/` 的 `proposal.md` / `design.md` 引用本文档，不复述需求正文。
- 行为标准权威：`skills/and-discard/references/`（随 skill 分发）。
