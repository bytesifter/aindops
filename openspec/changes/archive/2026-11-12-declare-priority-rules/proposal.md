# Proposal：declare-priority-rules

## Why

工作项（迭代需求 `R-x` 与问题台账 `F-xx`）的优先级**没有判据**：需求模板要求「给出定级依据、[禁止] 只写等级」却不说什么算 P0；台账头部只声明闭集 `P0/P1/P2`；三件套门禁（`docs_triad`）只判「节非空、无 `<占位>`」，不判依据质量。后果是同档不同义——回收全停（F-21）判 P0、Job 每轮净增长（F-29）判 P1，两者其实是同一类「每轮累积且无主」的缺陷。换个人复评会得到不同档位，分数不可复核、排序不可复现。

同时，传统成本判据在 AI-native 下已失效：本仓实测一次提交可产 418 行（`a2329bb4`），而一轮集成验证固定约 12 分钟且每轮留下 2–4 个 Completed Job 与一份证据。真正的成本是**验证轮次 × 人类介入点**，不是代码行数或人天。

## What Changes

- **新增判据正文** `norms/AGENTS-priority.md`（单一权威）：五维加权标签制（`D1 影响 30` / `D2 频率 25` / `D3 不可逆 20` / `D4 解锁 15` / `D5 成本 10`），含两条保底、分带与「按分数降序取前 N」的排序协议、行内自解释记法、AI-native 弃用清单与已知局限。
- **数值进默认值**：`norms/agents-defaults.yaml` 增 `priority:` 段（权重、标签分值、分带切线、每轮取数 N）；规范正文只引用不写死（`AGENTS.md` §六.5）。
- **发现入口**：根 `AGENTS.md` §二 触发层加一行「登记问题 / 定级需求 / 排批次时加载 `./norms/AGENTS-priority.md`」——`AGENTS.md` 是唯一被宿主无条件注入的读物，缺此行则判据不可发现。
- **就近入口**：`dev-notes/issues.md` 头部加一行指针（登记动作发生在该文件，文件头必读）。
- **校准基准**：`design.md` 落 23 条开放问题 + 5 条历史需求的完整打分表，作为判据的可复核样例（打分口径不依赖个人判断）。
- **不做**（本轮边界）：`and-feature-qualify` / `and-feature-admit` / `and-env-tidy` / `and-feature-discard` 四处标准指针、`check_issue_ledger.py` 的机械校验、需求模板与本台账既有行的重新定档——均属接线与数据校准，另开 change。

## Capabilities

### New Capabilities

无。本仓 `openspec/` 不设 specs（`AGENTS.md` §六.9），本 change 于 `.openspec.yaml` 声明 `skip_specs: true`：本次改的是判据与加载入口，不改变任何可观察的系统行为（无接口、无门禁、无 skill 行为变化）。

### Modified Capabilities

无。

## Impact

| 面 | 触点 | 量 |
|---|---|---|
| 规范 | 新增 `norms/AGENTS-priority.md`（判据正文） | 1 文件，约 130 行 |
| 默认值 | `norms/agents-defaults.yaml` 增 `priority:` 段 | +10 行 |
| 路由 | 根 `AGENTS.md` §二 触发层一行 | +1 行 |
| 台账 | `dev-notes/issues.md` 头部一行指针 | +1 行 |
| 代码 / 门禁 / skill | 无改动（后续 change 接线） | 0 |

无 **BREAKING**：既有台账与需求的 `P0/P1/P2` 取值不失效；判据新增的是「怎么算」，不追溯改写历史结论。
