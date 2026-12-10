# Design

## Context

台账事实 = `dev-notes/ledger/events/` 事件流，两本 md 是 `render` 投影。当前 `dispatch-plan` 的候选只带评分 / 状态 / 承接态，证据列不参与任何判定；`close` / `reject` 渲染按 `closed_header` 逐列 `payload.get`，而标准 §十 只给了一套通用键；`retype` 只搬运源行到目标册，引用列不重写。存量开放集 25 条 F + 6 条 D 中，只有 15 条 F 有全可达路径锚（本轮新登记行），其余为文字证据或旧路径。

## Goals / Non-Goals

**Goals:**

- 新登记行证据必须可定位；存量行有可复算的四态审计面，不制造「全表批量改证据」的伪治理。
- `dispatch-plan` 候选带 freshness 与建议，人门能一眼看到「这条证据还立不立得住」。
- close / reject 在四册都能按标准通用键落库；retype 自动改写 M `子项` / T `关联`；update 有修正结构化引用的合法通道。
- 回归：`precommit` 双绿，既有台账测试全绿。

**Non-Goals:**

- 不把「路径 anchor 可达」做成派发阻断门（freshness 只是建议，人仍是唯一门）。
- 不自动改写 `问题` / `证据` / `影响` 自由文本里的旧编号（只改结构化引用列）。
- 不在本 change 修 M / T 册的存量指针（用户口径：本轮只做需求与问题；M/T 各自后续批次处理）。
- 不做证据内容的语义新鲜度判定（只判指针可达 + 行号不越界）。

## Decisions

### D1 证据锚 = 仓根相对路径或 commit，切断面按注册日

`evidence_pointer_ok()` 接受：`` `path` `` / `` `path:line` `` / `` `path:start-end` ``（仓根相对；`../X`、`.local/`、含空白命令行不算）或 7–40 位十六进制 commit。`check_issue_ledger` / `check_demand_backlog` 只对 `EVIDENCE_ENFORCED_SINCE = 2026-12-10` 之后 `register` 的行断言；存量行交给 `evidence-audit` 四态清单。**备选**：全量断言 → 会把 31 条存量行一次打红，迫使批量造假证据，拒绝。

### D2 新鲜度四态以「路径锚」为唯一可判面

`evidence_anchor_status()`：有路径锚且全可达 = `fresh`；部分可达 = `partial`；全不可达 = `broken`；无路径锚（含只有 commit / 纯文字）= `unverifiable`。建议映射：`dispatch` / `redispatch_after_fix` / `close_review` / `manual_review`。只在 `dispatch-plan` 输出，不写台账。**备选**：把 commit 交给 git 校验——需额外进程且离线不可用，本批不引入。

### D3 close / reject 采用「目标册列名优先 + 通用键别名兜底」

引擎 `_closed_cell()` 先取目标册列名，再按语义映射：`关闭依据` ↔ `依据`，`关闭日` ↔ `日期`；`结果` 缺省时 reject 写 `已拒绝`，close 留空交 checker 报。标准 §十 给两套模板，写事件 [推荐] 按目标册列名。**备选**：只保留通用键、引擎内部换列——会让标准与四册 schema 继续两说，拒绝。

### D4 retype 只改结构化引用列

`STRUCTURED_REF_COLUMNS = {"M": ("子项",), "T": ("关联",)}`；`replay_ledger` 收集本批所有 retype 的 `旧 → 新` 映射，在返回前对开放行这两列做编号 token 替换（边界非字母数字 / 连字符）。自由文本不改写，避免误伤证据叙述；提供 `update` 通道（`关联` / `子项` / `证据（短指针）`）供人修正。

### D5 存量盘活以审计清单驱动，不批量重写

`ledger.py evidence-audit` 输出每册四态 + 逐行明细；master 侧只对 `broken` / `partial` 且证据确属旧路径的行发 `update` 事件。无法定位的旧指针（通配符 / 项目私有路径 / 过期 raw）降为文字说明，不再冒充路径锚。审计报告落本迭代 `test-reports/`。

## Risks / Trade-offs

- **切断面后的新行仍可能写空证据**：`evidence_pointer_ok` 只判「有锚」，不判锚内容是否支持结论；语义面仍靠登记评审，本 change 不扩。
- **别名键掩盖跨册误写**：`关闭依据` → D 册 `依据（change / 理由）` 可能把 F 册语义带到 D 册；以标准 §十 的两套模板 + 写事件推荐列名缓解。
- **retype 改写只覆盖两列**：自由文本旧编号仍可能悬空；checker 会报，人工 `update` 修正，不静默。
