# Proposal

## Why

台账三面债务叠加，直接削弱「台账可复核」这一治理底座（D-51）：

1. **证据列无形态约束**：`证据（短指针）` 只是自由文本，登记 checker 不校验；开放集 25 条 F + 6 条 D 中绝大多数无可定位锚，结论无法机械复核；存量还有一批旧路径（`and-*` → `aind-*` 更名、`norms/*` 归层搬迁）指向不存在的文件。
2. **派发取数无新鲜度判据**：`dispatch-plan` 只判承接载体四态，不判条目证据是否仍有效；陈旧 / 半真条目会混入派发批次（本轮已遇 F-129 / F-111 类）。
3. **合并判据过宽**：「同证据 / 同影响面合并」把不同文件与条款合成一条，部分修复后条目半真半假、派发时拆不动。

同时两处写链缺陷：

- **F-189**：`close` / `reject` 事件 payload 按 `closed_header` 逐列取值，标准 §十 的通用键（关闭依据 / 关闭日）只对 F 册成立；按标准落 D / M / T 册必然空列 + 投影对拍红。
- **F-190**：`retype` 重放只落目标行，不改写他册 `子项` / `关联` 的结构化引用，悬空引用红；`update` 变更列白名单不含 `关联`，引用修复无合法通道。

## What Changes

- **证据列形态（D-51 ①）**：标准 §三 增「证据列 [必须] 含至少一个仓根相对可定位锚（`path` / `path:line` / `path:start-end` 或 7–40 位 commit）」；`check_issue_ledger` / `check_demand_backlog` 对**注册日 ≥ 2026-12-10** 的行断言，存量行由 `ledger.py evidence-audit` 出四态清单（不阻断）。
- **派发新鲜度（D-51 ②）**：`dispatch-plan` 每个候选带 `freshness` 四态（`fresh` / `partial` / `broken` / `unverifiable`）与建议（`dispatch` / `redispatch_after_fix` / `close_review` / `manual_review`）；引擎只出建议、不自动改台账。
- **合并判据收紧（D-51 ③）**：标准 §三 改为「同一证据指针 + 同一影响面」才可并条；跨文件 / 跨条款 [必须] 分行。
- **close / reject 键名归一（F-189）**：引擎按目标册 `closed_header` 接受通用键别名（`关闭依据` / `关闭日` / `依据`），拒绝默认 `结果=已拒绝`；标准 §十 给出 F 与 D/M/T 两套 payload 模板。
- **retype 结构化引用改写（F-190）**：M 册 `子项`、T 册 `关联` 在 `retype` 重放时按 `旧编号 → 新编号` 自动改写；`update` 变更列扩展 `关联` / `子项` / `证据（短指针）`，自由文本引用由 checker 报红后经 update 修正。
- **存量盘活（D-51 盘活面）**：以 `evidence-audit` 清单为准，在 master 侧用 `update` 事件修正开放 F/D 行的过期指针（M/T 不纳入本批）；不编造证据，无法定位的旧指针降为文字说明。
- 回归：`precommit` 双绿；`pytest` 相关台账套件全绿；`dispatch-plan --reduce` 输出带 freshness 实测。

## Capabilities

### New Capabilities

（无——`.openspec.yaml` 声明 `skip_specs: true`；台账引擎与标准修订，依据根 `AGENTS.md` §六.9「openspec 不设 specs」。）

### Modified Capabilities

（无——同上。）

## Impact

- `skills/_shared/scripts/ledger/ledger.py`（证据审计 / 四态 / close 键归一 / retype 改写 / update 通道 / `evidence-audit` 子命令）。
- `skills/_shared/tests/check_issue_ledger.py`、`check_demand_backlog.py`（新行证据锚断言）。
- `skills/_shared/tests/test_ledger_entry_freshness.py`（新增）、既有台账测试。
- `skills/aind-workitem-register/references/ledger-standards.md` §三 / §八 / §十。
- 台账数据（master 侧 `update` 事件）：开放 F / D 行证据指针修正；不改状态 / 评分 / 去向。

## 触碰路径

```text
skills/_shared/scripts/ledger/ledger.py
skills/_shared/tests/check_issue_ledger.py
skills/_shared/tests/check_demand_backlog.py
skills/_shared/tests/test_ledger_entry_freshness.py
skills/_shared/tests/test_check_issue_ledger.py
skills/aind-workitem-register/references/ledger-standards.md
dev-notes/ledger/events/
```
