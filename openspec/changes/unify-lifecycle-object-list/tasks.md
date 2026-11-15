# Tasks

## 1. A/B/C 契约

- [x] 1.1 新建 `skills/_shared/references/lifecycle-object-contract.md`：定义 A 对象生命周期表（`object_type` / `lifetime` / `owner` / `produced_by` / `consumed_by` / `close_disposition` / `identity_kind` / `identity_pattern` / `authority` / `validation`）；lifetime ∈ `ephemeral` / `durable` / `released`，owner ∈ `repo` / `host` / `machine`；验证：`check_contracts.py` rc=0，文件含三轴与至少 20 个 object_type
- [x] 1.2 在 A 表补齐生产对象：`source` / `compiled-output` / `build-artifact` / `image` / `test-evidence` / `commit` / `remote-ref` / `master-commit` / `release-artifact` / `target-runtime`；验证：`grep -c` 覆盖全部，`check_contracts.py` rc=0
- [x] 1.3 定义 B 动作表：`action_id` / `phase` / `consumes` / `produces` / `executor` / `requires` / `requirement` / `skip_policy` / `evidence` / `failure`；动作覆盖 `validate-identity` / `commit` / `compile` / `build` / `test` / `ensure-ready` / `supply-worktree` / `up` / `deploy` / `collect` / `push` / `gate` / `merge` / `archive` / `push-master` / `promote` / `reclaim` / `handoff` / `audit` / `delete` / `release` / `report`；验证：文件含全部动作，`check_contracts.py` rc=0
- [x] 1.4 定义 C 运行实例表与 `lifecycle.json` schema：`object_id` / `object_type` / `identity_value` / `lifetime` / `owner` / `stage` / `state` / `last_action` / `next_action` / `evidence` / `blocked` / `skip_reason` / `skip_authority`；落 `dev-notes/feature/<iteration>/lifecycle.json`；验证：schema 示例可解析，字段与 A/B 引用一致
- [x] 1.5 写身份规则：branch `feature/<iteration>` 优先、`feature/<change>` 允许；`feat_dir` / `iteration dir` / `k8s ns` / `target worktree` / `image tag` / `change` / `F-xx` / `D-xx` / `release tag` 的公式与 authority；验证：每个 identity 有 pattern + authority + `validate-identity` 关系

## 2. 替换旧契约

- [x] 2.1 改 `skills/_shared/references/reclaim-contract.md`：对象矩阵改指针到 A 表；删除“三 owner 会话交接”正文；保留四态账作为 `close_disposition` 的投影；验证：`check_contracts.py` rc=0，无重复对象清单
- [x] 2.2 改 `skills/_shared/references/inventory-contract.md`：能力表保留宿主能力，对象语义指针到 A 表；`session_archive=host-ui` 指向 A 的 session 行；验证：`check_contracts.py` rc=0
- [x] 2.3 清理四个 closeout skill 标准中重复的对象矩阵 / 三 owner 段落；只保留“读 A/B/C + 本 skill 的动作”指针；验证：`grep` 不再出现第二份对象矩阵，`check_skill_contracts.py` rc=0

## 3. 阶段与 skill 集成

- [x] 3\.1 `and-feature-qualify`：启动读 A/B；创建 C（`lifecycle.json`）；按 qualify phase 执行 `commit` / `compile` / `build` / `test` / `ensure-ready` / `supply-worktree` / `deploy` / `collect` / `push` / `report`；验证：SKILL 含 A/B/C 指针与 phase 过滤
- [x] 3\.2 `and-feature-admit`：启动读 A/B/C；按 admit phase 执行 `validate-identity` / `gate` / `merge` / `archive` / `ensure-ready` / `supply-worktree` / `build` / `up` / `test` / `collect` / `push-master` / `promote` / `reclaim` / `handoff` / `report`；**当轮 session 由 admit 自己收口**，不交 tidy；验证：SKILL 含全部动作与 blocked-host
- [x] 3\.3 `and-env-tidy`：只读 A/B/C 的 `ephemeral + host/machine`，执行 `audit`；发现当轮未收口 → 记「admit 未收口」，不改 owner；验证：SKILL 含 audit-only 指针
- [x] 3\.4 `and-feature-discard`：只读 A/B/C 的 `orphan` / `unmerged`，执行 `delete`；不碰 durable/released；验证：SKILL 含 delete-only 指针
- [x] 3\.5 `and-version-release`：占位说明接入 `release` phase，只消费 durable，产生 released；验证：占位文本含 release 旁路，不参与 admit 主链

## 4. 顺序与跳过

- [x] 4\.1 在 B 表写 DAG：`compile <- source`、`build <- compile`、`test <- up`、`up <- build + supply-worktree`、`collect <- test`、`push <- commit`、`merge <- gate + push`、`archive <- merge`、`reclaim <- merge/archive`、`report <- all`；验证：无环，required 依赖可解析
- [x] 4\.2 在 B 表写 `requirement` / `skip_policy`：required 不可 skip；conditional 用 `not_applicable`；optional 可 `skipped(waived)`；manual 需人授权；验证：每个动作有 requirement + skip_policy
- [x] 4\.3 在 C 表写状态闭集：`done` / `not_applicable` / `skipped(waived)` / `blocked` / `failed`；`blocked` 与 `skipped` 分列；验证：状态引用 A/B，无未声明状态
- [x] 4\.4 checker 断言：required 动作不得 skipped；`skipped(waived)` 必须有 reason+authority；`blocked` 必须有 blocked 原因；验证：正/负样例覆盖

## 5. 报告模板

- [x] 5\.1 改 `skills/_shared/templates/integration-report.md`：只保留一张 `## 生命周期对象清单`（C 表）；删除「合并后回收」+「待归档会话」两张表；验证：`test_integration_report_template.py` 通过
- [x] 5\.2 改 `skills/_shared/templates/governance-report.md`：只保留同一 C 表结构；验证：模板含 C 列，`check_contracts.py` rc=0
- [x] 5\.3 新增 `lifecycle.json` 示例（迭代目录 / 对象行 / state / skip 字段）；不新增报告类型；验证：示例可解析，字段与 C 一致

## 6. 检查器

- [x] 6\.1 新增 `skills/_shared/tests/check_lifecycle_object_list.py`：校验 A/B/C 引用闭包、object_type / action_id 存在、identity pattern 可匹配、required/skip/blocked 状态合法；验证：全仓 rc=0
- [x] 6\.2 新增 `test_check_lifecycle_object_list.py`：正/负样例覆盖未声明 type、未声明 action、required skipped、identity 冲突；验证：`pytest` 全绿
- [x] 6\.3 将 checker 接入收口套件（与 `check_contracts` / `check_docs` / `check_skill_contracts` 同批）；验证：套件命令 rc=0

## 7. 跨 change 与审计结论

- [x] 7\.1 W1 `add-session-archive-handoff` 标 `superseded`：不合并三 owner 版本；移植 session 机制（`archivedSessionIds` / `blocked-host` / 本地工作树前置 / session 测试）到 A/B/C；验证：W1 未被合并，A/B/C 含 session 行与 `archive-session` 动作
- [x] 7\.4 冻结已合并 worktree 的陈旧 active change（`add-dsh-state-reader` / `closeout-chain-gaps` / `fix-contract-test-ns-leak` / `wire-priority-contract-consumers`）；不纳入本 change，不删除；验证：审计报告记录“冻结勿用”
- [x] 7\.5 审计报告：记录 worktree 表、consumer 表、W1 superseded、release 旁路；验证：报告落 `dev-notes/analysis/20261115-lifecycle-audit/report.md`（或引用已有审计）

## 8. docs

- [x] 8\.1 改 `docs/architecture/system-model.md`：对象生命周期 / A/B/C / release 旁路指针；验证：`check_docs.py` rc=0
- [x] 8\.2 改 `docs/architecture/lines/environment.md`：tidy/discard 只读/删除边界；验证：`check_docs.py` rc=0
- [x] 8\.3 改 `docs/architecture/contracts/reclaim.md`：A 表指针 + 四态投影；验证：`check_docs.py` rc=0
- [x] 8\.4 改 `docs/user-guide/operator.md`：主链 / 旁路 / 跳过语义；验证：`check_docs.py` rc=0

## 9. 集成与测试

- [x] 9\.1 跑 `check_contracts.py` / `check_docs.py` / `check_skill_contracts.py` / `check_lifecycle_object_list.py`：全部 rc=0
- [x] 9\.2 跑 `pytest skills/_shared/tests -q`：全绿；验证：0 failed
- [x] 9\.3 同步 `.dsh/skills` 副本后 `check_skill_copy_sync.py` rc=0
- [x] 9\.4 用 W1 session 行 + 一个 target ns 行 + 一个 release artifact 行做样例，验证 A/B/C 引用、顺序、skip、blocked 表达；验证：样例报告可复核

## Workflow follow-up

- 本 change 是新独立 worktree `feature/unify-lifecycle-object-list`，基于 master；不直接改 W1 / W2 / W3 分支。
- W1 标 `superseded`，不合并；其 session 机制 / 测试由本 change 移植（task 7.1）。
- W3 在本 change 合入后执行：只引用 A/B/C；W2 在 W3 后；W4/W5 独立。
- 陈旧 merged worktree 冻结勿用；本 change 不清理、不删除。
- 归档前 `openspec validate` 通过；`skip_specs: true`，不创建 specs。
