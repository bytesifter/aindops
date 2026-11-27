# Proposal

## Why

F-102 登记的单会话双入口收口无明文，本轮复核仍成立：`and-feature-qualify` 入口是**非 master 的当前会话 worktree**，`and-feature-admit` 入口是 **master worktree**；同一个会话切 cwd 能走通，但 admit 侧「本地工作树删除前置 = 所属会话已归档或不存在才可删」在单会话模式下**恒不满足**——该工作树正是本轮执行入口会话创建的，宿主没有「自归档当前会话」通道（自归档会中断本轮 admit）。

后果：每轮单会话收口都产生一个 `blocked-host` 残留工作树，转嫁 `and-feature-discard` 一轮授权；标准既没说这是预期行为、也没说这是缺陷，只能每轮临场裁量（F-102 实证两次报告同款记录）。

口径现状：`integration-standards.md` §五 只有「`不应删（会话未归档）`」一态，`reclaim-contract.md` §三 只写「会话不走本表」，两处都没有「执行入口会话」这一分支。

## What Changes

- **会话前置拆两支**（`integration-standards.md` §五）：
  - `不应删（会话未归档）`：可归档而未归档 → 写交接项，下一轮可收敛；
  - `不应删（会话为执行入口）`：宿主无自归档通道 → **预期态**，C 行 `blocked-host`、保留载体并交接 `discard`，**不计缺陷 / 异常**。
- **编排口径**（同节）：每迭代 [推荐] 两会话（qualify 会话 → admit 会话）；单会话模式在收口报告记「单会话降级」，并接受一个预期残留工作树。
- **契约补源**（`reclaim-contract.md` §三）：`blocked-host` 的两个合法来源 = 执行入口会话（不可自归档）/ 宿主拒绝或通道不可用（现有 tidy 口径同源）。
- 不改四态闭集（`不应删` 仍是合法成功态）、不改 `safety-redlines.md` §三 删除判据（判据本体没变，变的是「不删的因」与口径归属）。

## Capabilities

### New Capabilities

（无——本项目不设 specs，见根 `AGENTS.md` §六.9；`.openspec.yaml` 声明 `skip_specs: true`）

### Modified Capabilities

（无）

## Impact

- `skills/and-feature-admit/references/integration-standards.md`（§五 会话前置两支 + 编排口径）
- `skills/_shared/references/reclaim-contract.md`（§三 `blocked-host` 来源）
- 台账承接：F-102

## 上游引用

- 删除判据与终态核查：`skills/_shared/references/safety-redlines.md` §三（本 change 不改）
- 对象 / 动作 / 阶段 owner：`skills/_shared/references/lifecycle-object-contract.md` §二 / §三
- 四态账与交接：`skills/_shared/references/reclaim-contract.md` §二 / §三
- 宿主会话通道：`skills/and-feature-admit/SKILL.md` 义务段（`archive_session` 直驱与 `blocked-host` 记因）
