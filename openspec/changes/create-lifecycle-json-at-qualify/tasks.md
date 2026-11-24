# Tasks

## 1. 门禁判定（先测后实现）

- [ ] 1.1 编写测试：`skills/_shared/tests/test_worktree_merge_check.py` 增 `lifecycle_instance` 用例——(a) 迭代目录无 `lifecycle.json` → `fail` 且 reason 含 F-161 路径；(b) 有合法实例 → `pass`；(c) 实例缺 `iteration` / `objects` 键 → `fail`；(d) 历史迭代（非本轮被触碰）缺件不影响判定。验证：实现前红、实现后绿。
- [ ] 1.2 实现代码：`skills/_shared/worktree_merge_check.py` 增 `lifecycle_instance` 判定块（按 `iteration_binding.iterations` 定位，最小结构校验，缺失给可执行修复路径），输出并入门禁结果 JSON。验证：新用例转绿，既有用例不回归。

## 2. 本轮 C 实例交付

- [ ] 2.1 编写测试：用 `scripts/../skills/_shared/tests/check_lifecycle_object_list.py` 对本轮实例跑一遍，断言 rc=0（`object_type` / `last_action` / `next_action` 均在 A / B 表，`state` ∈ §4.2 闭集）。验证：实例存在且 checker 绿。
- [ ] 2.2 实现/产出：按本轮**实际发生**的动作产出 `dev-notes/feature/2026.11.24-reclaim-chain-closure/lifecycle.json`——至少含 `commit`（本轮提交）、`target-worktree`（`/root/.andops/worktrees/andops/feature/reclaim-chain-closure`）、`k8s-ns`（`andops-feature-reclaim-chain-closure`）、`job`（unit 两个句柄，收证后 `reclaimed`）、`test-evidence`（`latest/`）；[禁止] 写未发生动作的行。验证：checker rc=0。

## 3. 标准与清单同步

- [ ] 3.1 文档：`skills/and-feature-qualify/SKILL.md` 义务段补「创建 / 更新本轮 C 实例表」；`skills/and-feature-qualify/references/verify-standards.md` §三 前置门禁新增「C 实例存在」条目（红即停，[禁止] 以「admit 会补」放行）。验证：两处含义务与门禁条目，且与 `lifecycle-object-contract.md` §四 只留指针不复述。
- [ ] 3.2 文档：本迭代 `README.md` 的 `**change 清单**` 增列 `create-lifecycle-json-at-qualify`（本批第 6 条），页脚「最后更新」刷新。验证：清单与 `openspec/changes/` 携带集双向一致（`iteration_binding` 绿）。
- [ ] 3.3 测试：复验——`worktree_merge_check.py --dir . --ref HEAD --profile delivery --iteration 2026.11.24-reclaim-chain-closure` 的 `lifecycle_instance` 判 `pass`；`check_lifecycle_object_list.py .` 对**本轮实例**无新增红（存量 17 处属 F-159，不计入）。验证：两项结论入报告。

## Workflow follow-up

- Archive the change after the project's review requirements are satisfied.
- Verify the archived result.
