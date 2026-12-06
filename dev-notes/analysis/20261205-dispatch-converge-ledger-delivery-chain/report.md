# 派发报告：交付链与台账批（2026.12.05-converge-ledger-delivery-chain）

> 状态：**已派发并承接就绪**（锁定提交已推送 + 一棵 worktree 已建且注册 + 会话已迁入）。

## 入口指纹

- branch：`master`（锁定 / 建树段）→ `feature/converge-ledger-delivery-chain`（迁入后）
- worktree：`D:\code\andops`（锁定段，与 `git rev-parse --show-toplevel` 一致）→ `.agents/worktrees/converge-ledger-delivery-chain`
- host：`dsh`（Web GUI 127.0.0.1:6323）
- session：`N/A（dsh 不支持当前会话自身 id 映射）`，判据 `base-definition.md` §七

## 取数与候选

- `ledger.py dispatch-plan --ledger dev-notes/issues.md --ledger dev-notes/backlog.md --ledger dev-notes/milestones.md`：候选 **62** 条（P0 1 / P1 26 / P2 30）、弃选 11 条（全部暂缓未触发复议点）、M 册开放表空、`recommended_batch=3`（仅提示）。
- 扩批版本见 `dev-notes/analysis/20261205-dispatch-batch-plan/plan-v2.md`：**55 条 / 9 批 / 5 波**；本批 = v2 的 **C 批（交付链与台账）**，波 2，7 条 / 341 分。
- 人确认（门）：用户点名「切换新 worktree，修复交付链与台账」→ 取 C 批全 7 条，`feat_dir = converge-ledger-delivery-chain`，批次 = `2026.12.05`。

## 锁定（先锁定后建树）

| 编号 | 册 | change | 提交 | 状态 |
|---|---|---|---|---|
| F-186 | F | `deembed-ledger-doc-header-names` | `c02fe618` | 已派发 |
| D-38 | D | `streamline-dispatch-batch-plan` | `075118f8` | 已立项 |
| D-39 | D | `add-worktree-switch-skill` | `986636c3` | 已立项 |
| F-174 | F | `dedupe-fingerprint-excludes` | `d9da48e9` | 已派发 |
| F-179 | F | `wire-stray-shellclean-into-closeout` | `b74b9621` | 已派发 |
| F-182 | F | `fix-shell-clean-path-attribute` | `7304a44b` | 已派发 |
| F-181 | F | `document-capability-boundary` | `e56988de` | 已派发 |

- 承接三段（七条同值）：`承接: 2026.12.05-converge-ledger-delivery-chain/converge-ledger-delivery-chain/feature/converge-ledger-delivery-chain`；去向列另附 `；落地计划（原拟立）：<change>（拟立；<要点>）`（承接段之外为散文，`parse_carrier` 按 `；` 截断）。
- 每条 `append` 各自一笔提交（committer = ledger CLI），pusher 随写动作推送；`git rev-list --count @{upstream}..HEAD` = 0（锁定成功判据满足）。
- `precommit` ok（投影对拍 + 两册 checker 双绿）→ 无红即停项。

## 并行判定

- 引擎 `parallel` = **`conflict_hint`**：在途批 `converge-inventory-engine`（A 批，9 条）与 `converge-session-lifecycle`（B 批，6 条）均已建树。
- 共用文件：本批 `skills/_shared/scripts/ledger/ledger.py` 与 **A 批 F-185（引擎输出摘要）** 共用；`docs/reference/skill-map.md` 与 **B 批 D-22（abandon 槽位）** 共用。判定只提示、不阻断，人已选批放行。
- 合并顺序约束：本批须在 A 批合并后 rebase `ledger.py`、在 B 批合并后 rebase `skill-map.md`（二者在波次表里本就排在 C 批之前）。

## 建树与迁入

- 建树：`git worktree add .agents/worktrees/converge-ledger-delivery-chain -b feature/converge-ledger-delivery-chain`，基点 `e56988de`；`git worktree list` 见四棵（master + A / B / C）。
- 终态复核：`dispatch-verify --feat-dir converge-ledger-delivery-chain --item F-186 --item D-38 --item D-39 --item F-174 --item F-179 --item F-182 --item F-181 --ledger … --require-worktree` **ok**（`entry=master`；树存在、已注册、分支绑定三项一致）。
- 迁入：会话工作目录切至 `D:\code\andops\.agents\worktrees\converge-ledger-delivery-chain`。
- 终态 = **已派发并承接就绪**。

## 实施发现（本轮实测，待登记交 register）

1. **台账单写者被并发突破**：同一 master worktree 上同时有 A / B 两个派发会话在写台账（21:26–21:31 共 15 条 dispatch 事件）。本轮实测后果：
   - 他会话的清理动作删除了本批事件文件目录（`dev-notes/.tmp-c-events/`）→ 已改落 `temp/dispatch-c-events/` 重建；
   - F-181 落盘时撞 `.git/index.lock`（他会话 git 操作中），引擎按设计回退事件行（`rolled_back=true`），锁释放后重试成功；无重复事件、无半提交态。
   - 建议：派发 skill 增「同仓并发派发检测」——开工前读 `parallel.in_flight` 且检测近 10 分钟台账提交笔数，>1 个派发会话在跑即停并交人；事件文件一律落 `temp/`。
2. `docs/reference/skill-map.md` 与 `ledger.py` 已成多批共用热点：A / B / C 三批都触其一，波次串行是必要而非冗余。
3. D-38（派发直出批次计划）与 D-39（独立切树 skill）本轮即被本 skill 手工绕行验证：批次计划手工外置到 analysis、切树手工 `working_directory`——两条需求的现场理由已具备（可写进各自的 proposal 背景）。

## 待办

- 本批 7 个 change 待 `openspec-propose` 立（迭代页脚 `**change 清单**` 需声明 7 条）。
- 未入批 7 条（F-121 / F-142 / F-118 / F-183 / F-45 / F-06 / D-08）处置仍待确认：F-121 交 `aind-workitem-close`；F-45 / F-06 补名后重派。
