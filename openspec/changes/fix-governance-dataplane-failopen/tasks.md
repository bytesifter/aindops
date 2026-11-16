# Tasks

## 1. 外部命令解析（F-69）

- [x] 1.1 编写测试：`resolve_executable` 对 `openspec` 命中 `.CMD` 绝对路径、对不存在的命令返回 `None` 且带 `unresolved:<name>` 原因；`fetch_changes()` 在解析失败时返回 `([], "unresolved:openspec")` 而 [禁止] 返回 `([], "cli")`；验证：`python -m pytest skills/_shared/tests/test_worktree_inventory.py -q` 先红后绿。
- [x] 1.2 实现代码：`worktree_inventory.py` 增 `resolve_executable(name)`（`shutil.which`），`run()` 接收解析后的路径（保留 `FileNotFoundError` 兜底但不再产出「源可用」），`fetch_changes()` 解析失败即 `unresolved`；验证：`python skills/_shared/worktree_inventory.py --project andops --master-dir <仓库根> --json` 输出的 `data_plane.changes` 为 `ok` 且 `changes` 含 2 个 in-progress change（本迭代自身即为样本）。
- [x] 1.3 文档更新：`skills/_shared/references/inventory-contract.md` 的能力登记表补「外部命令解析」一行（which / PATHEXT / 解析失败三态），[禁止] 复述实现正文；验证：`python skills/_shared/tests/check_contracts.py` rc=0，且文中只出现指针与字段名。

## 2. DSH 会话根集与归属（F-52）

- [x] 2.1 编写测试：`project_session_dirs` 在临时 dsh 根下返回 master + 两个工作树目录的正向映射；`dsh_sessions.scan` 逐会话 `directory` = 所属目录对应的工作树路径；`read_first_frame` 不可得时仍按目录归属（不回落到启动 cwd）；验证：`python -m pytest skills/_shared/tests/test_dsh_source.py skills/_shared/tests/test_dsh_sessions.py -q` 先红后绿。
- [x] 2.2 实现代码：`dsh_source.py` 增 `project_session_dirs(master_dir)`（候选目录由 `mangled_name` 正向计算，只收实际存在的目录）；`dsh_sessions.scan()` 接收目录集并逐会话记录 `attribution` 三态（`ok` / `partial:<n>` / `degraded:<reason>`），会话自身 cwd 只作校验（不符记 `mismatch`）；验证：同一命令全绿，且实测盘点 JSON 中出现工作树目录的会话（`sessions[].directory` 不再全部折叠到仓库根）。
- [x] 2.3 文档更新：`docs/technical/shared-engine.md` 补「会话归属取宿主目录」判定一段（指针指向 `inventory-contract.md` 字段，不复述代码）；验证：`python skills/_shared/tests/check_docs.py` rc=0。

## 3. 数据面三态与 fail-closed（F-69 / F-52 / F-28）

- [x] 3.1 编写测试：classify 依赖矩阵四例——`changes` degraded 时已合并干净分支 [禁止] `cleanup`；`sessions` / `attribution` degraded 时 [禁止] `recycle`；`solidify` 在任一退化下不变；无 `data_plane` 的旧输入按 `degraded:legacy-input` 且全部清理方向降为 `keep` + `undecidable=true`；验证：`python -m pytest skills/_shared/tests/test_worktree_classify.py -q` 先红后绿。
- [x] 3.2 实现代码：`build_inventory()` 输出 `data_plane`（`changes` / `sessions` / `attribution` / `target_branches` / `stashes`，三态含原文 reason），保留 `source_reasons`；`worktree_classify.py` 按 design §D4 依赖矩阵落 `undecidable` 标记与原因前缀，[禁止] 扩 `disposal` 闭集；验证：同一命令全绿。
- [x] 3.3 实现代码 + 测试：change 门控的**实际承载模块**（`worktree_gate.py` 的 G4 数据面门禁 + `worktree_branch_changes.py` 的 change 三态判定）在 `data_plane.changes` 非 `ok` 时输出 `changes_undecidable:<status>` 并 fail-closed，与 classify 共用同一原因常量；验证：`python -m pytest skills/_shared/tests/test_data_plane.py -q` rc=0，用例断言同一退化输入在门禁与 change 三态判定得到同一原因码（注：原任务写 `worktree_merge_check.py`，实现时确认该模块不消费 inventory，故落在真正承载 change 门控的两模块，见 design §D5 修订）。
- [x] 3.4 文档更新：`skills/and-env-tidy/references/governance-standards.md` 增「数据面三态引用与结论门槛」——报告「数据面」行 [必须] 引用 `data_plane`，不全绿时 [禁止] 输出「可清理」结论；验证：`python skills/_shared/tests/check_skill_contracts.py` rc=0，`python skills/_shared/tests/test_governance_report_template.py -q` rc=0。

## 4. 集成与守卫

- [x] 4.1 全量守卫：`python -m pytest skills/_shared/tests -q` rc=0，`check_norms.py` / `check_contracts.py` / `check_skill_contracts.py` / `check_lifecycle_object_list.py` / `check_skill_copy_sync.py` 逐条 rc=0；验证：逐条命令与 rc 记入本轮验证报告，失败项逐条列明。
- [x] 4.2 镜像同步与自证：`python skills/_shared/local_copy_sync.py` 后 `check_skill_copy_sync.py` rc=0；并在 <仓库根> 实跑一次盘点，确认 `data_plane` 五项全 `ok`、`changes` 非空、`attribution` 无 `partial`；验证：命令输出与两次盘点 JSON 差异留档。

## Workflow follow-up

- 按 `and-feature-qualify` 收口（迭代三件套 + 分层证据 + 推送），再由 `and-feature-admit` 合入 master 并归档；F-69 / F-52 / F-28 的台账关闭在准入轮完成（本 change 不写台账）。
