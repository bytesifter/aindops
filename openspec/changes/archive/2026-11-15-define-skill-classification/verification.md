# 实施记录（W7）

- 分支：`feature/define-skill-classification`
- 基线：master `a99951fa`
- 日期：2026-11-14
- 范围：本 worktree（W6 `and-requirement-harvest` 不在；skill 数 = 16，W6 落地后 17）

## 改动文件

| 文件 | 改动 |
|---|---|
| `norms/AGENTS-skill.md` | 删 skill 级「流程类 / 能力类 / 入口层」表；新增 §七 载体与 mode 类型；description 规则；删 14 个归类清单改指 mode-matrix；修死引用 / 章号；版本 3.0 |
| `skills/_shared/references/mode-schema.md` | capability 可带方法；checker 规则补 line / path / contracts / 禁标签；契约族补 `readiness`；版本 2.1 |
| `docs/technical/mode-system.md` | capability 方法；checker 补三项；版本 2.1 |
| `docs/reference/mode-matrix.md` | 声明唯一 skill × mode 清单；版本 2.1 |
| `docs/architecture/system-model.md` | capability 方法；版本 2.1 |
| `skills/_shared/tests/check_skill_contracts.py` | `mode_issues()` 补 `line` / `path` / `contracts` / 禁 skill 级标签；契约族补 `readiness` |
| `skills/_shared/tests/test_check_skill_contracts.py` | 新增 line / path / contracts / 标签负样例（4 例） |
| `.dsh/skills/**` | `local_copy_sync.py` 同步 3 个共享文件 |

## 描述审计

- 审计 16 个 `and-*` SKILL.md 的 `description`（W6 不在本 worktree）。
- 命中「流程类 / 能力类 / 入口层」类型标签：**0**。
- 与 mode 表矛盾：**0**。
- 需重写：**0**（未改任何 description）。

## F-40 证据（本 change 只记「已修」，不整条关闭）

| 子项 | 处理 | 证据 |
|---|---|---|
| Q2 死引用 | `ops-skills-manual.md` 改为 `maintainer.md`；footer `./norms`/`./skills` 改为 `../norms`/`../skills` | `Select-String ops-skills-manual` = 0；`check_norms` 引用存在 0 错误 |
| Q4 章号断裂 | 新增 `## 七、载体与 mode 类型`，§7.1/§7.2 | `check_norms` 章号连续 0 错误 |
| Q5 计数漂移 | 删除「本仓归类（14 个）」清单，改指 `docs/reference/mode-matrix.md` | `Select-String '14 个\|本仓归类'` = 0 |
| Q1 | **未修**，归 W4 `align-norm-tiers` | 本 change 未改根 `AGENTS.md` |
| Q3 | **未修**，归 F-37 | 本 change 未改 `norms/AGENTS-priority.md` |

- F-40 在台账中保持「待修」；待 Q1/Q3 也关闭后由 master 侧 `and-workitem-ledger` 整条关闭。
- 本 change 未写 `dev-notes/issues.md`（`git diff -- dev-notes/issues.md` 为空）。

## 验证

| 命令 | 结果 |
|---|---|
| `python skills/_shared/tests/check_norms.py . --skills-dir skills` | errors 0 / warnings 0 |
| `python skills/_shared/tests/check_contracts.py` | `[contracts] OK` |
| `python skills/_shared/tests/check_docs.py` | `[docs] OK` |
| `python skills/_shared/tests/check_skill_contracts.py` | 0 处命中（模式 0） |
| `python -m pytest skills/_shared/tests -q` | 412 passed |
| `python skills/_shared/local_copy_sync.py` + `check_skill_copy_sync.py` | 0 处不一致 |

## 边界

- D-06「所有 skill 单 mode 化」：**不实施**；记录仍归 W6，本 change 只解释 mode 数 ≠ 类型错误。
- `and-machine-manage` 5 mode（3 flow + 2 capability）按对象生命周期解释；checker 通过。
- 本 worktree 只含 W7；W3/W4/W6 的跨 change 更新在 `Workflow follow-up`，不在本 worktree 执行。
