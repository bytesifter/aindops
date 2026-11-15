# change ↔ 代码一致性核对

- 分支：feature/add-requirement-harvest
- 批次：2026.11.15
- 档位：delivery
- 核对时间：2026-11-15 10:40
- 核对对象：`add-requirement-harvest`、`add-requirement-harvest-iteration`

## 结论

**可复核 CRITICAL 数：0**

| change | 任务 | spec | 结论 |
|---|---|---|---|
| add-requirement-harvest | 19/19 | `skip_specs: true`，不适用 | 无 CRITICAL；D1..D6 与实现一致 |
| add-requirement-harvest-iteration | 9/9 | `skip_specs: true`，不适用 | 无 CRITICAL；四件套与模板一致 |

## findings

### CRITICAL

无（没有任何带 `<file>:<lines>` 证据的 CRITICAL）。

### WARNING

无。

### SUGGESTION

- W6 只做 `and-requirement-harvest`（capability）；D-06“所有 skill 单 mode 化”只记录、未实施，符合 change 边界。
- 迭代 `test-reports/harvest-sample.md` 是样例演练，不是正式台账；D/F 候选仍交 master 侧 `and-workitem-ledger`。

## 说明

- D1（skill = 包 / mode = 类型单位）对应 `SKILL.md` 的 mode 表与 `docs/reference/mode-matrix.md`。
- D2（五轮是推荐方法）对应 `references/harvest-standards.md` 与 `test-plan.md`。
- D3/D4（报告 analysis / 只读）对应 `references/harvest-report.md` 与 `SKILL.md` 安全红线。
- D5（运行 W7 checker、不编辑）对应 `check_skill_contracts.py` 与 `docs` 行。
- D6（D-06 只记录）对应 W6 proposal / design 与 `backlog.md` 未改动。
- 本报告不参与 `and-feature-admit` G3 测试证据输入。

**最后更新**：2026-11-15
**版本**：1.0
