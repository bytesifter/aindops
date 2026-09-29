# Design

## Context

治理 skill 现状：classify 对 master worktree 第一优先级 `keep`（`if is_master: keep 自保护`），不看 dirty——master 工作区未提交代码完全不在治理视野内。本项目工作流以「直接在 master 提交」为常态（master 主干大量直接 commit），且存在多个 master 会话指向同一 worktree。动机见 proposal.md - Why。

约束现状（已核实）：
- `inventory.changes` 已含 change 的 `status`（`openspec list --json` 返回 in-progress/complete），无需新增数据源
- `git_worktrees[].dirty` 已由 `probe_worktree_state` 探测，classify 可直接消费
- 治理报告落盘于 `<master worktree>/.and-governance/reports/`，`.gitignore` 未排除该目录（本次设计利用这一点：报告随提交入库）
- spec「master worktree 执行入口」原要求 "SHALL NOT 修改 master worktree 工作区"，本 change 放宽为提交链唯一例外

## Goals / Non-Goals

**Goals:**
- master 工作区脏时，治理具备提交能力（有业务锚点才写主干）
- 提交条件三重门控：master 脏 + 项目级无 in-progress change + 存在终结 change 锚点
- commit message 基于关联 change 主题，治理不臆断写主干
- 治理报告先落盘后随提交入库，成为版本化证据

**Non-Goals:**
- 不引入新的处置值类型（复用 `solidify`，skill 侧区分 master 分支走 M 链）
- 不改 master worktree 目录自身保护（永不清理，仍为执行入口）
- 不处理 change 状态本身（本 change 不改 change 生命周期，只消费其状态）
- 不做"master 残留与某 change 内容匹配"的语义分析（实现复杂、收益低，见 D4）

## Decisions

### D1 判定位置：classify 的 is_master 分支扩展

现状 `if is_master: keep` 直接短路。改为：

```
[is_master]
  +-- 干净 -------------> keep "master worktree 执行入口，自保护"（不变）
  +-- dirty
        +-- 项目存在任一 in-progress change --> keep "迭代在飞，master 不收口"
        +-- 无 in-progress 且存在 complete 锚点 -> solidify（master 标记）
        +-- 无 complete 锚点 -----------------> keep "无 change 锚点，不臆断提交"
```

- 判定数据全部来自 inventory 已有字段：`dirty`（git_worktrees）、`changes[].status`（项目级遍历）
- master 的 solidify 对象加 `master_commit: true` 标记，skill 侧据此走 M1-M3 而非 B1-B4
- **备选**：在 skill 层单独探测 master 脏状态——否决，判定集中在 classify（单一权威），skill 只编排执行

### D2 提交链顺序（先落盘报告 → 提交 → 推送）

master 提交链（skill Step 5 新增 M1-M3）：

```
M0 先落盘治理报告  （把 Step 7 的报告生成提前到提交前）
M1 git -C <master> add -A
M2 git -C <master> commit -m "governance: <关联 change 主题> master 收口"
M3 git -C <master> push origin master
```

- **先落盘后提交**：报告随本次提交入库（spec「治理报告随提交入库」场景），而非滞后一个治理周期
- **备选**：先提交后落盘——报告不进本次提交，下次治理才入库，报告始终 lag；否决
- commit message 基于「关联 change」主题生成（见 D3）

### D3 关联 change 锚点的选取

- 锚点来源：`inventory.changes` 中 `status=complete` 的 change（`openspec list --json` 返回的活动 change 清单；归档 change 不在其中，故以 complete 为终结态）
- 多个 complete change 时取最近终结者（按 `lastModified`，若 inventory 未携带该字段则取清单首个），记入可迭代默认值，不阻塞本 change
- commit message 格式：`governance: <change 主题> master 收口`（主题取 change name）
- **备选**：从 `archive/` 目录取最近归档 change——否决，归档不在活动清单语义内，且活动 complete change 已足以表达"有业务上下文"
- **备选**：master 残留文件与 change spec 主题匹配——否决（Non-Goals），成本高且 master 残留常与任何 change 无直接关联

### D4 提交失败即停（沿用停止纪律）

`git push origin master` 失败 → 停下报告，进入「异常」；`add`/`commit` 失败同理。禁用 `--force`。与现有固化链 B4 推送失败处理一致，不新增例外。

### D5 判定变更的时序一致性

master 提交发生在固化链（Step 5）；报告在提交前落盘（M0）。治理完成后，`git_worktrees[].dirty` 归零，下次治理自然不再触发——无需额外状态管理。若提交后仍有新增改动（治理自身产生的），属后续治理范畴。

## Risks / Trade-offs

- **[风险] `add -A` 会把治理报告目录之外的无关文件带入 master 主干** → 缓解：治理报告目录随提交入库是用户确认的行为（报告进版本库）；`commit` 前可 `git status --porcelain` 展示待提交清单记入报告，人工可事后 `git reset` 拆出
- **[风险] 报告记录提交 hash 的自指问题**（报告要写本次提交 hash，但报告本身要进这个提交）→ 缓解：报告不记录本次 master 提交 hash（记治理会话与动作结果），hash 由 git log 提供，不强行自指
- **[风险] 多 master 会话并发，提交可能混入其他会话未提交内容** → 缓解：master 提交以工作区整体为单位，无法完美归属会话；`git status` 清单入报告留痕，属固有取舍
- **[风险] push master 到远端影响团队基线** → 缓解：触发条件三重门控（脏 + 无 in-progress + 有锚点）已大幅收窄触发面；与固化链推送一致，失败即停；是否推送由调用者确认的治理流程承载
- **[风险] 「关联 change」选取在多个 complete 时语义模糊** → 缓解：取最近终结者，记默认值；commit message 主题化一句话，不满意可 `git commit --amend`

## Migration Plan

apply 顺序：spec delta（行为契约）→ norm §三 固化标准扩展 → `worktree_classify.py` is_master 分支 → `classify-contract.md` 同步 → `SKILL.md` Step 5 M 链 + Step 7 时序 → `report-template.md` 增加 master 提交小节。全部为既有文件增量修改，git 可回滚，无部署/数据迁移。

## Open Questions

- 「最近终结 change」需要 `lastModified` 字段，`inventory.fetch_changes` 目前仅取 name/status；实现时决定是否扩展该字段（不改变 spec 语义，只影响锚点选取精度）
- master 提交的 commit message 是否追加治理时间戳（如 `governance: <主题> master 收口 <YYYYmmdd>`）——纯格式偏好，可延后
