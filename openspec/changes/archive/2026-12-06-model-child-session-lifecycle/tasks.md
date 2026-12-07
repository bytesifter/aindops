# Tasks

> 权威落点修正：契约 / 标准的**权威在 `norms/`**，`skills/_shared/references/` 同名文件是 `sync_core_snapshot.py` 生成的快照（[禁止] 手改）。本清单按「改权威 → 重生成快照 → 同步副本」执行。

## 1. A 表：新增 `child-session` 对象

- [x] 1.1 在 `norms/core/lifecycle-object-contract.md` A 表增 `child-session` 行（`lifetime=ephemeral`、`owner=host`、`produced_by=宿主编排`、`consumed_by=merge`、`close_disposition=cascade（随父级联）`、`identity_kind=child-session-id`、`identity_pattern=宿主生成（subagent 裸 UUID，[必须] 带父锚）`、`authority=./inventory-contract.md`、`validation=validate-identity`），并在 §二 导语补一句「host 对象含 top-level 与子会话两型」；验证：A 表对象行 = 27；`check_lifecycle_object_list.py .` 仅剩存量 1 条基线红（`2026.11.30-rename-aindops-surface` 的 `recycle`），0 新增；`check_core_snapshot.py` rc=0。
- [x] 1.2 跑 `python skills/_shared/tests/check_host_boundary_rows.py .`：边界表已预立 `child-session` 预留行，故不出现「A 表对象未立行」中间红；验证：rc=0，输出 `边界表对象行=27`（设施行=2）。
- [x] 1.3 契约页脚 `版本` 0.6→0.7、`最后更新` 2026-12-06，并在「变更记录」追加一行（change `model-child-session-lifecycle` / F-151）；验证：两行存在、版本连续。

## 2. B 表：`cascade` 动作与父级联语义

- [x] 2.1 B 表增 `cascade` 行：`phase=admit / tidy / discard`、`consumes=child-session`、`produces=archived / deleted`、`executor=host`、`requires=archive-session（父）/ delete-session（父）`、`requirement=required`、`skip_policy=父对象不在宿主账（父已归档 / 已删 / 不可解析）→ blocked-host`、`evidence=父会话 archivedSessionIds / 父删除回执`、`failure=级联未发生记 blocked-host`；验证：B 表动作行 = 25（含 `cascade`）；checker 仅剩存量 1 条基线红。
- [x] 2.2 `handoff` / `archive-session` / `delete-session` 三行的 `consumes` 补 `child-session`，并补 §三 注记「父动作覆盖子对象：父行记 `archive-session` / `delete-session`，子行记 `cascade`」；验证：三行 `consumes` 命中 `child-session`，§三 两条注记齐备。
- [x] 2.3 §3.1 DAG 补两条边 `archive-session --> cascade`、`delete-session --> cascade`，并补一句「`cascade` 不参与主链，随父动作连带」；验证：DAG 含两条新边（提案初稿写 `handoff --> cascade`，按语义修正——`handoff` 只出清单，归档 / 删除才触发级联）。

## 3. C 表 schema：`parent_object_id` / `scope` / 一行一对象

- [x] 3.1 §4.1 schema 增实例级 `scope`（`iteration` / `governance`）与行级 `parent_object_id`（`child-session` 行 [必须]、其余可 `null`），示例扩为两行（`session` + `child-session`）；验证：示例 JSON 块 `json.loads` 通过（`scope=iteration` / `objects=2` / 含 `parent_object_id`）。
- [x] 3.2 增 §4.5「治理轮 C 持久化」：落点 `dev-notes/governance/<YYYYmmdd-HHMMSS>/lifecycle.json`、`scope=governance`、无会话对象也 [必须] 落盘 `objects: []`、治理报告 C 表为该文件只读投影（[禁止] 手写第二份）；验证：与 design D4 逐条核对一致。
- [x] 3.3 §4.1 增「一行一对象」小节 + §六 增不变量 8（`identity_value` 单值、`object_id` 文件内唯一、[禁止] `×N` 聚合）；验证：文本核对（checker 拒收能力由 7.1 覆盖）。

## 4. 守卫升级

- [x] 4.1 `skills/_shared/tests/check_lifecycle_object_list.py` 增严格校验：host 对象（`session` / `child-session`）身份形态（拒 `×` / ` / ` / `、`）、`object_id` 文件内唯一、`child-session` 的 `parent_object_id` 必填且父行存在且 `object_type=session`、实例级 `scope` ∈ 闭集（`iteration` scope 必带 `iteration`）；扫描面增 `dev-notes/governance/*/lifecycle.json`；验证：全仓 39 个实例文件 / 728 行 → 仅剩存量 1 条基线红，0 新增。
- [x] 4.2 `norms/core/host-boundary.md`（快照同步）的 `child-session` 行由「预留」改「对象」：供给 `N/A（宿主生成，随父编排）`、观测 `宿主通道`、固化 `AINDops面`、归档/回收 `N/A（宿主无子会话归档通道；随父级联，F-138 口径）`、时机 `N/A（随父）`、授权 `AINDops面`；§五 槽位映射行改写为 `child-session.归档/回收执行`；§六 删白名单说明；验证：`check_host_boundary_rows.py` rc=0。
- [x] 4.3 `skills/_shared/tests/check_host_boundary_rows.py` 摘除 `RESERVED` 白名单、改严格闭集（A 表每行必有边界行、边界对象行不得出闭集）；验证：rc=0，输出 `对象行=27`（设施行=2）——原提案写 28，按实际（设施行不计入对象行）修正。
- [x] 4.4 新增 `skills/_shared/tests/test_check_host_boundary_rows.py`：构造「A 表有行、边界表缺行」与「边界表多出闭集外行」两用例断言 rc=1，另一用例断言闭集一致 rc=0；验证：pytest 3 passed。

## 5. 报告模板与 inventory 契约

- [x] 5.1 `skills/_shared/templates/governance-report.md` 的 C 表加 `parent_object_id` 列（`identity_value` 之后），并补契约小节「一行一对象、禁聚合、治理轮以 `lifecycle.json` 为源、报告为投影」；验证：`check_report_schema.py --type governance --report <模板>` rc=1、**8 条基线红（F-177：模板本身非实例，必填小节缺失）**，与改动前 master 同值 = 0 新增。
- [x] 5.2 `norms/core/inventory-contract.md`（快照同步）DSH 输出要点补一句：`sessions[].parent_id` 即 `child-session` 的父锚、`sessions[].archived` 随父继承供 C 行判定（不新增字段、不改引擎）；验证：`check_skill_contracts.py` rc=0、`check_core_snapshot.py` rc=0。

## 6. tidy 义务：治理轮 C 写盘

- [x] 6.1 `skills/aind-env-tidy/SKILL.md` 加义务「治理轮 C 实例表先落盘」（先写 `dev-notes/governance/<YYYYmmdd-HHMMSS>/lifecycle.json`，再据其渲染报告 C 表），并把「只承担 `audit` / 只读 C 实例表」修正为「`audit` / `archive-session`；历史轮 C 表只读，本轮治理 C 表由本 skill 写盘并按 `audit` 结果推进 `state` / `last_action`」；版本 0.14.3→0.15.0；验证：`check_skill_contracts.py` rc=0，义务行命中 `dev-notes/governance/<YYYYmmdd-HHMMSS>/lifecycle.json`。
- [x] 6.2 C 持久化口径落**流程层正文** `norms/flow/governance-standards.md` §八（路径 / `scope=governance` / 空集必落盘 / 报告为投影，形态判据指针 `skills/_shared/references/lifecycle-object-contract.md` §4.5）；`skills/aind-env-tidy/references/governance-standards.md` 是正文指针壳，只加调用差异指针（原提案「在该文件会话小节补正文」与实际结构不符，按单一权威修正）；验证：`check_norms.py .` rc=0（0 error / 11 存量 warning）。

## 7. 单测与全量守卫

- [x] 7.1 `skills/_shared/tests/test_check_lifecycle_object_list.py` 增四例：host 聚合行拒收（`×N` / ` / ` / `、` 三形态）、`child-session` 缺 `parent_object_id` 拒收、父行不存在 / 父类型不符拒收、历史 `report` / `job` 聚合行不误伤；验证：pytest 25 passed（21 存量 + 4 新增）。
- [x] 7.2 同步副本：`python skills/_shared/local_copy_sync.py`（10 件镜像到 `.dsh/skills/`）；验证：`check_skill_copy_sync.py .` rc=0（0 处不一致）。
- [x] 7.3 全量守卫（2026-12-06）：`check_lifecycle_object_list` rc=1（仅存量 1 条）/ `check_host_boundary_rows` rc=0（A=27 / 对象行 27 / 设施行 2）/ `check_skill_contracts` rc=0（0 处命中）/ `check_report_schema --type governance` rc=1（8 条基线 = 0 新增）/ `check_skill_copy_sync` rc=0；另跑 `check_core_snapshot` rc=0、`check_norms` rc=0、pytest 28 passed（两份 checker 单测）。

## 实施发现（交台账登记）

1. **权威 / 快照落点被提案误判**：提案与任务初稿把 `skills/_shared/references/*.md` 当可写正文，实际它们是 `norms/core/*.md` 的生成快照（头行 `andops:snapshot from … @ <sha12>`，`check_core_snapshot.py` 对拍，`[禁止]` 手改）。已改为「改 `norms/core` 权威 + `sync_core_snapshot.py` 重生成」，并据此修正 proposal 的 Impact 与「触碰路径」块。**派生风险**：同批 A 批（`fix-worktree-session-attribution` 等）声明改 `inventory-contract.md` / `governance-report.md`，与 B 批在 2 个文件上真实重叠（派发时判「零重叠」）；快照头行哈希必然冲突，合并后需重跑 `sync_core_snapshot.py`。
2. **两条基线红（非本 change 引入，验收口径 = 0 新增）**：① `check_lifecycle_object_list` 存量 1 条——历史实例 `2026.11.30-rename-aindops-surface` 的 `k8s-ns` 行 `last_action=recycle`（入口动词非 B 动作）；② `check_report_schema --type governance` 对模板 8 条（F-177：模板非实例，必填小节缺失）。
3. **提案计数偏差已按实测修正**：B 表基线实为 24 行（非 23）；边界表对象行 27（非 28）；实例扫描面 39 / 728（迭代目录主面 38 / 710）。
4. **孤儿子行无合法落点**：`child-session` 行 [必须] 带同文件父行（§4.1 / §4.5），但父会话已从宿主账消失（父目录被删、仅子目录残留）时，严格规则下该子行无法落盘。本 change 不放宽 schema，候选路径（`parent_missing` 记因 / 补 `state=deleted` 空壳父行）交 F-138 裁决；已记入 design Open Questions。

## Workflow follow-up

- 准出前交 `aind-iteration-draft` 起草本迭代三件套（`requirements.md` / `design.md` / `test-plan.md`）。
- 与同批 `tidy-child-session-channel`（F-138）串行：F-138 改会话通道口径时会再触 `SKILL.md` 会话回收段与 `governance-standards.md` §五（本 change 已落 §八 C 写盘义务与 §六 相邻段，F-138 落地时 rebase 同一段）。
- 合并后由 `aind-feature-admit` 归档本 change，并按承接反查关闭台账 F-151。
- 通道补齐（F-138 落地）后，把 `host-boundary.md` 的 child-session 归档/回收格值按能力协商升为 `宿主通道`。
- 与 A 批合并次序：建议本 change 先并入（它把 `inventory-contract` / `governance-report` 的契约骨架先定），A 批 rebase 后重跑 `sync_core_snapshot.py` 再取快照。
