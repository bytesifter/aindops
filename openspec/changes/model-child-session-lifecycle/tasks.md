# Tasks

## 1. A 表：新增 `child-session` 对象

- [ ] 1.1 在 `skills/_shared/references/lifecycle-object-contract.md` A 表增 `child-session` 行（`lifetime=ephemeral`、`owner=host`、`produced_by=宿主编排`、`consumed_by=merge`、`close_disposition=cascade（随父级联）`、`identity_kind=child-session-id`、`identity_pattern=宿主生成（subagent 裸 UUID，[必须] 带父锚）`、`authority=./inventory-contract.md`、`validation=validate-identity`），并在 §二 导语补一句「host 对象含 top-level 与子会话两型」；验证：`python skills/_shared/tests/check_lifecycle_object_list.py .` rc=0，输出 A=27 对象类型。
- [ ] 1.2 跑 `python skills/_shared/tests/check_host_boundary_rows.py .`，确认此步报「A 表对象 `child-session` 未在边界表立行」且无其他新增红——记录为预期中间态（任务 4 修复）；验证：输出恰含该一条，rc=1。
- [ ] 1.3 契约页脚版本 +1 与「变更记录」追加一行（change `model-child-session-lifecycle` / F-151）；验证：页脚 `最后更新` / `版本` 两行存在且版本连续。

## 2. B 表：`cascade` 动作与父级联语义

- [ ] 2.1 B 表增 `cascade` 行：`phase=admit / tidy / discard`、`consumes=child-session`、`produces=archived / deleted`、`executor=host`、`requires=archive-session（父）/ delete-session（父）`、`requirement=required`、`skip_policy=父对象不在宿主账（父已归档 / 已删 / 不可解析）→ blocked-host`、`evidence=父会话 archivedSessionIds / 父删除回执`、`failure=级联未发生记 blocked-host`；验证：`check_lifecycle_object_list.py` rc=0 且输出 B=24 动作。
- [ ] 2.2 `handoff` / `archive-session` / `delete-session` 三行的 `consumes` 补 `child-session`，并补 §三 注记「父动作覆盖子对象：父行记 `archive-session` / `delete-session`，子行记 `cascade`」；验证：三行 grep 命中 `child-session`，checker rc=0。
- [ ] 2.3 §3.1 DAG 补两条边（`handoff --> cascade`、`delete-session --> cascade`）与一句「cascade 不参与 admit 主链，随父动作连带」；验证：文本核对 DAG 含两条新边。

## 3. C 表 schema：`parent_object_id` / `scope` / 一行一对象

- [ ] 3.1 §4.1 schema 增 `parent_object_id`（`child-session` 行 [必须]、`session` 行可 `null`）与实例级 `scope`（`iteration` / `governance`）；验证：把示例 JSON 块抠出来过 `python -m json.tool` 通过且含两字段。
- [ ] 3.2 增 §4.5「治理轮 C 持久化」：落点 `dev-notes/governance/<YYYYmmdd-HHMMSS>/lifecycle.json`、`scope=governance`、无会话对象也 [必须] 落盘 `objects: []`、治理报告 C 表为该文件只读投影（[禁止] 手写第二份）；验证：小节与 design D4 逐条一致（文本核对清单打勾）。
- [ ] 3.3 §四 增「一行一对象」不变量：`identity_value` 单值、host 对象 [禁止] `×N` / 多 id 分隔、`object_id` 文件内唯一；同步 §六 不变量编号；验证：文本核对 + checker 拒绝能力由任务 7.1 覆盖。

## 4. 守卫升级

- [ ] 4.1 `skills/_shared/tests/check_lifecycle_object_list.py` 增严格校验：host 对象（`session` / `child-session`）身份形态（拒 `×`、` / `、`、`、`）、`object_id` 唯一、`child-session` 的 `parent_object_id` 必填且父行存在且 `object_type=session`；扫描面增 `dev-notes/governance/*/lifecycle.json`；验证：全仓运行 `rc=0`（38 个历史文件 710 行 0 新增红），且输出含新增扫描面条数。
- [ ] 4.2 `skills/_shared/references/host-boundary.md` 的 `child-session` 行由「预留」改「对象」：供给 `N/A（宿主生成，随父编排）`、观测 `宿主通道`、固化 `AINDops面`、归档/回收 `N/A（随父级联；通道补齐见 F-138）`、时机 `N/A（随父）`、授权 `AINDops面`；§五 槽位映射补父级联一行；§六 删白名单说明；验证：`check_host_boundary_rows.py` 不再报缺行（此时白名单仍在，rc=0）。
- [ ] 4.3 `skills/_shared/tests/check_host_boundary_rows.py` 摘除 `RESERVED` 白名单、改严格闭集（A 表每行必有边界行、边界对象行不得出闭集）；验证：`check_host_boundary_rows.py .` rc=0，输出对象行数 28。
- [ ] 4.4 新增 `skills/_shared/tests/test_check_host_boundary_rows.py`：构造「A 表有行、边界表缺行」与「边界表多出闭集外行」两用例断言 rc=1；验证：`python -m pytest skills/_shared/tests/test_check_host_boundary_rows.py -q` 全绿。

## 5. 报告模板与 inventory 契约

- [ ] 5.1 `skills/_shared/templates/governance-report.md` 的 C 表加 `parent_object_id` 列，并补契约小节「一行一对象、禁聚合、治理轮以 `lifecycle.json` 为源、报告为投影」；验证：`python skills/_shared/tests/check_report_schema.py --type governance --report skills/_shared/templates/governance-report.md` rc=0。
- [ ] 5.2 `skills/_shared/references/inventory-contract.md` 在 DSH 源段补一句：`sessions[].parent_id` 即 `child-session` 的父锚、`archived` 随父继承供 C 行判定（不新增字段、不改引擎）；验证：文本核对 + `check_skill_contracts.py .` rc=0。

## 6. tidy 义务：治理轮 C 写盘

- [ ] 6.1 `skills/aind-env-tidy/SKILL.md` 会话回收义务段加「先写 `dev-notes/governance/<ts>/lifecycle.json`（`scope=governance`），再据其渲染报告 C 表」；验证：`check_skill_contracts.py .` rc=0，且义务段 grep 命中路径。
- [ ] 6.2 `skills/aind-env-tidy/references/governance-standards.md` 的会话小节补 C 持久化口径（路径 / scope / 空集必落盘 / 投影关系 / 子会话带父锚）；验证：文本核对与 design D4 一致。

## 7. 单测与全量守卫

- [ ] 7.1 `skills/_shared/tests/test_check_lifecycle_object_list.py` 增四例：聚合行拒收、缺 `parent_object_id` 拒收、父不存在 / 父类型不符拒收、历史 `report` / `job` 聚合行不误伤；验证：`python -m pytest skills/_shared/tests/test_check_lifecycle_object_list.py -q` 全绿。
- [ ] 7.2 同步副本：`skills/` 改动同步到 `.dsh/skills/`（契约、两份 checker、测试、模板、tidy 两文件）；验证：`python skills/_shared/tests/check_skill_copy_sync.py .` rc=0。
- [ ] 7.3 全量守卫：依次跑 `check_lifecycle_object_list` / `check_host_boundary_rows` / `check_skill_contracts` / `check_report_schema --type governance` / `check_skill_copy_sync`，rc 全 0；验证：五条命令输出贴入本轮准出证据。

## Workflow follow-up

- 准出前交 `aind-iteration-draft` 起草本迭代三件套（`requirements.md` / `design.md` / `test-plan.md`）。
- 与同批 `tidy-child-session-channel`（F-138）串行：F-138 先改会话通道口径（`aind-env-tidy/SKILL.md` 与 `governance-standards.md` 同一段），本 change 的 6.1 / 6.2 在其后 rebase。
- 合并后由 `aind-feature-admit` 归档本 change，并按承接反查关闭台账 F-151。
- 通道补齐（F-138 落地）后，把 `host-boundary.md` 的 child-session 归档/回收格值按能力协商升为 `宿主通道`。
