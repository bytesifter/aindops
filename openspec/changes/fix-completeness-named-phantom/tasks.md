# Tasks

## 1. 命名命中过存在性（设计 D1/D2）

- [x] 1.1 编写测试：`test_worktree_branch_changes.py` 增「分支名对应 change 目录不存在 → 记 phantom 且 verdict 不受影响」「目录存在 → 正常纳入」用例；验证：先跑出失败断言（TDD 红）
- [x] 1.2 实现：`named_change` 结果按 existence 过滤，`collect` 增 `phantom` 字段，`verdict` 只由真实集聚合；验证：1.1 用例转绿
- [x] 1.3 集成验证：以本轮批次分支实跑 `worktree_branch_changes.py --dir .`，确认 `verdict=complete` 且 `phantom` 含 `skill-evidence-engine`；验证：输出可复核

## 2. 迭代页脚清单作为补充来源（设计 D3）

- [x] 2.1 编写测试：页脚 `**change 清单**` 点到的 change 入携带集；点到不存在的 change 记 phantom + 「声明了但未建」；验证：先跑出失败断言
- [x] 2.2 实现：消费 `read_iter_declaration_at` 的 changes 列表并入携带集（同样过存在性）；验证：2.1 用例转绿
- [x] 2.3 文档更新：`verify-standards.md` §三 第 3 门的 phantom 消费口径（只记不阻断）+ `and-feature-qualify` 报告模板该行说明；验证：`check_skill_contracts.py` 绿

## 3. 回归

- [x] 3.1 全量跑 `test_worktree_branch_changes.py`、`check_contracts.py`、`check_skill_contracts.py`；验证：全部 rc=0
- [x] 3.2 复核准出前置第 3 门在本轮迭代上的实际结论（phantom 可见、verdict=complete）；验证：结论可复核且无假 complete

## Workflow follow-up

- 实施前 [必须] 在 master 侧按治理线派发 F-78（或由人确认在本批树内承接），否则台账承接面不自洽。
- 归档前满足项目评审要求（由上层治理能力从 `openspec list` 的 `complete` 状态驱动）。
