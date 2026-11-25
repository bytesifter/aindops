# Tasks

## 1. 引擎判定（先测后实现）

- [x] 1.1 写用例：`skills/_shared/tests/test_worktree_merge_check.py` 三例——(a) `not_needed` 理由称「test_units 未声明 systest 层」且声明面 `andops` 有 systest → `allowed=false` 且 reason 含「与声明面矛盾」；(b) `not_needed` 理由不构成否定声明（如「本轮无运行时改动」）→ 不阻断，`notes` 含「声明面含该层义务」；(c) 声明面无该层 → 不阻断、无提示。验证：实现前 (a) 红（当前放行），(b)(c) 绿。
- [x] 1.2 实现：`skills/_shared/worktree_merge_check.py` 层循环中 `not_needed` 分支读 `_expected_units_for(layer, units)`；按 D1 三条同时成立即入 `reasons`，否则声明面覆盖时入 `notes`。验证：1.1 三例转绿；既有用例不回归。

## 2. 语义面与模板

- [x] 2.1 `skills/_shared/references/gate-rubric.md` §三 `waiver` 补判据：`not_needed` 理由 [必须] 引用声明面结论（文件 + 行，或「人判」+ 依据 + 人 + 时间），无引用记 `needs_human`。验证：该行含「引用声明面结论」与「needs_human」。
- [x] 2.2 `skills/_shared/templates/dev-notes/test-plan.md` 分层表态说明补一句「理由 [必须] 与声明面一致；不要保留与表态段互斥的『建议全 needed』类散文」。验证：`python skills/_shared/tests/test_dev_notes_templates.py` 全绿（骨架小节与 4 反引号约定不受影响）。

## 3. 同步与集成复核

- [x] 3.1 `python skills/_shared/local_copy_sync.py` 同步 `.dsh/skills`；`python skills/_shared/tests/check_skill_copy_sync.py` rc=0；`check_norms.py .` rc=0。验证：三命令 rc=0。
- [x] 3.2 以本迭代 test-plan 形态的临时 fixture 实跑门禁（本迭代三件套在准出阶段起草，树内暂无 test-plan）：`not_needed` 层的理由不构成 D1 矛盾即放行，结论（含 `notes` 文本）写入验证报告。验证：引擎输出可复核。

## Workflow follow-up

- 归档后由 `and-feature-admit` 关闭台账 F-149。
