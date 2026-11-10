# Design：G3 重验指引字段

## Context

`judge()`（`skills/_shared/worktree_merge_check.py`，纯标准库）现行输出 JSON：`allowed` / `reasons` / `notes` / `per_layer` / `per_check` / `task_completeness` / `docs_triad` / `branch_binding` / `evidence_source` / `plan_source` / `iteration*` / `pure_doc`。重验所需事实已在引擎内部现算但未透出：`expected_fingerprint`（判定中段经 `code_fingerprint(dirpath)` 算得）、激活层义务单位（层循环内 `expected` 现算）、机器指针（装配面 `.opencode/machines/active`，引擎从未读取）。双消费方：`and-feature-qualify`（准出门禁）与 `and-feature-admit`（合并门禁）。动机与漂移实证见 proposal.md——Why。

## Goals / Non-Goals

**Goals:**

- G3 阻断时输出一个机器可消费的 `reverify` 块，使重验轮的事实基座（指纹 / 义务面 / 机器指针 / 主干落后数）零手工转录；
- 判定器单一事实源：块由引擎产出，双 skill 只透传，不各自拼装。

**Non-Goals:**

- 不放宽任何 G3 判据；不提供豁免通道（指引 ≠ 豁免，`allowed` / `reasons` 仍是唯一阻断权威）；
- 不做交接块自动渲染模板（探索候选 ②，另行立项）；
- 不做 qualify `resume` 增量重验语义（探索候选 ①，另行立项）；
- norms 零改动（判据权威 `AGENTS-test.md` §3.1/§3.2 与纯文档豁免条款不动）。

## Decisions

- **D1 块落引擎，不落 skill 层**：备选是两个 skill 在消费时各自拼装指引——否决，两处实现恰是本 change 要消灭的多源漂移形态；引擎已握全部事实，一处产出、两处透传。
- **D2 仅 `allowed=false` 填充**：`allowed=true` 时 `reverify` 为 `null`。备选恒填充——否决，pass 场景的「重验指引」是噪音且暗示误导。
- **D3 义务面复用判定循环现算值，不重算**：层循环内 `expected`（按 `extract_declared_stances` 表态 + `test_units_of` 声明面推导）直接收集进块；投影与 G3 判定路径同构——表态段畸形 → 全层视同 needed（与 fail-closed 同向）、声明面缺失 → 退化单位（`DEGRADED_UNIT`）、纯文档豁免 → 全层空。指引块与判定面永不给出矛盾的义务面。
- **D4 机器指针读装配面声明**：工作树相对路径 `.opencode/machines/active` 单行去空白；缺失 / 畸形 → `null` + notes 提示。备选 env / `andops.yaml`——否决，机器指针唯一声明处即该文件（config 装配面声明）。这是引擎首次读装配面：**判定面 fail-closed 不变，仅指引字段 fail-open 降级**，不新增任何阻断。
- **D5 `master_ahead_commits` 用本地 `master` ref**：`git rev-list --count <分支>..master`（经既有 `_git_ok`；与 `branch_binding` 的 base 同源）。备选 `origin/master`——否决，引擎判定语义基于本地 ref，保持同源且避免网络耦合；备选不透出——否决，behind 漂移（1 vs 29）是实证失败模式。取不到（无 master / git 失败）→ `null`。
- **D6 不复制 reasons 进块**：拦点诊断已由 `reasons` / `per_layer` / `per_check` 透出（单一权威）；`reverify` 只放「重跑所需事实」，避免双源。
- **D7 契约落点**：`reverify` 输出契约段写入引擎 docstring（机械契约唯一权威，先例：`worktree_branch_changes.py` 单一权威、双 skill 指针消费）；双 skill `references/` 门禁段各一句透传声明（[禁止] 复述字段清单），两 skill `SKILL.md` frontmatter `version` 提升（行为正文变更）。

## Risks / Trade-offs

- [块内事实是判定时刻快照，重验前树再变即过期] → 块语义即「快照」：重验轮合入 master 后以新树重跑 G3 重取，与「pass 证据指纹须与待合并树一致」判据同构，过期自愈。
- [机器指针读不到（装配面缺失 / 目标项目未声明）] → `null` + note 降级，重验执行者回落人工确认；判定面零影响。
- [消费方误把指引块当豁免依据] → docstring 与双 skill 透传句均声明「不参与判定、不是豁免通道」；阻断判定唯一权威仍是 `allowed` / `reasons`。
- [纯文档豁免场景块全空但仍非 null（其他判定块拦下）] → `needed_layers` 全空即如实表达「无测试义务」，重验指向绑定 / 静态检查等非测试拦点，与 reasons 互证；同理，非测试拦点（如分支绑定违规）单独存在时块照常填充但**不是修复指引**——修复动作唯一权威仍是 `reasons`（2026-11-10 实测复现：绑定违规为 reasons[0] 时测试义务面照常透出）。

## Migration Plan

纯增量 JSON 字段，无数据迁移、无消费方破坏。实施时序前置：本 change 于自有 worktree（分支 `feature/add-g3-reverify-guidance`）实施；**迁址先行**——工件滞留原 worktree 期间绑定基数 = 2 会先拦下 `fill-concept-doc-norm-gaps` 自己的收口链，故先以 `origin/master` 现值建支迁出解堵，待其收口合并后再 merge master 补齐基点（代码任务开工门槛）；收口本身归 qualify / admit 流程，不是本 change 任务。落地顺序：引擎 + 单测 → `local_copy_sync.py` 镜像装配副本 → 双 skill 声明与 version bump → 契约守卫（`check_skill_contracts.py` / `check_skill_copy_sync.py`）与全量 pytest。回滚 = revert 单提交（装配副本随同步回归）。

## Open Questions

（无——字段语义、失败降级、契约落点均已定；落码中的实现细节不属开放问题）
