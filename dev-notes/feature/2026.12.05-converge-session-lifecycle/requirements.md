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

## 判据摘要

- R-1：`norms/core/lifecycle-object-contract.md` A 表含 `child-session` 行且 A 表对象行 = 27；`python skills/_shared/tests/check_lifecycle_object_list.py .` 0 新增 findings（仅存量 1 条 `recycle`）。
- R-2：B 表动作行 = 25 且含 `cascade`；`handoff` / `archive-session` / `delete-session` 三行 `consumes` 均含 `child-session`；DAG 含 `archive-session --> cascade`、`delete-session --> cascade`。
- R-3：§4.1 示例 JSON 块 `json.loads` 通过且含 `scope` / `parent_object_id`；构造的四类违例（聚合行 / 缺父锚 / 父不存在 / 父类型不符）在单测中 rc=1。
- R-4：`norms/flow/governance-standards.md` §八 含 `dev-notes/governance/<YYYYmmdd-HHMMSS>/lifecycle.json` 与 `scope=governance`；`skills/aind-env-tidy/SKILL.md` 义务行命中同一路径；`check_skill_contracts.py` rc=0；`check_norms.py .` errors=0。
- R-5：`python -m pytest skills/_shared/tests/test_check_lifecycle_object_list.py -q` 25 passed、`test_check_host_boundary_rows.py` 3 passed；`check_host_boundary_rows.py .` rc=0（A=27 / 对象行 27 / 设施行 2）。
- R-6：`governance-report.md` C 表含 `parent_object_id` 列；`check_report_schema.py --type governance` 与改动前 master 同值（8 条基线、0 新增）；`inventory-contract.md` DSH 段含父锚与 `archived` 继承句。
- R-7：`python skills/_shared/tests/check_core_snapshot.py` rc=0（19 件快照对拍）；`check_skill_copy_sync.py .` 0 处不一致。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 经 `aind update` 的下游项目 | 核心契约与流程层标准随分发刷新（A 表新增对象、B 表新增动作、C 表新增字段与 `scope`、治理轮 C 落盘义务）；旧 `lifecycle.json` 仍合法（`parent_object_id` 仅 `child-session` 行必填），但下游若在 host 对象上有聚合行，新版 checker 会红——属规则收紧而非 schema 破缺 | 否 | 无 |

**最后更新**：2026-12-06
**版本**：0.1
