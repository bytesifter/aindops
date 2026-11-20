# Tasks：台账批次派发与关闭归口

## 1. 引擎：取数全量出表

- [x] 1.1 `ledger.py` 的 `plan_dispatch` 去截断：可派发项全量进 `candidates`，弃选理由只剩「暂缓未触发复议点」「在途」两类，另出 `recommended_batch`（取 `priority.pick_n`，仅提示）；验证 `python -m pytest skills/_shared/tests/test_workitem_ledger.py -q` 新增用例：构造 5 条可派发项 → `candidates` 为 5 条、`rejected` 无「超出取数上限」、`recommended_batch` 等于 `pick_n`
- [x] 1.2 新增 `derive_in_flight(ledger_texts)`：解析 `已派发` / `已立项` 行的 `承接:` 编号与迭代段，返回 `{ids, carriers, anomalies}`；`承接` 的 worktree 目录不存在 → 计入 `anomalies` 且不静默当在途；验证 单测覆盖：合规三段 / 占位段 / `承接: 历史` 豁免 / 树缺失四态
- [x] 1.3 `dispatch-plan` CLI 支持 `--ledger` 多值（两本台账同跑）并输出 `in_flight_source`（`ledger` / `param` / `unobserved:<原因>`）；验证 对真台账双跑，输出含派生来源、`anomalies` 为空、rc=0

## 2. 引擎：批次校验与承接解析

- [x] 2.1 `ledger.py` 新增 `parse_carrier(text)`：返回 `(iteration, worktree, branch, problems)`，三段非空、迭代段不得为 `待建迭代` / `-` 等占位值；验证 单测覆盖合规、缺段、占位、带前缀四种输入
- [x] 2.2 `verify_dispatch_targets` 改批次口径：入参 `feat_dir` + `items[]`，派生 worktree / branch；分支绑定断言改为匹配 `branch refs/heads/<ref>`，并保留旧 `change` 入参作 `feat_dir` 别名一轮（向后兼容）；验证 单测三态（未绑定 / 已绑定 / detached）+ 对一棵真实已建树复核 rc=0
- [x] 2.3 批次校验追加 `items[]` 非空、kebab-case、可在两本台账中命中的断言；验证 单测覆盖空清单、非法名、台账无命中三种失败

## 3. 台账守卫与存量迁移

- [x] 3.1 `check_issue_ledger.py` / `check_demand_backlog.py` 增 `承接:` 三段断言 + 逐行豁免清单（`承接: 历史`）；验证 `python -m pytest skills/_shared/tests/test_check_issue_ledger.py skills/_shared/tests/test_check_demand_backlog.py -q` 全绿，且对真台账两 checker rc=0
- [x] 3.2 存量迁移：扫描两本台账全部 `承接:` 行，产出「合规 / 占位 / 非三段」清单；F-96 行的 `待建迭代` 回填为真实迭代名三段；验证 `git diff --stat` 仅动被回填行，两 checker rc=0
- [x] 3.3 `ledger-contract.md` §三 / §四 补承接格式与关闭归口指针（不复述 checker 判据）；验证 `python skills/_shared/tests/check_contracts.py` rc=0

## 4. 派发 skill 标准

- [x] 4.1 `and-workitem-dispatch/SKILL.md` 入参表改为 `feat_dir` + `items[]`，六步序列改批次（取数 → 人确认（选 N 条）→ 台账锁定 N 条 → 提交推送 → 建一棵树 → 迁入），终态与停止条件同步；验证 `python skills/_shared/tests/check_skill_contracts.py` rc=0
- [x] 4.2 `and-workitem-register/references/ledger-standards.md` §八 派发判据改批次口径、§九 落库义务补「一次派发一个提交」；验证 标准正文与 SKILL 指针互不重复，`check_skill_contracts.py` rc=0
- [x] 4.3 同步 `.dsh/skills` 副本；验证 `python skills/_shared/tests/check_skill_copy_sync.py` rc=0

## 5. 台账参与非必选与关闭归口

- [x] 5.1 `and-feature-qualify/references/verify-standards.md` 把「[必须] 写待登记清单」改为「台账存在指向本迭代的行时 [必须] 写这些行的进展；不存在记『无台账承接项』」；验证 `check_skill_contracts.py` rc=0 且措辞与 `norms/AGENTS-docs.md` §1.8 一致
- [x] 5.2 `and-feature-admit/SKILL.md` 义务节增「归档后按承接反查关闭（存在时，幂等）」，`references/integration-standards.md` §148 由「复核」改「执行关闭 + 提交推送」；验证 `check_skill_contracts.py` rc=0
- [x] 5.3 `and-workitem-close/SKILL.md` 定位改为单件 / 手工通道并指明 admit 为批量归口；验证 `check_skill_contracts.py` rc=0
- [x] 5.4 `norms/AGENTS-docs.md` §1.8 台账句补「准出 / 准入不因台账缺失阻断；存在承接行时 [必须] 更新」；验证 `python skills/_shared/tests/check_norms.py .` rc=0

## 6. 判据与默认值正文

- [x] 6.1 `norms/AGENTS-priority.md` §六 取数句改为「全量排序展示、`pick_n` 为推荐批次提示位」；验证 `check_norms.py .` rc=0 且正文无「取前 N 条进入本轮」残留
- [x] 6.2 `norms/agents-defaults.yaml` 的 `priority.pick_n` 注释改为「推荐批次提示位（非过滤）」；验证 `python skills/_shared/tests/check_no_loose_defaults.py` rc=0

## 7. 迭代产物与集成验证

- [x] 7.1 建立迭代目录 `dev-notes/feature/2026.11.20-batch-dispatch-and-ledger-close/`（README 页脚 `**批次**` / `**change 清单**：batch-dispatch-and-ledger-close` / `**内容面**：mixed`）+ 三件套；验证 `python skills/_shared/worktree_merge_check.py --dir . --ref HEAD` 的 `docs_triad` 与 `iteration_binding` 均为 ok
- [x] 7.2 跑全量守卫；验证 `pytest skills/_shared/tests -q` 全绿、`check_norms.py .` / `check_contracts.py` / `check_skill_contracts.py` / `check_skill_copy_sync.py` 全 rc=0
- [x] 7.3 在 master worktree 真跑一次 N≥2 的批次派发（选两条低风险项）并复核：N 行 `已派发` 三段承接、一棵树、两 checker rc=0、台账提交已推送；验证 `ledger.py dispatch-verify --feat_dir <名> --require-worktree` rc=0 且 `git log -1` 形如 `docs(ledger): dispatch …`

## Workflow follow-up

- 归档本 change 后，由 admit 按承接反查关闭 D-11（台账派发 / 关闭吞吐机制）。
- 批次派发落成后，用回收组（F-38 / F-94 / F-87 / F-74 / F-61 / F-80 / F-84）做首次真实批次使用。
