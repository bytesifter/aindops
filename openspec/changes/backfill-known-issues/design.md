# Design：backfill-known-issues

## Context

见 `proposal.md`「Why」。影响方案取向的现状：

- 问题表首版由 `record-known-issues` 建立（13 行），其设计记录在该 change 的 `design.md` D2；该 change 已实现但**未归档**，工件仍可 amend。
- 研判依据：前天 7 条问题全部记在 `closeout-chain-gaps`（21/22，未归档）；其中 5 条已真实交付，3 条残项已入表，余 3 条（本 change 处理）既无表行也无动作。
- 存量分支实测：远端 `origin/feature/*` 跟踪引用 **115** 条；本地 `feature/*` 5 条。
- 内容面路由实测：两个收口 skill 只写 `article` / `norm` / `design` / `mixed` 四档；`and-implementation-audit` / `and-upstream-audit` 全仓未被任何收口 skill 提及。

## Goals / Non-Goals

**Goals：**

- 让问题表覆盖「落地前存量」：13 → 16 行，编号连续、状态合法。
- 保持两处一致：`docs/roadmap.md` §7.1 与 `record-known-issues/design.md` D2 逐行相同。
- 给 `F-14` / `F-15` / `F-16` 明确去向或复议触发点，使它们不再只是散落在 change 里的残项。

**Non-Goals：**

- 不修任何一条（修 `F-14` = 改路由映射与内容面取值；修 `F-15` = 批量回收运维；均属各自 change）。
- 不调整内容面取值闭集、不动 `norms/` 与 skill 标准。
- 不新增台账/目录（沿用 `record-known-issues` 的落点判据）。

## Decisions

### D1 只回填、不修 —— 单主题

本 change 的主题是「记录回填」，不是「智能化补全」或「分支回收」。三条问题的修复跨两个主题（路由映射 / 批量运维），按 `norms/AGENTS-openspec.md` §二 单主题要求，修复必须各自立 change；本 change 只负责让它们**有账**。

### D2 新增三行的取值

| 编号 | 问题 | 证据（短指针） | 影响 | 状态 | 去向 |
|---|---|---|---|---|---|
| F-14 | 内容面路由缺 `and-implementation-audit` / `and-upstream-audit`，且未记录是有意排除还是漏接 | `and-feature-qualify/SKILL.md:61`、`and-feature-admit/SKILL.md:56` 仅含 article/norm/design；`norms/AGENTS-docs.md:138` 取值闭集无对应面 | 「不够智能」仅闭环一半：实现/上游两类内容仍无审计编排 | 待修 | `complete-content-face-routing`（拟立） |
| F-15 | 已合并的存量远端分支无 skill 承接批量回收（`origin/feature/*` 115 条） | `git branch -r` 实测；admit 只删本次、discard 只收未合并 C 类、env-tidy 管本地与目标机残留 | 分支只增不减，远端仓库持续膨胀 | 待修 | `reclaim-merged-branches`（拟立） |
| F-16 | 「本地跑测试是否合规」的论证未留痕（原论据「本地只有 agent 运行时」已从规范消失） | `norms/` 检索该论据 0 命中；结论由 `carrier: local` 正名隐含给出 | 后人无法复述该结论的依据，改动载体语义时易反复 | 暂缓 | 复议触发点：下次改动 `carrier` 语义时 |

### D3 两处一致：表 + 设计记录

- `docs/roadmap.md` §7.1 是**记录本体**；`record-known-issues/design.md` D2 是**首版设计记录**（含列语义与状态闭集的定义上下文）。
- 只在**表**里新增行、在 D2 里同样追加三行即可，**不复制判据正文**（列语义仍只由 `record-known-issues` 的 D3 定义，本文件指针化引用）。
- 若 `record-known-issues` 已归档导致其工件冻结，则按 `proposal.md` 风险条：只改表并在表内注记「设计记录随之冻结」，不做跨工件改写（tasks 2.1 判定）。

### D4 `F-16` 用 `暂缓` 而不是删除

问题本身（论证缺失）成立，只是当前不处置；`暂缓` + 复议触发点既保留事实，又不制造噪声。删除会丢掉「这个结论曾被论证过、但论证没留下」这一信息。

## Risks / Trade-offs

- [改动另一 change 的 design.md 破坏其「已实现」的完整性观感] → 该 change 未归档，amend 合法；若已归档则改为只改表（D3 已给分支）。
- [表继续增长，行数与设计记录越走越散] → 每次回填都强制两处同步（本条写进任务验证）；累计到约 20 行后按 `record-known-issues` D6 的折叠策略处理，不在本 change 展开。
- [`F-14` 可能其实是「有意排除」] → 记录里写明两种可能，修复 change 立项时先回答「是有意还是漏接」再动手；本 change 不预判。

## Open Questions

无。三行的取值、去向、暂缓触发点均已定。
