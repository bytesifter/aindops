# Tasks

> 权威落点：契约 / 标准改动落 `norms/`，`skills/_shared/references/` 同名文件为 `sync_core_snapshot.py` 生成的快照（[禁止] 手改）。实施顺序按本批：F-151 已并入（A=27 / B=25），本 change 完成后 A=28 / B=26。

## 1. A 表：`stash` 对象

- [x] 1.1 `norms/core/lifecycle-object-contract.md` A 表增 `stash` 行（`lifetime=ephemeral`、`owner=repo / machine`、`produced_by=开发（保全）`、`consumed_by=对账 / 删除`、`close_disposition=drop（经授权）`、`identity_kind=ref`、`identity_pattern=<machine>:stash@{<n>}`、`authority=git`、`validation=git stash list`）；验证：A 表对象行 = 28。
- [x] 1.2 `norms/core/host-boundary.md` 增 `stash` 对象行（六列定稿，见 design D4）；验证：`python skills/_shared/tests/check_host_boundary_rows.py .` rc=0（A=28 / 对象行 28 / 设施行 2）——1.1 与 1.2 之间预期红（「A 表对象 `stash` 未在边界表立行」），按序排红。
- [x] 1.3 契约页脚 `版本` 0.7→0.8、`最后更新` 2026-12-06，并追加「变更记录」一行（change `add-stash-lifecycle-object` / F-70）；边界表页脚同步升版。

## 2. B 表：`drop-stash` 与治理轮对象面

- [x] 2.1 B 表增 `drop-stash`：`phase=discard`、`consumes=stash`、`produces=deleted`、`executor=aind-feature-discard（经 git）`、`requires=audit`、`requirement=required`、`skip_policy=无候选 → not_applicable；不可还原件未获授权 → blocked-human`、`evidence=丢件清单 + git stash drop 回执`、`failure=失败即停`；验证：B 表动作行 = 26，`check_lifecycle_object_list.py .` 仅剩存量 1 条基线红。
- [x] 2.2 §4.5 由「治理轮的**会话对象** C 行」泛化为「本轮纳入的对象行」（stash 行与会话行同机制落盘）；验证：§4.5 文本不再限定会话，且示例仍可解析（`json.loads`）。

## 3. 报告模板与义务

- [x] 3.1 `skills/_shared/templates/governance-report.md` 的「stash 残留」契约小节补一句：本节行 [必须] 可投影为 C 行（`object_type=stash`、`identity_value=<machine>:stash@{<n>}`），报告为只读投影；验证：`check_report_schema.py --type governance --report <模板>` 与改动前同值（8 条基线、0 新增）。
- [x] 3.2 `norms/flow/governance-standards.md` §八 把「治理轮 C 实例表」的对象面写明含 stash 行；`skills/aind-env-tidy/SKILL.md` 义务段补一句「stash 行按同一 C 文件落盘」；验证：`check_norms.py .` errors=0、`check_skill_contracts.py` rc=0。

## 4. 单测与副本

- [x] 4.1 `skills/_shared/tests/test_check_lifecycle_object_list.py` 增一条 stash 合法行样例（含 `identity_value=local:stash@{0}`、`last_action=audit`、`next_action=drop-stash`），并断言非 host 对象不触发聚合判据；验证：`python -m pytest skills/_shared/tests/test_check_lifecycle_object_list.py -q` 全绿。
- [x] 4.2 权威改动重生成快照（`python skills/_shared/sync_core_snapshot.py`），副本同步（`python skills/_shared/local_copy_sync.py`）；验证：`check_core_snapshot.py` rc=0、`check_skill_copy_sync.py .` 0 处不一致。

## 5. 全量守卫

- [x] 5.1 依次跑 `check_lifecycle_object_list` / `check_host_boundary_rows` / `check_skill_contracts` / `check_report_schema --type governance` / `check_skill_copy_sync` / `check_core_snapshot` / `check_norms`，口径 = 0 新增红（存量 1 条 `recycle` + 8 条 F-177 基线不计）；验证：输出贴入本轮准出证据。

## Workflow follow-up

- 与同批 `add-iteration-abandon-skill`（D-22）串行：两者都改 `lifecycle-object-contract.md` 的 A / B / C 表，先本 change（对象）后 D-22（动作 + skill）。
- 与 `tidy-child-session-channel`（F-138）联动：§4.5 的「对象行」泛化是 F-138 写子会话行的前提。
- 合并后由 `aind-feature-admit` 归档并按承接反查关闭台账 F-70。
