# Tasks

## 1. porcelain 解析扩展

- [ ] 1.1 编写测试：`skills/_shared/tests/test_worktree_inventory.py` 增用例——porcelain 面板含 `detached` 记录（无 `branch` 行，有 `HEAD` 行）、`locked` / `prunable` 行、以及非注册目录差集输入；断言 `target_worktrees` 记录字段与 `detached` 判定。验证：新用例在实现前红、实现后绿。
- [ ] 1.2 实现代码：`fetch_target_branches` 内 porcelain 解析拆为 `_parse_worktree_records`（有/无 `branch` 行两态 + `locked` / `prunable` 带入），保留既有 `_parse_worktree_branches` 语义供 `worktree_attached` 复用。验证：既有用例不回归，新用例转绿。

## 2. 非注册目录与三态

- [ ] 2.1 编写测试：断言 `unobserved:<reason>` 时 `target_worktrees = None`（[禁止] 空集冒充）、`unregistered` 差集本地计算、`target_worktree_summary` 计数与行集一致。验证：用例覆盖三态与差集两侧。
- [ ] 2.2 实现代码：ssh 脚本加 `ls -1` 目录面板，与注册树路径对拍得 `unregistered_dirs`；新增 `target_worktrees` / `target_worktree_summary` / `target_worktrees_source` 字段并接入 variants（`--only` / `--item`）。验证：`python skills/_shared/worktree_inventory.py --master-dir <本仓>` 输出含新字段且 JSON 可解析。

## 3. 契约与报告同步

- [ ] 3.1 文档：`skills/_shared/references/inventory-contract.md` 数据面补 `target_worktrees` / `summary` / `source` 与记因口径；`skills/_shared/references/lifecycle-object-contract.md` §二 A 表 `target-worktree` 的 `identity_pattern` 泛化为 `~/.andops/worktrees/<project>/<worktree-name>`（`object_type` / `lifetime` / `owner` / `validation` 不变）；`skills/_shared/templates/governance-report.md` 补稳定小节。验证：两文件字段名与实现一致（grep 对拍），`check_lifecycle_object_list.py` rc=0。
- [ ] 3.2 测试：C 表闭集回归——用一条 detached 树实例构造 C 行（`object_type = target-worktree`、`identity_value` 为 path）跑 `check_lifecycle_object_list.py`，断言 rc=0。验证：实例通过；并记明该 checker 只校 `object_type` ∈ A、`lifetime` / `owner` / `state` 与闭集，**不校 identity 形态**——形态守卫不在本 change 范围，若需另立后续 change。
- [ ] 3.3 测试：跑全量盘点脚本对目标机 101 一次，确认 detached 树与非注册目录进入输出、`source` 为 `observed`，并把结果落 `test-reports/`。验证：输出对象数与目标机 `git worktree list` 实测一致。

## Workflow follow-up

- Archive the change after the project's review requirements are satisfied.
- Verify the archived result.
