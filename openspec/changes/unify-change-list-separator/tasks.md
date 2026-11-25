# Tasks

## 1. 共享切分函数（先测后实现）

- [x] 1.1 写用例：新建或扩展 `skills/_shared/tests/test_dev_notes_layout.py`——三种合法分隔（`,` / `，` / `、`）各返回正确名字列表且 `error=None`；含 `/` 或 `|` → `items` 为空、`error` 含「非法分隔符」。验证：实现前函数不存在（导入失败），实现后全绿。
- [x] 1.2 实现：`skills/_shared/dev_notes_layout.py` 增 `split_change_list(raw) -> (items, error)`（去空白、去反引号、闭集 `,，、`）。验证：1.1 用例全绿。

## 2. 两消费方接入

- [x] 2.1 `skills/_shared/worktree_merge_check.py` 的 `read_iter_declaration` 与 `read_iter_declaration_at`（`:182` / `:209`）改调共享函数；`error` 非空时进 `iteration_binding.reasons`（阻断且可读）。验证：新增用例——非法分隔页脚 → `iteration_binding.status=violated` 且 reason 含「非法分隔符」；合法页脚 → `status=ok`。
- [x] 2.2 `skills/_shared/worktree_branch_changes.py` 的 `iter_declared_changes`（`:79`）改调共享函数；`error` 非空时写入 `collect()` 的 `reason`，页脚名字不入 `carried`，其余来源（分支 / diff / 工作树）照常生效。验证：`test_worktree_branch_changes.py` 新增用例——非法分隔时不误纳名字且 `reason` 可读。
- [x] 2.3 同文同集断言：同一份 README 文本分别喂两入口，断言两侧 change 集合相等（三种合法分隔各一组）。验证：该用例在 `test_worktree_merge_check.py` 或跨模块用例中通过。

## 3. 测试助手与同步

- [x] 3.1 `skills/_shared/tests/test_worktree_merge_check.py` 的页脚助手（`:1715` 的 `", ".join`）改参数化 `sep`（默认 `", "`），非法分隔用例显式传 `/`。验证：既有用例不回归；新用例走参数化助手。
- [x] 3.2 `python skills/_shared/local_copy_sync.py` 同步 `.dsh/skills`；`python skills/_shared/tests/check_skill_copy_sync.py` rc=0。验证：两命令 rc=0。

## Workflow follow-up

- 归档后由 `and-feature-admit` 关闭台账 F-150。
