# Tasks

> 判据指针：本 change `design.md` D1-D6；`../skills/and-workitem-register/references/ledger-standards.md` §8.1（取数判据）。
> 基线事实（可复用作验收样例）：2026-11-24 实际三批派发（`entry-contract-convergence` / `reclaim-chain-closure` / `workitem-object-model`）触碰面零交集，可作为 `parallel_ok` 的回归样例。

## 1. 路径抽取与归一化（design D2 / D3）

- [x] 1.1 在 `ledger.py` 增 `extract_paths(text)`：抽行内反引号路径、截断 `:行号`、去重；验证：单测覆盖含 `:18` / `dir/` / 多路径 / 无路径四类输入
- [x] 1.2 实现排除面（`dev-notes/` 与 `openspec/changes/` 默认排除，但 `dev-notes/feature/` 保留）；验证：单测断言 `dev-notes/feature/x/README.md` 计入、`dev-notes/issues.md` 不计入
- [x] 1.3 实现 `touch_paths(change_dir)`：解析 `proposal.md` 的「触碰路径」小节 fenced 块，缺小节返回 `None`；验证：单测覆盖有声明的 change 与无声明 change

## 2. `parallel` 段（design D4）

- [x] 2.1 `dispatch-plan` 增 `parallel` 段：收集在途批次（已派发行 `承接:` 去重）的路径集（优先 change 工件声明、其次 dispatch 事件的 `触碰路径集` 键、否则空），与候选行 `derived` 集比对；验证：`ledger.py dispatch-plan --ledger dev-notes/issues.md --ledger dev-notes/backlog.md` 输出含 `parallel.in_flight` / `candidates` / `conflicts` / `suggestion` 四键
- [x] 2.2 冲突判定：路径相等或一方为另一方前缀即计冲突；`shared_paths` 给明细；验证：单测构造「同改 `skills/_shared/scripts/ledger/ledger.py`」两批 → `conflict_hint`，构造零交集两批 → `parallel_ok`
- [x] 2.3 `suggestion` 空集态：任一批次路径集为空 → `undeclared`；验证：单测构造无路径候选 → `undeclared`

## 3. 留痕（design D5）

- [x] 3.1 `dispatch` 事件 `EVENT_CHANGE_KEYS` 之外的附加键 `触碰路径集` / `并行判定` 允许写入并在 `validate_event` 放行（不强制）；验证：单测覆盖 `validate_event` 对两键的放行（真实 `append` 属 master 侧写动作，不在本树执行，[禁止] 在 feature worktree 写台账）
- [x] 3.2 `dispatch-plan` 读回两键用于在途批次路径来源；验证：构造已派发事件带 `触碰路径集` 后，输出 `parallel.in_flight[].source == "payload"`

## 4. skill 与标准

- [x] 4.1 `skills/and-workitem-dispatch/SKILL.md` 第 2 步（候选呈现）增义务：呈现并行判定与冲突路径，冲突时给合批 / 拆批建议；验证：`check_skill_contracts.py`（无位置参数）rc=0
- [x] 4.2 `ledger-standards.md` §8.1 取数第 1 步补「并行维度」与两键语义；验证：该文件内出现 `parallel` 与两个 payload 键名，且不长篇复述引擎实现
- [x] 4.3 `norms/AGENTS-openspec.md` proposal 产物要求补「触碰路径」小节的机器可解析约定（给位置与格式，不复述引擎）；验证：`check_norms.py .` rc=0

## 5. 集成验证

- [x] 5.1 全量回归：`python -m pytest skills/_shared/tests -q` 全绿；`precommit` ok=true
- [x] 5.2 实跑取证：以本轮三批次为样例跑 `dispatch-plan`，`parallel.batch_conflicts == 0`（三批零交集，引擎复算确认）且候选侧冲突明细如实落 `test-reports/parallel-sample.md`；证据同时记录与原文期望的偏差（`suggestion` 语义 = 候选 × 在途）

## Workflow follow-up

- 准出：`/and-feature-qualify` 收口本迭代；归档时按承接反查关闭本批台账行。
