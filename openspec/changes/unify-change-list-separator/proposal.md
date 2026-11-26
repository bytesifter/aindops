# Proposal

## Why

F-150 登记的 change 清单分隔符口径问题，复核后仍是**两套切分**：

```text
skills/_shared/worktree_merge_check.py:182 / :209   re.split(r"[,，、]")     <- 门禁（iteration_binding）
skills/_shared/worktree_branch_changes.py:79        re.split(r"[、,，/|]")    <- 携带集（carried）
```

同一份迭代 `README.md` 页脚，在含 `/` 或 `|` 时两个消费方解析出**不同集合**：门禁判「孤儿 / 声明了没做」，携带集却把一段名字当两个 change。切分规则没有单一权威，是口径漂移的结构性来源（F-150 实证：顿号页脚致 5 条 change 被判孤儿，靠人工改声明脱困）。

另一处缺口：无回归用例——`test_worktree_merge_check.py` 的页脚构造助手只用 `", ".join`（ASCII 逗号），顿号与非法分隔符都没有覆盖。

## What Changes

- **单一权威**：在 `skills/_shared/dev_notes_layout.py` 增 `split_change_list(raw)`——闭集 `,`（半角）/ `，`（全角）/ `、`（顿号），返回 `(items, error)`；两个消费方一律调它，[禁止] 各自维护正则。
- **非法分隔符 fail-closed**：原文含 `/` 或 `|` → 返回 error「页脚 change 清单含非法分隔符（`/` 或 `|`），请用逗号 / 顿号」：
  - `worktree_merge_check` 侧进 `reasons`（`iteration_binding` 判违规，阻断并可读）；
  - `worktree_branch_changes` 侧进 `collect` 的 `reason`（携带集不静默多解）。
- **回归**：三种合法分隔各一例（同一文本两入口集合相等断言）+ 非法分隔一例（两入口都给出明确错误）；测试助手参数化分隔符，不再写死 `", ".join`。
- 不改 `norms/core/AGENTS-docs.md` §1.8 的表态（「逗号分隔」原文不动；顿号作为既有事实被容错，非法分隔符由引擎拒绝）。

## Capabilities

### New Capabilities

（无——本项目不设 specs，见根 `AGENTS.md` §六.9；`.openspec.yaml` 声明 `skip_specs: true`）

### Modified Capabilities

（无）

## Impact

- `skills/_shared/dev_notes_layout.py`（`split_change_list` 单一实现）
- `skills/_shared/worktree_merge_check.py`（`read_iter_declaration` / `read_iter_declaration_at` 改调共享函数）
- `skills/_shared/worktree_branch_changes.py`（`iter_declared_changes` 改调共享函数）
- `skills/_shared/tests/test_worktree_merge_check.py`、`skills/_shared/tests/test_worktree_branch_changes.py`（回归与助手改造）
- 台账承接：F-150

## 上游引用

- 页脚声明面判据：`norms/core/AGENTS-docs.md` §1.8（迭代 `README.md` 页脚 `**批次**` / `**change 清单**`）
- 迭代↔change 绑定：`norms/flow/AGENTS-openspec.md` §六
- 携带集口径：`skills/_shared/worktree_branch_changes.py`（单一权威）
- 台账承接：F-150
