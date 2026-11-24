# Tasks

## 1. porcelain 解析扩展

- [x] 1.1 编写测试：`skills/_shared/tests/test_worktree_inventory.py` 增用例——porcelain 面板含 `detached` 记录（无 `branch` 行，有 `HEAD` 行）、`locked` / `prunable` 行、以及非注册目录差集输入；断言 `target_worktrees` 记录字段与 `detached` 判定。验证：新用例在实现前红、实现后绿。实测：`test_fetch_target_side_worktrees_detached_and_unregistered` 覆盖 detached / locked / prunable / 非注册目录四态。
- [x] 1.2 实现代码：`fetch_target_branches` 内 porcelain 解析拆为 `_parse_worktree_records`（有/无 `branch` 行两态 + `locked` / `prunable` 带入），保留既有 `_parse_worktree_branches` 语义供 `worktree_attached` 复用。验证：既有用例不回归，新用例转绿。实测：解析落入 `_parse_worktree_records`（含 `bare` 行判定）；`worktree_attached` 改由 records 推导；`fetch_target_branches` 保留为兼容包装，改调 `fetch_target_side`（一次 ssh 出分支 + 工作树两面）。

## 2. 非注册目录与三态

- [x] 2.1 编写测试：断言 `unobserved:<reason>` 时 `target_worktrees = None`（[禁止] 空集冒充）、`unregistered` 差集本地计算、`target_worktree_summary` 计数与行集一致。验证：用例覆盖三态与差集两侧。实测：`test_fetch_target_side_unobserved_and_ls_missing` 覆盖 unobserved 与 `ls` 子面缺失（`unregistered: null` + `undecidable: ls-unavailable`）。
- [x] 2.2 实现代码：ssh 脚本加 `ls -1` 目录面板，与注册树路径对拍得 `unregistered_dirs`；新增 `target_worktrees` / `target_worktree_summary` / `target_worktrees_source` 字段并接入 variants（`--only` / `--item`）。验证：`python skills/_shared/worktree_inventory.py --master-dir <本仓>` 输出含新字段且 JSON 可解析。实测：新增 `LS_MARK` 面板；差集本地计算并**路径前缀对齐**注册树实际前缀；`FILTER_TYPES` / `FACE_SOURCE_KEYS` / `_SUMMARY_FACES` 三表同轮登记（`test_target_worktrees_face_registered_in_filter_and_source_keys` 断言）。

## 3. 契约与报告同步

- [x] 3.1 文档：`skills/_shared/references/inventory-contract.md` 数据面补 `target_worktrees` / `summary` / `source` 与记因口径；`skills/_shared/references/lifecycle-object-contract.md` §二 A 表 `target-worktree` 的 `identity_pattern` 泛化为 `~/.andops/worktrees/<project>/<worktree-name>`（`object_type` / `lifetime` / `owner` / `validation` 不变）；`skills/_shared/templates/governance-report.md` 补稳定小节。验证：两文件字段名与实现一致（grep 对拍），`check_lifecycle_object_list.py` rc=0。实测：三文件同轮改（契约行 / A 表占位符 / 报告「目标机游离工作树」契约小节）；仓级 checker 的 rc=1 来自存量 F-159 legacy 实例，非本轮引入。
- [x] 3.2 测试：C 表闭集回归——用一条 detached 树实例构造 C 行（`object_type = target-worktree`、`identity_value` 为 path）跑 `check_lifecycle_object_list.py`，断言 rc=0。验证：实例通过；并记明该 checker 只校 `object_type` ∈ A、`lifetime` / `owner` / `state` 与闭集，**不校 identity 形态**——形态守卫不在本 change 范围，若需另立后续 change。实测：`test_target_worktree_detached_identity_passes` 实例校验零 findings（15 例全绿）。
- [x] 3.3 测试：跑全量盘点脚本对目标机 101 一次，确认 detached 树与非注册目录进入输出、`source` 为 `observed`，并把结果落 `test-reports/`。验证：输出对象数与目标机 `git worktree list` 实测一致。实测：`target_worktrees_source=observed`、`summary={attached:1, detached:0, unregistered:2}`，两个非注册目录（`dev-notes` / `feature`）与 F-85 证据一致；证据落 `test-reports/target-worktree-inventory.md`。

## Workflow follow-up

- Archive the change after the project's review requirements are satisfied.
- Verify the archived result.
