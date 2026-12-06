# 迭代需求：converge-session-lifecycle

- 分支：feature/converge-session-lifecycle
- 批次：2026.12.05

## 需求清单

- R-1 A 表立子会话对象：新增 `object_type = child-session`（`ephemeral` / `host` / `cascade（随父级联）`、裸 UUID + [必须] 带父锚、消费面 `merge`），并在 §二 导语声明 host 对象含 top-level 与子会话两型（change `model-child-session-lifecycle`）。
- R-2 B 表立级联动作：新增 `cascade`（`phase=admit / tidy / discard`、`consumes=child-session`、`produces=archived / deleted`、`executor=host`、`requires=archive-session（父）/ delete-session（父）`、`skip_policy=父不在宿主账 → blocked-host`），并把 `handoff` / `archive-session` / `delete-session` 的 `consumes` 扩 `child-session`（同上）。
- R-3 C 表扩 schema：行级 `parent_object_id`（`child-session` 行 [必须] 填、同文件父行且 `object_type=session`）+ 实例级 `scope`（`iteration` / `governance`）+「一行一对象」成不变量（`identity_value` 单值、`object_id` 文件内唯一、[禁止] `×N` 聚合）（同上）。
- R-4 治理轮 C 持久化：`aind-env-tidy` 先写 `dev-notes/governance/<YYYYmmdd-HHMMSS>/lifecycle.json`（`scope=governance`，无对象也落盘 `objects: []`），治理报告「生命周期对象清单」为该文件只读投影，[禁止] 手写第二份（同上）。
- R-5 守卫可判定：`check_lifecycle_object_list.py` 拒 host 聚合行 / 缺父锚 / 父不存在 / 父类型不符 / `object_id` 重复 / `scope` 非法，扫描面增治理轮目录；`check_host_boundary_rows.py` 摘预留白名单、改严格闭集；两份 checker 各配单测（同上）。
- R-6 模板与数据面契约：`governance-report.md` C 表加 `parent_object_id` 列并声明「报告为投影」；`inventory-contract.md` DSH 输出要点补 `sessions[].parent_id` 即父锚、`archived` 随父继承（同上）。
- R-7 权威与副本一致：契约改动落 `norms/core/`（`skills/_shared/references/` 为 `sync_core_snapshot.py` 生成快照），流程层写盘义务落 `norms/flow/governance-standards.md` §八，`.dsh/skills/` 镜像同源（本轮实施纠正，提案原按快照为正文）。
- R-8 stash 入生命周期：A 表增 `stash`（`repo / machine` 双源、`<machine>:stash@{<n>}`、`drop（经授权）`）+ B 表 `drop-stash` + 治理轮 C 投影 + 边界表补行（change `add-stash-lifecycle-object`）。
- R-9 在途迭代主动废弃：新建 `aind-feature-abandon`（意图驱动 / 逐对象授权 / 丢件清单 / `dry_run`）+ phase `abandon`（闭集 5→6）+ A 表放弃边 + skill-map / mode-matrix 计数 28→29（change `add-iteration-abandon-skill`）。
- R-10 子会话收敛通道：子会话 [禁止] 单独归档，随父级联；父态投影三态；孤儿子行父行缺席仅 `blocked-host` 合法（checker 分层放宽）（change `tidy-child-session-channel`）。
- R-11 会话回收触发面：宿主定时任务触发会话面增量轮（`inventory_scope=sessions`），`reclaim_trigger.interval_hours` 声明，`idle_days` 阈值语义不变（change `add-session-reclaim-trigger`）。
- R-12 localenv 声明键对齐：唯一键 `skills.aind-localenv`、退役告警六值闭集、一致性测试读 `.dsh` 装配面并 fail-closed（change `align-localenv-declaration-key`）。

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | P1 | 对象模型缺类：12 条子会话只能压成一行 `session ×12`，逐对象 `state` 与推进失效（台账 F-151 评 58 / P1） |
| R-2 | P1 | 无 `cascade`，子会话动作集无合法值；复用 `archive-session` 则 required 必失败、每行只能记 `failed` |
| R-3 | P1 | 父锚与「一行一对象」是级联可判定与 §4.3 blocked 推进的前提；缺字段则 checker 无从校验 |
| R-4 | P1 | 治理轮每轮重推、复查只落散文，台账外无持久 C 行（F-151 实证缺口的另一半） |
| R-5 | P1 | 校验缺位是根因：只校 `object_type ∈ A` 时聚合行一路绿灯，模型改了也会回潮 |
| R-6 | P1 | C 表无 `parent_object_id` 列则 R-4 的投影无落点；数据面无父锚句则 tidy 无从取值 |
| R-7 | P1 | 权威错位则改动会被 `aind update` 以权威覆盖，且 `check_core_snapshot.py` 判「快照被手改」——等于白做 |
| R-8 | P2 | 三处契约（数据面 / 报告 / 废弃标准）已齐、缺 A 表类型与 B 表动作，stash 只能凭散文取数（台账 F-70 评 38 / P2） |
| R-9 | P1 | 中途放弃只能借道台账关闭 + 手工 `rm -rf` + 悬空载体，已致未入库 blob 永久丢失（台账 D-22 评 54 / P1） |
| R-10 | P1 | 13 条子会话 `archive_session` 全返 not-found，会话面终态不可达（台账 F-138 评 55 / P1） |
| R-11 | P1 | 快照时点错位：过线后无触发者，积压结构性增长（台账 D-19 评 60 / P1） |
| R-12 | P1 | 声明在却被静默忽略，`deny_list` 硬地板与参数全走兜底（台账 F-103 评 57 / P1） |

## 判据摘要

- R-1：`norms/core/lifecycle-object-contract.md` A 表含 `child-session` 行且 A 表对象行 = 28（F-70 后含 `stash`）；`python skills/_shared/tests/check_lifecycle_object_list.py .` 0 新增 findings（仅存量 1 条 `recycle`）。
- R-2：B 表动作行 = 27（含 `cascade` / `drop-stash` / `abandon`）；`handoff` / `archive-session` / `delete-session` 三行 `consumes` 均含 `child-session`；DAG 含 `archive-session --> cascade`、`delete-session --> cascade`。
- R-3：§4.1 示例 JSON 块 `json.loads` 通过且含 `scope` / `parent_object_id`；构造的四类违例（聚合行 / 缺父锚 / 父不存在 / 父类型不符）在单测中 rc=1。
- R-4：`norms/flow/governance-standards.md` §八 含 `dev-notes/governance/<YYYYmmdd-HHMMSS>/lifecycle.json` 与 `scope=governance`；`skills/aind-env-tidy/SKILL.md` 义务行命中同一路径；`check_skill_contracts.py` rc=0；`check_norms.py .` errors=0。
- R-5：`python -m pytest skills/_shared/tests/test_check_lifecycle_object_list.py -q` 27 passed、`test_check_host_boundary_rows.py` 3 passed（合计 30）；`check_host_boundary_rows.py .` rc=0（A=28 / 对象行 28 / 设施行 2）。
- R-6：`governance-report.md` C 表含 `parent_object_id` 列；`check_report_schema.py --type governance` 与改动前 master 同值（8 条基线、0 新增）；`inventory-contract.md` DSH 段含父锚与 `archived` 继承句。
- R-7：`python skills/_shared/tests/check_core_snapshot.py` rc=0（19 件快照对拍）；`check_skill_copy_sync.py .` 0 处不一致。
- R-8：A 表对象行 = 28 且含 `stash`；B 表动作行 = 26 且含 `drop-stash`；边界表 A=28 / 对象行 28；stash 单测通过。
- R-9：`skills/aind-feature-abandon/` 存在（SKILL.md + references）；契约 phase 含 `abandon`、A 表三对象放弃边、§五 阶段 owner 行；`mode-matrix.md` 计数 29 且含 `aind-feature-abandon` 行。
- R-10：`check_lifecycle_object_list.py` 对 `blocked-host` + 父行缺席的实例放行，其余父行缺席仍拒收；§五 三态文本齐备；pytest 30 passed。
- R-11：`.dsh/aindops.yaml` 含 `skills.aind-env-tidy.reclaim_trigger.interval_hours`；§五 / §八 触发面与报告记法齐备；报告模板含 `inventory_scope` 行。
- R-12：`config.test.ps1` 78/0；`docs-consistency.test.ps1` 的 D5.0–D5.2 全 PASS（声明面 = `.dsh/aindops.yaml`）；六个旧键 0 命中。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 经 `aind update` 的下游项目 | 核心契约与流程层标准随分发刷新（A 表新增对象、B 表新增动作、C 表新增字段与 `scope`、治理轮 C 落盘义务）；旧 `lifecycle.json` 仍合法（`parent_object_id` 仅 `child-session` 行必填），但下游若在 host 对象上有聚合行，新版 checker 会红——属规则收紧而非 schema 破缺 | 否 | 无 |

**最后更新**：2026-12-06
**版本**：0.1
