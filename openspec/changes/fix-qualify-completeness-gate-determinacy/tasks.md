# Tasks

## 1. 共享模块：识别口径扩围与三态

- [x] 1.1 在 `skills/_shared/worktree_branch_changes.py` 识别中叠加「工作树**未提交 / 未跟踪**的 `openspec/changes/<name>/`」来源（判据：`git status` 命中、目录非 `archive` 且含 `.openspec.yaml`；基线带来的干净 change 不计入）；验证：对含未跟踪 change 目录的 temp git 仓运行脚本，输出包含该 change 而不再为 `[]`
- [x] 1.2 为识别结果引入三态结论（complete / incomplete / undecidable）与 reason，使空集不再表达为「全部 complete」；验证：`--json` 输出含 verdict 字段，空集场景 verdict 为 undecidable
- [x] 1.3 更新模块 docstring，说明口径已扩为「命名 ∪ 已提交 diff ∪ 工作树未提交 / 未跟踪」，并澄清与 `worktree_inventory.py`（仅命名 ∪ diff，用于分支关联盘点）的语义差异；验证：docstring 描述与实现一致，人工核对
- [x] 1.4 新增 `skills/_shared/tests/test_worktree_branch_changes.py`，覆盖 detached + 未跟踪 change 目录命中、`archive/` 排除、无 `.openspec.yaml` 目录不命中；验证：`pytest skills/_shared/tests/test_worktree_branch_changes.py` 全绿

## 2. 完整性判定：零任务短路显式化

- [x] 2.1 在 `skills/_shared/worktree_merge_check.py` 的 `--completeness-only`（经 `completeness_verdict`）中，把「change 目录存在但 `tasks.md` 缺失（`total == 0`）」判为 undecidable 而非 complete（`task_completeness` 保持「只报数」不变以不动其契约）；验证：单测断言缺失 `tasks.md` 的 change → verdict undecidable
- [x] 2.2 保持既有字段（`total` / `done` / `incomplete`）向后兼容，verdict / reason 为增量；验证：`pytest skills/_shared/tests/test_worktree_merge_check.py` 全绿且旧断言无回归
- [x] 2.3 扩展 `skills/_shared/tests/test_worktree_merge_check.py` 覆盖 `total 0`、正常 complete、incomplete 三态；验证：pytest 全绿

## 3. skill 正文：门禁消费三态

- [x] 3.1 更新 `skills/and-qualify/references/verify-standards.md` §二：门禁按三态判定，incomplete 与 undecidable 均交人判，SHALL NOT 以空集放行；验证：正文与 `specs/and-qualify/spec.md` delta 的 scenario 一致
- [x] 3.2 同步 `skills/and-qualify/SKILL.md` 中「分支携带 change 的完成度已判」义务的措辞；验证：与 §二 无措辞冲突
- [x] 3.3 更新 `docs/ops-skills-manual.md` 前置门禁条目为新口径（含 undecidable）；验证：该条目不再复述旧口径

## 4. 集成验证

- [x] 4.1 在真实游离态 worktree + 未跟踪 change 目录上复现原缺陷场景，确认门禁不再空集放行；验证：输出携带的 changes 与实际目录一致，verdict 为 incomplete / undecidable 时交人判
- [x] 4.2 在命名 `feature/<change>` + 已提交的规整 worktree 上运行，确认仍判 complete 放行（无回归）；验证：`worktree_branch_changes.py` 输出与既有行为一致
- [x] 4.3 核对 `and-admit` 侧对 `task_completeness` 报数的解读（`total 0` 不再等于无待办）且其分档与契约不变；验证：`and-admit` 在样例 worktree 上的输出与 design D5 一致
