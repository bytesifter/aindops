# Proposal：wire-priority-contract-consumers

## Why

优先级判据（`norms/AGENTS-priority.md` v0.1）的行内记法把「总分 [标签]」追加进「证据（短指针）」列；台账全表回填（提交 `7041f417`）落地后暴露三处问题：①分数混入证据流，机械消费只能正则抠——checker 接线在即，正则是最脆的接面；②证据列违背自身「短指针」契约（最长行 577 字符）；③三行首评注记自造格式，造成行间不一致。复评裁决已定：**评分应为独立列**。本 change 同时承接 `declare-priority-rules` 明确划出的接线边界（四 skill 标准指针 + checker 断言「另开 change」）与 F-34 待裁决项，把优先级契约的**消费方接线**一次收口。

## What Changes

- **判据正文修订**（`norms/AGENTS-priority.md`，版本 0.1 → 0.2）：§二步骤 4「写行内」措辞、§七 问题行 / 需求行记法改「评分」独立列；§六 落 F-34 裁决结论（「P0 + 已派发」组合合法性）。
- **台账迁移**（`dev-notes/issues.md`）：开放表新增「评分」列（插「影响」与「优先级」之间），22 条开放行分数迁入，证据列恢复纯指针；三行「（首评：…）」注记撤销；表头指针行与版本同步（1.5 → 1.6）。
- **checker 同步**：`skills/_shared/tests/check_issue_ledger.py` 开放表 9 列（表头名单、位置解包、docstring）+ 评分列格式断言 + 按 F-34 裁决落 P0 状态断言；`test_check_issue_ledger.py` 夹具与新用例同步；`.dsh/` 分发副本同轮同步。
- **校准补遗**：F-33 / F-34 / F-35 / F-36 首评逐维依据落本 change design（与 `declare-priority-rules` §D9 同构），作为判据 §十 校准锚点的延伸；台账三行注记随迁移撤销。
- **四 skill 指针接线**：`and-feature-qualify` / `and-feature-admit` / `and-env-tidy` / `and-feature-discard` 标准各一行「登记与定级义务」指针（declare-priority-rules D8 的第三处入口）。
- **需求表记法**：`## 优先级` 表加「评分」列的措辞进判据 §七；无存量行迁移（判据 §九 旧行不追溯），未来需求表首用落地。

## Capabilities

### New Capabilities

（无——本仓不设 specs：`AGENTS.md` §六.9「openspec/ 仅作变更工作台，不设 specs」，`openspec list --specs` 为空。）

### Modified Capabilities

（无——本 change 的行为面 = 规范正文 + 台账数据 + 守卫脚本，均为文件级事实，无能力 spec 可挂；`.openspec.yaml` 声明 `skip_specs: true`。）

## Impact

- `norms/AGENTS-priority.md`：正文 §二 / §六 / §七 + 版本号。
- `dev-notes/issues.md`：表结构（8 → 9 列）+ 22 行迁移 + 表头指针行 + 版本。
- `skills/_shared/tests/check_issue_ledger.py` + `test_check_issue_ledger.py`：表结构解析、断言集、夹具。
- `.dsh/skills/_shared/tests/` 两文件部署副本同轮同步（注意：`.dsh/.andops-manifest.json` 工作区存在无关未提交改动，实施时不得混入提交）。
- 四个收口 skill 的 `references/` 标准文件各一行指针。
- **兼容性（BREAKING）**：checker 按表头名单与列数断言，迁移后的 9 列台账对旧 checker 即刻全红——台账迁移与 checker 同步**必须同轮落地**；判据 §七 旧记法（行内追加）随 0.2 废止，登记方按新记法写入。无 API / 依赖变化。
