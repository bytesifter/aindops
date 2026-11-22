# Design：收口证据链闭合

动机见 `proposal.md`「Why」；本文件只写「怎么改」。

## Context

- **C 表是下游唯一下游输入**：`lifecycle-object-contract.md` §四定义 schema（`object_type` / `lifecycle` / `owner` / `last_action` / `next_action` / `state` / `identity_*` / `evidence`），`check_lifecycle_object_list.py` 已实现 A/B 引用校验与状态闭集校验（`validate_instance`），但**不在准出前置门禁链**里。
- **准出前置位置**：`verify-standards.md` §三「前置门禁（按序执行，逐项 fail-closed）」是准出侧唯一的机械闸门串。
- **static 证据现状**：`deploy.sh` 的 `evidence_emit_check` 落 `latest/checks/<name>.json`，`runs/` 回传由各层 `evidence_emit` 的 `rundir` 参数控制；static 批次当前不经过 `test --collect` 的 runs 通道（F-105 的 3 批 6 件即此缺口）。
- **T2 序列单点**：`integration-standards.md` §8.3（L116）是 T2 唯一序列权威；同文件 L128 另有一个「§8.3 证据入库前复跑门禁」——**重号**（F-63 同源），本 change 顺手改编号。
- **报告体例双源**：`templates/qualify-report.md`（正文骨架）与 `report-contract.md` §四（schema 必填节）是两份声明，当前不一致；`report-contract.md` §七 声明 validator 但无执行点。

## Goals / Non-Goals

**Goals:**
- 准出产出即合规：C 表 / static 回传 / 报告体例三项在准出时机械可判，红了就停。
- 耗时噪声被显式标注：T2 unit 段要么隔离、要么记「竞争环境」，不再产生不可解释的时间差。
- 模板与 schema 单一权威：骨架就是 schema 的投影，或 schema 声明被删。

**Non-Goals:**
- 不改契约正文（`lifecycle-object-contract.md` / `AGENTS-test.md` §3.2 不动）。
- 不重写历史报告 / 历史 C 表（不回改）。
- 不改 T2 覆盖强度与 profile 语义（`delivery` / `unit-only` 不动）。
- 不为「目标机不可用」发明豁免（如实 `not_executed`）。

## Decisions

### D1 C 表闭集：前置接线 + 示例改闭集

- 判据写入 `verify-standards.md` §三 前置门禁（新增一项「C 表闭集」，fail-closed），执行 `check_lifecycle_object_list.py <迭代目录>`；红即不放行。
- 模板中的 C 表示例值改为闭集词（`object_type` ∈ A 表、`state` ∈ §4.2 闭集、`next_action` ∈ B 表），[禁止] 用 `ready` / `collected` / `pushed` 这类自由词当示例。
- 理由：checker 能力已在，缺的只是「挂到闸门上」；示例自由词是每轮违规的直接诱因。

### D2 static 批次收证 + runs 集合断言

- `verify-standards.md` §7.1 把 `static` / `checks` 批次纳入回传义务（与 unit / systest / e2e 同强度）。
- 准出前置增「`runs/` 集合相等」断言：迭代 `test-reports/runs/` 与目标机本轮 `runs/` 文件名集合相等（逐件 blob 比对，判据复用 §7.1 ①②③）；无法回传时记 `not_executed` + 原因（不伪造绿）。
- 理由：证据不回流 = 唯一副本在目标机，回收即丢；断言放在准出前置，admit 侧不再手动 `scp`。

### D3 T2 unit 段环境隔离

- `integration-standards.md` §8.3 序列在 `unit` 之前插一步：**入口 `down` 拆上一轮部署（只拆服务、不删 ns）**；`down` 不可用（入口未暴露或不可达）→ 记「竞争环境」并在报告标注「该轮耗时不可作基线」。
- 不动证据形状 / 指纹 / 门禁判据；只加序列前置与标注口径。
- 顺手把同文件第二个「§8.3 证据入库前复跑门禁」改为 §8.4（重号修复）。

### D4 报告骨架对齐 schema

- 三处对齐：① `templates/qualify-report.md` 补第 7 必选节（实施发现 + 去向 / 待登记清单），节序与 schema 一致；② 「阶段耗时与目标」「图例」降为可选（标注 `optional`）或并入既有节；③ 内容面审计表列数与 schema 一致（5 列）。
- validator 择一：**接线**（在准出前置跑 `report-contract.md` §七 的检查集）或**删声明**（去掉 `[必须]`，改「模板为正文骨架、不设机器校验」）。本 change 选**接线**，因为 D1/D2 已经给准出前置增了两项机械检查，同一处再加一项成本最低。

## Risks / Trade-offs

- [C 表接线后，本轮自己的 C 表先红] → 迭代目录刚建（只有 bootstrap 证据），C 表要随准出补齐；这是「准出产出即合规」的应有代价。
- [目标机不可用时 D2 只能记 not_executed] → 如实记录，不伪造绿；重跑条件由准入侧复核。
- [validator 接线可能让历史报告不通过] → 只对**本轮产出**执行，历史报告不回改（`report-contract.md` §五 lifecycle 已声明「冻结报告不回改」）。
- [D3 增加一次 `down` 会让 T2 变慢] → 换来可比的 unit 基线；只拆服务不删 ns，重跑成本低。

## Migration Plan

1. 提交 D1（C 表前置接线 + 模板示例），先让准出产出合规；
2. 提交 D4（报告骨架与 validator 接线），使报告可机械复核；
3. 提交 D2（static 批次收证 + runs 断言）；
4. 提交 D3（T2 序列隔离 + §8.3 重号修复）；
5. 全部提交后跑一次准出前置门禁自测（用本轮迭代目录）。

回滚：各提交独立，回滚单点即恢复原门禁强度；C 表 / 报告的历史件不受影响。

## Open Questions

- 无（D4 的 validator 取舍已在本次决策中定为「接线」；如实施中发现 `report-contract.md` §七 检查集与模板不可机械对齐，按「删声明」降级并留痕）。
