# Tasks

> 权威落点：契约改动落 `norms/core/`，标准落 `norms/flow/`（`skills/` 侧同名 references 为指针壳 / 快照，[禁止] 复述正文）。

## 1. 契约：父行例外与治理轮对象面

- [x] 1.1 `norms/core/lifecycle-object-contract.md` §4.1 补父行缺席例外（`parent_object_id` 仍 [必须] 填宿主侧父 id；父行缺席仅当 `blocked=blocked-host` 合法，须记父 id + 不可解析判据）；§4.5 补一句「子会话行按本轮对象面落盘、父不可解析按例外记因」；验证：示例块仍可 `json.loads`、文本含「例外」与 `blocked-host`。
- [x] 1.2 §三 `cascade` 的 skip_policy 注记补「父不在宿主账 = 父行缺席例外，见 §4.1」；验证：文本一致。
- [x] 1.3 契约页脚升版 + 「变更记录」追加（change `tidy-child-session-channel` / F-138）。

## 2. 守卫：checker 放宽 + 分层单测

- [x] 2.1 `skills/_shared/tests/check_lifecycle_object_list.py`：父行存在性检查改为——`blocked=blocked-host` 且带 `parent_object_id` 时允许父行缺席；其余情形仍拒收；验证：全仓 `check_lifecycle_object_list.py .` 仍仅剩存量 1 条基线红。
- [x] 2.2 `skills/_shared/tests/test_check_lifecycle_object_list.py` 调整三个负样例：缺 `parent_object_id` 拒收（不变）、父不存在且非 `blocked-host` 拒收、`blocked-host` + 父缺席放行（新正样例）；验证：`python -m pytest skills/_shared/tests/test_check_lifecycle_object_list.py -q` 全绿。

## 3. 标准与 skill：通道口径

- [x] 3.1 `norms/flow/governance-standards.md` §五 重写会话回收动作口径：top-level 会话经 `archive_session` 批量归档（可恢复）；**子会话 [禁止] 单独调用归档工具**，按父态投影——父 archived → 子判已归档（继承）、父活跃 → 子随父保留、父不可解析 → `blocked-host` 记因；验证：文本三态齐备、`check_norms.py .` errors=0。
- [x] 3.2 `skills/aind-env-tidy/SKILL.md` 会话回收义务段同步（只对 top-level 归档；子会话按父态投影；`blocked-host` 保留并记因；说明与 B 表 `cascade` 的关系）；版本 0.15.0→0.15.1；验证：`check_skill_contracts.py` rc=0。
- [x] 3.3 `skills/aind-env-tidy/references/governance-standards.md` 若指向新增口径，只加一行调用差异指针（[禁止] 复述）；验证：指针可达。

## 4. 报告模板与数据面注记

- [x] 4.1 `skills/_shared/templates/governance-report.md`「已归档会话（可删候选）」节补一句：子会话随父（归档态继承 / 删除随父级联），不单列为可删候选；验证：`check_report_schema.py --type governance --report <模板>` 与改动前同值（8 条基线、0 新增）。
- [x] 4.2 `skills/_shared/references/inventory-contract.md` 能力表 `child_session_archive` 行的实证注记补处置口径指针（随父级联 / 豁免记因，见本 change）；验证：`grep child_session_archive` 命中且 `check_skill_contracts.py` rc=0。

## 5. 快照、副本与全量守卫

- [x] 5.1 `python skills/_shared/sync_core_snapshot.py` 重生成快照；`python skills/_shared/local_copy_sync.py` 同步 `.dsh/skills/`；验证：`check_core_snapshot.py` rc=0、`check_skill_copy_sync.py .` 0 处不一致。
- [x] 5.2 全量守卫：`check_lifecycle_object_list`（存量 1 条基线）/ `check_host_boundary_rows` / `check_skill_contracts` / `check_report_schema --type governance`（8 条基线）/ `check_skill_copy_sync` / `check_norms`；另跑 `pytest skills/_shared/tests -q`；输出贴入准出证据。

## Workflow follow-up

- 与同批 `add-stash-lifecycle-object`（F-70）串行：F-70 先把 §4.5 泛化为「本轮纳入的对象行」，本 change 在其后补父行例外；两者同改 §4.1 / §4.5，冲突面相邻段落。
- 与同批 `add-session-reclaim-trigger`（D-19）分工：本 change 裁「处置口径」，D-19 裁「触发频次与增量模式」；D-19 在本 change 之后落地，避免同一段会话义务被两次重写。
- 与 `aind-feature-discard` 边界：子会话删除随父（`delete-session` + `cascade`），discard 不得对子会话单独执行删除；本 change 只在契约 / 标准写口径，不改 discard skill。
- 合并后由 `aind-feature-admit` 归档并按承接反查关闭台账 F-138。
