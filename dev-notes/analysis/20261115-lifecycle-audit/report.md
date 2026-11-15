# 生命周期对象清单——重构影响审计（2026-11-15）

- 范围：只读盘点全部 worktree、active change 与 closeout 消费方；本报告是 `unify-lifecycle-object-list` 的输入与 task 7.1 / 7.4 / 7.5 的留痕。
- 基线：master `cea6a2a0`；本 change worktree `feature/unify-lifecycle-object-list`。
- 只读：本报告是唯一产物；未删、未改任何 worktree / 台账。

## 1. 结论

- **唯一未合并的在途实现**：W1 `add-session-archive-handoff`（13/13，独立 worktree，commit `bb680ccb`）。
- **W1 判定 `superseded`**：其「admit / tidy / discard 三 owner 会话交接」设计与 A/B/C 生命周期模型冲突；不合并，session 机制（`archivedSessionIds` / `blocked-host` / 本地工作树前置 / 测试）由本 change 移植。
- **W3 / W2**：在本 change 合入后执行；只引用 A/B/C，不复制对象矩阵。
- **release 是 admit 后旁路**：只消费 durable，产生 released；不参与主链。
- **其余 4 个已合并 worktree 的 active change 是陈旧副本**：冻结勿用，不纳入、不删除。

## 2. worktree 盘点

| worktree | branch | 已并入 master | active changes | 判定 |
|---|---|---|---|---|
| `D:\code\andops` | master | — | 无 | 台账有未提交修订（F-47/48/49、D-06）；`norms/business/.andops-norms.json` 未跟踪（F-49 证据） |
| `add-session-archive-handoff` | `feature/add-session-archive-handoff` | 否 | W1 ✓ 13/13 | **superseded**：保留为 pilot / 证据，不合并 |
| `dsh-c51d59cd-9b35` | `feature/closeout-refactor` | 是 | W2-W5 各 0 task | 规划在途；W3 与本 change 顺序衔接 |
| `add-dsh-state-reader` | `feature/add-dsh-state-reader` | 是 | `add-dsh-state-reader` ✓ | **冻结勿用**（陈旧副本；remote gone） |
| `dsh-712307ae-1487` | `feature/machine-pinning-guard` | 是 | `add-machine-pinning-guard` ✓、`align-machine-active-format` ✓、`add-dsh-state-reader` 0/26 | **冻结勿用**；含异常未跟踪路径 `D：codeandopsdev-notes…` |
| `dsh-bf4c3105-6c56` | `dsh-bf4c3105-6c56` | 是 | `fix-contract-test-ns-leak` 0/10、`wire-priority-contract-consumers` 0/9、`closeout-chain-gaps` 21/22、`add-dsh-state-reader` 0/26 | **冻结勿用**；无远程 |
| `retire-fallback-evidence-face` | `feature/retire-fallback-evidence-face` | 是 | `retire-fallback-evidence-face` ✓、`add-dsh-state-reader` 0/26 | **冻结勿用**；remote gone |

## 3. consumer 冲突表

| consumer | 与本 change / W1 的关系 | 风险与顺序 |
|---|---|---|
| `and-feature-admit` | 本 change 重写「6 件套」为 A/B/C（reclaim / handoff / archive-session）；W2 3.2、W3 2.2 也改 | **直接冲突**：本 change 先合，W3 / W2 后 |
| `and-feature-qualify` | 本 change 加 C 创建义务（qualify phase）；W3 改义务章 | 本 change 先 |
| `and-env-tidy` | 本 change 改为 audit-only（不接管当轮 session） | 本 change 先 |
| `and-feature-discard` | 本 change 加 delete-only 指针 | 本 change 先 |
| `and-worktree-audit` | 消费 `inventory-contract`；本 change 改能力表指针 | 合入后复跑 checker |
| `add-dsh-state-reader`（master 已含） | `inventory-contract` 数据源；A 表 session 行的 evidence 来源 | 兼容；无需改 |
| `closeout-chain-gaps` / `fix-contract-test-ns-leak` / `wire-priority-contract-consumers` | 陈旧副本，依赖旧 closeout 语义 | 冻结勿用 |
| `and-workitem-ledger` | 台账能力；不消费 A/B/C | 无冲突 |
| `and-version-release` | 占位；本 change 补 release 旁路说明 | 无冲突 |

## 4. 冻结清单（task 7.4）

以下 active change 位于**已并入 master** 的 worktree，属陈旧副本；冻结勿用、不纳入本 change、不删除（处置归后续 tidy / discard 盘点）：

- `add-dsh-state-reader`（4 个 worktree 出现，仅 W1 分支外的陈旧 0/26 副本）
- `closeout-chain-gaps`（`dsh-bf4c3105-6c56`，21/22）
- `fix-contract-test-ns-leak`（`dsh-bf4c3105-6c56`，0/10）
- `wire-priority-contract-consumers`（`dsh-bf4c3105-6c56`，0/9）

## 5. W1 superseded（task 7.1）

- W1 未被合并（`merge-base` 校验：`bb680ccb` 非 master 祖先）。
- 本 change 已含 session 的 A/B/C 表达：
  - A：`session | ephemeral | host | archive | archivedSessionIds`；
  - B：`handoff`（admit）+ `archive-session`（host UI 人执行，admit 复核）+ failure `blocked-host`；
  - C：`lifecycle.json` session 实例行（示例见 `skills/_shared/examples/lifecycle.json.example`）。
- W1 分支 / commit 保留为 pilot 证据；归档处置由后续治理轮决定。

## 6. release 旁路

- B 表 `release` 动作：phase=`release`，executor=`and-version-release`（占位），requires=`push-master`，requirement=`manual`；
- admit 终态是「可发布」（durable 已就绪），不是「已发布」；`released` 只由 release 动作产生；
- tidy / discard / release 三条旁路互不隶属，均不参与 admit 主链。

## 附录：采集命令

- `git worktree list --porcelain`；逐 worktree `git status` / `openspec list` / `git log -1`；
- `git merge-base --is-ancestor <sha> master` 判定 merged；
- 消费方扫描：`reclaim-contract | inventory-contract | session_archive | archivedSessionIds | 6 件套 | 生命周期` 全仓 grep。

**最后更新**：2026-11-15
**版本**：0.1
