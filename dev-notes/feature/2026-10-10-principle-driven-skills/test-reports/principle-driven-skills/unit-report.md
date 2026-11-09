# 单元测试报告 principle-driven-skills

- 时间：2026-10-09 20:26:01
- 应用：338194
- 分支：feature/principle-driven-skills
- 档位（profile）：delivery
- 标准版本：1.5

## 摘要

- 用例数：69
- 通过：69
- 失败：0
- 覆盖率：未测量（本仓无覆盖率工具配置）
- 结论：pass

## 明细

| 用例 | 结果 | 备注 |
|------|------|------|
| `python -m pytest skills/_shared/tests skills/and-validate-article/tests -q` | pass | 69 passed in 0.72s |
| `check_norms.py .` | pass | errors 0 / warnings 0 |
| `check_base_definition.py`（本轮新增不变量校验） | pass | 0 处违规 |
| `check_no_action_verbs` / `check_declaration_keys` / `check_no_loose_defaults` / `check_skill_copy_sync` | pass | 全 0 |
| `openspec validate --all` | pass | 14 passed / 0 failed |

## 关键风险

- 本变更为规范 + skill 契约文本（测试对象「运行时行为」本身不存在）：单元证据以「契约体系自身一致性」守卫集为主；覆盖率未测量。
- 本变更新增确定性守卫 `check_base_definition.py`（基础定义不变量），已接入 pytest 套件（`test_check_base_definition.py`）。

## 前置门禁判定（留痕）

- 执行入口门禁：非 master（`feature/principle-driven-skills`）→ 放行。
- change 完整性前置门禁：`worktree_merge_check.py --completeness-only` → `{total:18, done:18, incomplete:0}` → 放行，无需人判。
- 分支携带 changes：`principle-driven-skills`（`worktree_branch_changes.py --base master`），**complete** → 放行。
- 合并档位：`worktree_merge_check.py` → `tier=1`（tasks 无「实现」任务）、`allowed=true`、`reasons=[]`。
- 同步主干：本地 `master`（`96bb036` "temp"，含未推送在飞 change）经调用者确认按标准字面合并（merge commit `a8faddd`）。
