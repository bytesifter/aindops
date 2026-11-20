# Design：台账批次派发与关闭归口

## Context

动机见 `proposal.md`「Why」。当前状态与约束（均为实读）：

- 取数机械面在 `skills/_shared/scripts/ledger/ledger.py`：`plan_dispatch` 按 `pick_n` 截断并给「超出取数上限」理由（`:108-112`）；`verify_dispatch_targets` 以**单个 change 名**派生 worktree / branch（`:131-160`），其中分支绑定断言写作 `f"branch {branch}"`（`:153`），而 `git worktree list --porcelain` 实际输出 `branch refs/heads/<ref>` —— 任何已绑定分支的树都会误报。
- `in_flight` 是 `dispatch-plan` 的外部入参（`:195`），无数据时按 `unobserved:<原因>` 降级；台账自身已含 `承接:` 字符串，但无人解析。
- 台账单写者：`AGENTS-docs.md` §1.8 白名单已允许 `and-feature-admit` / `and-env-tidy` / `and-feature-discard` 与台账四 skill 直接更新——admit 写关闭**不需要新增授权**。
- 台账不参与门禁：`dev-notes/issues.md` 文件头与 `_shared/references/ledger-contract.md` §三 均明文；但 qualify 侧标准要求报告写「实施发现 + 待登记清单」（`and-feature-qualify/references/verify-standards.md:174`），admit 侧要求「复核派发项已关闭」（`integration-standards.md:148`），实际形成了依赖。
- 用户裁决（2026-11-20）：① 批次条数由人挑、无硬上限；② 占用记录落两本台账，不新增文档；③ worktree 不强制经 dispatch 建立（dispatch 只是治理快捷方式）；④ 准出 / 准入只须工作树满足规范，台账**存在则必须更新**、不存在不阻断。

## Goals / Non-Goals

**Goals:**

- 一次派发把 N 条（可跨问题 / 需求两本）锁进**一个**迭代、一棵 worktree、一个分支，且 `承接:` 三段在派发时点即为真实值。
- 「这棵树占了哪些工作项」可由台账机械派生，无需宿主盘点、无需人手维护第二份事实。
- 台账参与的语义收敛为「可选输入 + 存在即必更」，消除与「台账不参与门禁」的表述冲突。

**Non-Goals:**

- 不改门禁 `iteration_binding` 与迭代页脚 `change 清单` 声明制——占用记在台账后，门禁不需要第三个断言。
- 不新增台账文件、不改台账列 schema（只收紧单元格格式）。
- 不决定「从未登记的开工物」如何补登记（今日随树蒸发的 3 份 change 定义属该面，另案）。
- 不改 `and-env-tidy` / `and-feature-discard` 的处置语义。

## Decisions

### D1 批次身份 = 「批次日期 + `feat_dir`」派生迭代名

`dispatch` 入参改为 `feat_dir`（kebab-case 主题名）+ `items[]`。迭代名按 `AGENTS-docs.md` §1.8 的布局直接派生 `<YYYY.MM.DD>-<feat_dir>`，worktree `.agents/worktrees/<feat_dir>`、分支 `feature/<feat_dir>`。

- **替代：由 propose 建迭代后回填 `承接` 迭代段。** 否决——派发到 propose 之间存在窗口，台账在窗口内不可机械解析，且要求二次写入同一单元格。
- 代价：迭代名在派发时就被固定，propose 不得再改名（改名即需回填台账）。

### D2 取数不截断，`pick_n` 降为「推荐批次」提示位

`plan_dispatch` 输出全量可派发项（按总分降序），弃选理由只剩「暂缓未触发复议点」与「在途」两类。`priority.pick_n` 仍读取，但只作展示提示（`recommended_batch` 字段），不参与筛选。

- **替代：保留硬上限。** 否决——与「条数由人挑」直接冲突，且「超出取数上限」在无上限语义下是伪理由。
- 代价：人会看到 80 余条同一列表；用「推荐前 N」标注降低选择成本，真实成本（一轮准出要跑 N 份核对）由调用方在报告里写明本轮条数。

### D3 在途从台账派生，宿主盘点降为对账

`in_flight` 改为扫描两本台账 `已派发` / `已立项` 行的 `承接:` 第一段（迭代名）或编号集合得出；显式传入仍保留，作为覆盖 / 覆盖不上的降级口。派生后追加一步对账：`承接` 的 worktree 目录不存在 → 计入 `anomalies`（「台账说占用、树已不在」），不静默当在途。

- **替代：继续由宿主盘点传入。** 否决——2026-11-20 本轮实测为手传空集，等于手工断言「无在途」；宿主不可用时又会退化为 `unobserved`。

### D4 `承接:` 三段严格化，存量两行显式豁免

checker 断言：`承接:` 后按 `/` 拆为 3 段且每段非空；迭代段不得为占位值（`待建迭代` 等）。存量 `承接: 历史`（F-08 / F-09）进豁免清单，逐行白名单而非整表放宽。

- **替代：改为两段（worktree/branch 即可）。** 否决——迭代名既然可派生（D1），保留迭代段才能支撑 D5 的「按承接反查」。

### D5 关闭归口 admit，`and-workitem-close` 退为单件通道

admit 在**变更归档完成之后**执行关闭：按 `承接` 迭代段反查本迭代的 `已派发` / `已立项` 行，逐条移入索引段（依据 = change 名 + merge SHA + 归档路径 + 关闭日），幂等（无匹配行即跳过，不报错），以独立提交 `docs(ledger): close <编号…>` 落库推送。

- **替代：保留独立关闭跳。** 否决——台账与归档事实长期不同步（今日 F-96 已派发两小时无 change 即为该形态的活样本）。
- 代价：admit 多一次台账写；但它已在 §1.8 白名单内，且提交粒度与收口提交分离（`ledger-standards.md` §九 已要求独立提交）。

### D6 台账参与 = 可选输入、存在即必更

- `and-feature-qualify`：不再要求「必须写待登记清单」；改为**若台账中存在指向本迭代的行，则在报告「实施发现」节写这些行的进展**；不存在则记「无台账承接项」。
- `and-feature-admit`：门禁三件套不含台账项；关闭动作按 D5 只在存在承接行时执行。
- `norms/AGENTS-docs.md` §1.8 的台账句补「准出 / 准入不因台账缺失阻断；存在承接行时 [必须] 更新」。

- **替代：要求每个 worktree 都在台账有行。** 否决——与「台账不参与门禁」矛盾，且手动建的树（如本 change 自身）会无法收口。

### D7 派发校验改批次口径，顺带修 `refs/heads` 误报

`verify_dispatch_targets` 改名为批次校验：入参 `feat_dir`，派生 worktree / branch；分支绑定断言改为匹配 `branch refs/heads/<ref>`（兼容 `.git` worktree 与 detached）。同时校验 `items[]` 非空、名称 kebab-case、两本台账内均可命中。

- **替代：另加新函数、保留旧函数。** 否决——双入口会让「单件派发」与「批次派发」继续分叉，而单件只是批次 N=1。

## Risks / Trade-offs

- [大批次一次性成本高] → `pick_n` 提示位 + 报告写明本轮条数；准出 / 准入的分层核对成本按 change 数线性增长，属已知代价。
- [承接格式收紧使存量行变红] → 先跑存量扫描，豁免清单显式落库；F-96 现存 `待建迭代` 占位行按 D1 回填为真实迭代名（迁移步）。
- [台账派生在途与宿主盘点不一致] → 以台账为准、宿主侧只作对账，差异记 `anomalies` 而不阻断；差异本身即统治对象。
- [admit 成为台账写者后与独立 close 调用并发] → 关闭幂等（按编号 + 迭代段匹配）；并发保护沿用 `ledger-standards.md` §九.1 三道防线（写前同步、整文件重写、提交前重读）。

## Migration Plan

1. 存量扫描：两本台账 `承接:` 行逐条解析，输出「合规 / 占位 / 非三段」三类清单。
2. 豁免：`承接: 历史`（F-08 / F-09）入白名单。
3. 回填：F-96 行由 `待建迭代/exempt-…/feature/exempt-…` 改为 `<批次>-exempt-archaeological-iteration-from-triad-gate` 三段真值（该批次以其树建立日为准）。
4. 落地顺序：引擎 → 守卫 → skill 标准 → 规范正文；每步单独可回退（引擎改动向后兼容：旧入参 `change` 保留为 `feat_dir` 的别名一轮）。

## Open Questions

- 无（另案：未登记开工物的补登记判据，不属本 change）。
