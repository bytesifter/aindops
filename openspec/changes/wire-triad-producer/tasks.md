# Tasks

## 1. 门禁补课指引（先测后实现）

- [x] 1.1 写用例：`skills/_shared/tests/test_worktree_merge_check.py` 增两例——(a) 三件套缺件 → `docs_triad.reasons` 含 `and-iteration-draft` 与「人确认分层表态」字样；(b) 三件齐备 → 不含该指引。验证：实现前 (a) 红、(b) 绿。
- [x] 1.2 实现：`skills/_shared/worktree_merge_check.py` 的 `docs_triad` 聚合后，若 `requirements / design / test-plan / cross_refs` 任一非 `ok` 且非 `exempt`，追加**一条**固定指引常量。验证：1.1 两例转绿；`test_worktree_merge_check.py` 既有用例不回归（`pytest skills/_shared/tests/test_worktree_merge_check.py` 全绿）。

## 2. 准出标准义务行

- [x] 2.1 `skills/and-feature-qualify/references/verify-standards.md` §三 第 5 门补义务：三件套缺 → [必须] 先 `and-iteration-draft` 起草（草案不覆盖既有文件）→ 人确认分层表态 → 重跑；[禁止] 以手写补齐当默认路径。验证：该门行含「and-iteration-draft」与「人确认」两要素；`python skills/_shared/tests/check_norms.py .` rc=0（受管标准文件纪律头不破）。

## 3. 同步与集成复核

- [x] 3.1 `python skills/_shared/local_copy_sync.py` 同步 `.dsh/skills`；`python skills/_shared/tests/check_skill_copy_sync.py` rc=0。验证：两命令 rc=0。
- [x] 3.2 在本迭代实跑一次缺件场景（临时目录或本迭代缺件状态）确认指引文字可读、位于 `reasons` 末条；记录输出片段。验证：输出含完整指引句。

## Workflow follow-up

- 归档后由 `and-feature-admit` 关闭台账 F-77。
