# Proposal：台账批次派发与关闭归口

## Why

台账两条主链断在同一个点上：**派发一件一件做，关闭挂在另一跳**。

- `dispatch` 的入参是单值 `change`，一次只锁 1 条、建 1 棵树；而模型层从来没有这个限制——`AGENTS-openspec.md` §六 明文「一条分支可承载 0..N 个 change」，本仓已有 11 个迭代各自声明 2–4 个 change。按单件推，当前 70 条开放问题（61 待修 / 6 暂缓 / 3 已派发）加 12 条开放需求要排 80 余轮。
- 「哪棵树占了哪些工作项」没有任何记录面：台账行只写 `承接:`，迭代页脚只声明 `change 清单`，`in_flight` 靠人手传参。后果已实测——2026-11-20 09:52 受控废弃移除 `dsh-c51d59cd-9b35`，压制其中的 3 份未入库 change 定义（`add-duplicate-implementation-audit` / `align-assembly-face` / `align-norm-tiers`）随之永久丢失，逐 blob `git cat-file -e` 均已失败。
- 关闭时机错位：`and-feature-admit` 的义务只到「复核派发项已关闭」，真正改状态要另起一次 `and-workitem-close` 调用；台账与合并 / 归档事实因此可能长期不同步。
- 台账参与被写成准出 / 准入的隐含必选项，与「台账不参与准出 / 准入门禁」的既有定位（`dev-notes/issues.md` 文件头、`ledger-contract.md` §三）自相矛盾。

## What Changes

- **批次派发**（**BREAKING**：`and-workitem-dispatch` 入参由 `change` 单值改为 `feat_dir` + `items[]`）：一次取 N 条（可跨问题 / 需求两本台账），落**一个**迭代、一棵 worktree、一个分支；迭代名由「批次日期 + `feat_dir`」派生，`承接:` 三段在派发时即为真实值，不再有 `待建迭代` 占位。
- **取数不截断**：`dispatch-plan` 输出全量排序候选，弃选理由只剩「暂缓未触发复议」与「在途」两类；`priority.pick_n` 由过滤器降级为「推荐批次」提示位，`AGENTS-priority.md` §六 措辞同步。
- **在途从台账派生**：`dispatch-plan` 的 `in_flight` 改为扫描 `已派发` / `已立项` 行的 `承接:` 自动得出，不再依赖人手传参；`承接` 指向的树不存在时记异常而非静默。
- **承接格式严格化**（**BREAKING**：checker 断言收紧）：`承接: <迭代>/<worktree>/<branch>` 三段 [必须] 非空；存量 `承接: 历史` 两行显式豁免。
- **台账参与降为准出 / 准入的非必选项**：`and-feature-qualify` / `and-feature-admit` 只须保证工作树满足规范要求（三件套 / 迭代声明 / 门禁 / 证据）；**台账中有指向本迭代的行时才必须更新**——qualify 在报告里写这些行的进展，admit 归档后关闭它们。
- **关闭归口到 admit**：归档完成后由 admit 执行关闭（存在承接行时），幂等、独立提交 `docs(ledger): close <编号…>`；`and-workitem-close` 退为单件 / 手工通道。
- **顺带修复**：`dispatch-verify --require-worktree` 的分支绑定断言失配 `refs/heads/` 前缀（任何已绑定分支的树终态复核恒红）。

## Capabilities

### New Capabilities

- 无（本仓不设 specs，`AGENTS.md` §六.9）。

### Modified Capabilities

- 无。

## Impact

| 面 | 落点 |
|---|---|
| 共享引擎 | `skills/_shared/scripts/ledger/ledger.py`（`parse_open_rows` / `plan_dispatch` / `verify_dispatch_targets` / CLI 参数） |
| 台账守卫 | `skills/_shared/tests/check_issue_ledger.py`、`check_demand_backlog.py`（承接三段断言）；`test_workitem_ledger.py` 夹具 |
| 派发 skill | `skills/and-workitem-dispatch/SKILL.md`（入参 / 六步序列 / 终态） |
| 登记标准 | `skills/and-workitem-register/references/ledger-standards.md` §八 / §九 |
| 关闭口径 | `skills/and-workitem-close/SKILL.md`、`skills/_shared/references/ledger-contract.md` §三 / §四 |
| 准入 | `skills/and-feature-admit/SKILL.md`、`references/integration-standards.md` |
| 准出 | `skills/and-feature-qualify/references/verify-standards.md`（台账义务措辞） |
| 判据正文 | `norms/AGENTS-priority.md` §六；`norms/agents-defaults.yaml` `priority.pick_n` 注释 |
| 文档归属 | `norms/AGENTS-docs.md` §1.8（台账更新义务的准出 / 准入侧表述） |
