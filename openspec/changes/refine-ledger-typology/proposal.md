# Proposal

## Why

台账四册（需求 D / 问题 F / 里程碑 M / 任务 T）的判型判据各只有一句散文（`ledger-standards.md` §二），「跨迭代、分阶段、需多次派发的路线图级目标」没有可判定判据：路线图级事项（D-23 CI/CD 服务化 63/P1、D-28 编译进 k8s 45/P2）长期误挂 D 册无法按阶段派发，M 册建成以来开放行始终为 0（空转），`retype` 通道交付后从未跑过（D-29 design 记因「父 = D-27（待重定类型）」至今未清）。判型语义拧的根源之一是命名史：该层原名「里程表（roadmap）」，实施时因退役名约束退让为「里程碑」，路线图定位只能靠册头自述补——每次登记 / 派发轮都要人临场解释边界。

## What Changes

- `ledger-standards.md` §二「判型与查重」：四句判据各自扩为**可判定判据**——每类型 2–3 条硬判据 + 边界案例裁决记录（判型裁决在标准内留痕，后续同类争议指针化）；[禁止] 混记与 `retype` 通道的执行规则一并写全（含「标准合入后按新尺清存量 retype 欠账」的归属）。
- **T2 边界裁决（交付形态未定 → T）**：「方案未定」精确化为**交付形态未定**——处置存在「修（拉回应然）vs 建（新机制）」两案待裁的事项判 T；实现层面方案未定不触发 T。带保护闸（F1 确凿且处置明显拉回应然 → 照常 F；进 T 行必须留缺陷证据 + 任务文本写复议触发点）；存量首笔清账含 F-12 / F-72 → T。
- `ledger.py` 四册 `doc_header` 的判型分工句与 `ledger-standards.md` §二**同源对齐**（册头为投影生成面，判据权威在标准，册头只留指针级摘要）；M 册定位裁决落定后同步 `doc_header` 与 `milestones.md` 册头。
- **M 册定位词裁决（本 change 的设计裁决点）**：保持「里程碑」行名 + 册头强化「路线图层级」定位（推荐，零迁移成本），或评估复名（须动 `retired-names.yaml`，成本另算）——proposal 阶段不定死，design 记裁决与理由。
- 判据合入后的**存量 retype 首批执行**归属裁决：随本 change 收口顺手执行（D-23→M-23 带阶段草案、D-03→M-03，子项 D-04/D-05）或另批派发。
- 相关联动面：`aind-workitem-register` SKILL.md 判型义务句与 description 的口径同步；`dispatch-plan` 的 M 行阶段派发判据指针复核（ledger-standards §八已有，不改动则仅核对）。

## Capabilities

### New Capabilities

（无——`skip_specs: true`，见下）

### Modified Capabilities

（无——本 change 为治理标准与投影册头的判据文本修订，不改变系统可观测行为面；已按项目惯例在 `.openspec.yaml` 声明 `skip_specs: true`，依据 `AGENTS.md` §六.9「openspec 不设 specs」）

## Impact

- **标准面**：`skills/aind-workitem-register/references/ledger-standards.md`（§二 重写为可判定判据；§八 M 行阶段派发判据核对）——正本 + `.dsh/skills/` 装配副本同步。
- **引擎面**：`skills/_shared/scripts/ledger/ledger.py` 四册 `doc_header` 判型分工句（M 册定位句随裁决更新）；投影重渲染（issues / backlog / milestones / tasks 四册头刷新）。
- **skill 描述面**：`skills/aind-workitem-register/SKILL.md`（判型义务句与 description 口径）。
- **台账存量面（收口侧动作）**：D-23 / D-28 / D-03 的 retype（按裁决归属执行）与 M 册首行落成。
- **消费方**：`aind-workitem-register` / `aind-workitem-dispatch` / `aind-workitem-grade` / `aind-workitem-close`（判据引用方，指针不变则无改动）；checker（`check_demand_backlog` / `check_issue_ledger` 结构断言不受判据文本影响）。
