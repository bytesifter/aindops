# Design

## Context

`and-worktree-solidify` 固化链当前四步中三步（提交/落分支/推送）设「确认后执行」门禁，仅合并默认执行，一次固化需 2-3 次确认。用户反馈确认过多、提效不足，明确要求「只要没有异常，就不应该停止下来」。动机见 proposal.md - Why，行为契约见 specs/and-worktree-solidify/spec.md。前置依赖：`and-worktree-solidify` 由 `restructure-worktree-skills`（complete 未归档）引入，归档后进入主 specs，本 change 的 MODIFIED delta 以其 requirement header 为基线。

现状约束：
- `restructure-worktree-skills` delta 的 requirement header：依赖 analyze 前置盘点 / 单 worktree 作用域限定 / 提交未提交工作 / 落分支经用户确认 / 合并主干默认直接执行 / 推送远端 / 固化收尾链。
- `skills/and-worktree-solidify/SKILL.md` 的确认纪律散布于 description、Step 1/2/4、§交互式确认纪律。
- 固化链四步均为低风险可逆操作：提交/落分支/合并本地可回退（`git reset`/`reflog`/`branch -m`）；推送的是 `feature/*` 短分支，可 `git push origin --delete` 撤回。

## Goals / Non-Goals

**Goals:**
- 固化链无异常时连续执行、零确认停顿，一次固化仅输出汇总报告
- 停止条件收窄为「仅异常」：合并冲突 / merge-tree 报错 / git 命令失败 / 调用者显式中断
- 可跳过步骤保留条件性（无改动跳过提交、已有分支跳过落分支）
- commit message / 分支名改为自动生成 + 执行 + 事后可改

**Non-Goals:**
- 不改 `and-worktree-analyze`（只读盘点，无确认需求）
- 不改 `and-worktree-cleanup`（删除类操作，删除不可逆，仍保留逐写确认——与固化链的低风险性质不同）
- 不做「执行前汇总确认」的一次性确认门（用户明确要彻底流畅，甲方案）
- 不清理既有主 spec 中 `and-worktree-manage`（旧能力随 `restructure-worktree-skills` 归档处理）

## Decisions

### D1 无异常不停止：四步全默认执行

固化链四步（提交/落分支/合并/推送）在无异常时连续执行，移除全部「确认后执行」门禁。

**理由**：与 design 既有 D5「合并默认直接执行、冲突才探索」的原则一致，并将该原则推广至整条链；「无异常不停止」是清晰可判的执行原则，优于「这步确认那步不确认」的混合策略；用户已确认彻底流畅（甲）。

**备选**：保留推送一处确认（乙）——推送是唯一不可逆操作；但推送对象为 `feature/*` 短分支、可删除撤回，且用户明确选择甲。否决乙。

### D2 停止条件：仅异常

停止条件收敛为四类：`git merge-tree` 预判冲突、合并产生冲突、任何 git 命令失败（commit/merge/push 报错）、调用者显式中断。

**理由**：这些是真正需要人决策或无法自动恢复的情形；「无异常不停顿」把确认价值从「步骤仪式」移到「异常兜底」。

### D3 可跳过步骤：条件性流程非异常停止

提交在无未提交改动时跳过、落分支在已处于分支时跳过。

**理由**：用户明确「已有分支就不该新建分支」；跳过是流程的自然分支（`if`），不是停止（`stop`），与「无异常不停止」不冲突。

### D4 commit message / 分支名：自动生成 + 事后可改

AI 按规则自动生成 message 与分支名并直接执行，执行后报告给用户；不满意可 `git commit --amend` / `git branch -m` 修改。

**理由**：移除确认门后语义把关从「事前确认」改为「事后可改」，符合流畅度要求；分支名规则（AGENTS-project.md §5.3 `feature/<kebab-case 动词短语>`）与 branch-naming 契约不变。

### D5 前置归档依赖：restructure-worktree-skills

本 change 的 MODIFIED delta 依赖 `and-worktree-solidify` 进入主 specs（由 `restructure-worktree-skills` 归档同步）。

**理由**：主 spec 尚是旧 `and-worktree-manage`；不归档则 MODIFIED header 匹配不到，archive 会拒绝。归档先行，本 change 的 delta 在其后应用。

## Risks / Trade-offs

- [推送默认执行误推] → 推送对象为 `feature/*` 短分支（AGENTS-project.md §5.3 合并后回收），可 `git push origin --delete` 撤回；不触碰 master
- [移除确认后 message/分支名不合预期] → 事后可改（amend / branch -m），成本低；skill 报告含实际值供人 review
- [「无异常不停止」与 cleanup 的逐写确认不一致] → 固化链为低风险可逆操作、cleanup 为不可逆删除，语义不同，属设计内取舍
- [前置归档未完成导致 archive 拒绝] → 本 change tasks 含归档前置说明；归档后验证 MODIFIED 匹配

## Migration Plan

1. 归档 `restructure-worktree-skills`（使 `and-worktree-solidify` 进入主 specs，移除旧 `and-worktree-manage`）
2. apply：改 `skills/and-worktree-solidify/SKILL.md`（description、Step 1/2/4、确认纪律段）
3. 归档本 change：delta 应用到主 spec `and-worktree-solidify/spec.md`
4. 回滚：git revert 相关提交；skill 行为以 SKILL.md 当前版本为准

## Open Questions

无——彻底流畅（甲）、可跳过步骤、停止条件收窄、前置归档均已确认。
