# Design

## Context

- 准入入口现状：`and-feature-admit` 只按「对象 = 已准出、已推送分支」与执行入口位置触发；`and-feature-qualify` 的改动门槛含文档 / 配置，故纯文书改动同样满足触发。
- 空载体实测：`feature/closeout-report-conformance`、`dsh-e87f0e4b-0e97` 两棵均 `master..HEAD=0`、`status --porcelain -uall` 0 行、`ls-remote` 无远端 ref。
- 证据过期口径：指纹与当前树不符即判 `stale`，下游按「视同未执行」处理，只能重跑全层。
- 台账承载实测：`feature/ledger-systemization` 的 `2acb01ab` 把 master 侧台账变更（7 事件）随分支承载，与 §九 单写者落库口径冲突。
- 同批 `skip-tests-for-non-program` 已引入 `program_surface` 四态与 `gate.paths` 声明；本 change 复用该声明，不另造面清单。
- **已知限制**：F-132 台账自称「F-108 / F-109 为其前置」，F-108（norms 迁移逻辑清点，64 分）仍待修。

## Goals / Non-Goals

**Goals**：入口先判「有没有值得收口的对象」，再判「改动性质」；三类无实质对象各有可留痕的一等结局。

**Non-Goals**：不改准出 / 准入的门禁判据强度（G3 / 三层覆盖定义不变）；不替代 `and-env-tidy` 的载体回收；不改 `waiver` 语义。

## Decisions

### D1 资格三条件（合取）

| 条件 | 机械判据 | 不可判时 |
|---|---|---|
| 已准出 | 门禁 `allowed=true` 且 coverage 记录存在 | 走全流程 |
| 已推送 | `ls-remote` 分支 ref 存在且与本地尖端相等 | 走全流程 |
| 携带实质增量 | 活跃 change ≥1 ∨ 实质 diff 非空（D2） | 走全流程 |

**fail-closed 默认**：任一条件不可判 → 判 `eligible`（继续走原流程），[禁止] 判成不达标。宁可多跑一轮，不可漏收口。

### D2 「实质增量」= 去面后 diff 非空

实质 diff 面 = 全部改动路径 −（`gate.paths.non_program` ∪ `dev-notes/issues.md` ∪ `openspec/changes/` 归档移动）。减去后仍非空 → 实质增量；为空且无活跃 change → 非实质。

- 复用 `skip-tests-for-non-program` 的 `gate.paths` 单一权威，本 change [禁止] 另存一份名单。
- `dev-notes/issues.md` / `backlog.md` / `milestones.md` 属台账写产物，按 D5 不应出现在 feature 分支；若出现，按「文书面」计入可减面并同时记一条冲突 finding。

### D3 三结局（全是一等结局，非豁免）

| 结局 | 触发 | 处置 |
|---|---|---|
| `eligible` | 三条件成立且实质增量非空 | 走原闭环 |
| `evidence-refresh` | 实质增量空，但存在证据 / 文书过期（`stale`） | 轻路径（D4） |
| `no-closeout-object` | 三条件中「实质增量」不成立且无过期证据 | 停止推进，记因，载体交 tidy |

### D4 证据刷新轻路径 = 同树重取证

`evidence-refresh` 时：重跑 checker 与内容面审计，**不重走全层测试、T2 不重跑**，结论记 `refreshed` 且留痕「原指纹 / 新指纹」。

- 边界：仅当 diff ⊆ 证据 / 文书面时启用；一旦出现任何程序面路径，轻路径作废转 `eligible`。
- 与 D-17 的 `covered-by-qualify` 区分：那是**合并侧**（master 重测）的短路，本轻路径是**准出侧**（重取证）的短路，两处判据不共用。

### D5 台账写产物只在 master 侧提交

`ledger-standards.md` §九「落库」增落点句：register / grade / close / dispatch 的产物 [必须] 在 master 侧独立提交；qualify / admit 发现 feature 分支携带 `dev-notes/issues.md` / `backlog.md` / `milestones.md` 改动 → 记冲突 finding 并停，[禁止] 打包进合并。

- 理由：与「写动作以独立提交结束」（§九）与单写者口径一致；这正是本轮两条分支冲突的根因。

### D6 顺序不变量：资格先于改动性质

```
入口 → D1 资格判定 → (eligible) → program_surface 短路判定 → 全跑 / 短路
                 → (evidence-refresh) → 轻路径
                 → (no-closeout-object) → 停 + 交 tidy
```

资格不成立时 [禁止] 做 `program_surface` 判定——两套判据混跑会给出「既不该收口、又判了短路」的矛盾记录。

### D7 与前置 F-108 的关系（已知限制，不在本 change 解决）

F-108 要清点 `norms/` 里的一次性迁移记录与常驻规则。本 change 的可减面清单以**当前** `gate.paths` 声明为准；F-108 结论落地后需复核一次面清单，作为 follow-up 记入台账，不在本 change 内预判结果。

## Risks / Trade-offs

- **[Risk] 资格误杀**（有实质增量被判空）→ 缓解：D1 的 fail-closed 默认（不可判即 `eligible`）+ 三结局均留痕可复核 + 首轮以 advisory 形态只记录。
- **[Risk] 轻路径掩盖真实代码变更** → 缓解：D4 的「任一程序面路径即作废」硬条件，且 `refreshed` 记录原 / 新指纹。
- **[Trade-off] 台账产物改到 master 侧提交** → 意味着 feature 分支无法顺手登记发现，须留「实施发现 + 待登记清单」交 master 侧登记（这正是现行单写者设计，不是新负担）。
- **[Trade-off] `no-closeout-object` 会让部分在册树停在原地** → 接受：停在原地 + 显式交 tidy 优于空跑一轮 full closeout。

## Migration Plan

1. **advisory**：先只输出 `eligibility` 判定值（不停止、不短路），跑一轮观察误判率；
2. **启用**：`gate-rubric.md` 落三结局判据，qualify / admit 义务段接停止条件；
3. **台账落点**：`ledger-standards.md` §九 增落点句，四 skill 义务段同步；
4. **回滚**：判定值保留、消费点改回恒 `eligible` 即回现状。

**最后更新**：2026-11-27
**版本**：1.0
