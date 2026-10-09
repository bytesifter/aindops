# 单元测试报告 reframe-reports-human-readable

- 时间：2026-10-09 12:43:58
- 应用：3381949a6a784e6d7ad92b28025c45963eec03d0
- 分支：feature/reframe-reports-human-readable
- 档位（profile）：delivery
- 标准版本：1.4

## 摘要

- 用例数：68
- 通过：68
- 失败：0
- 覆盖率：不适用（未采集覆盖率）
- 结论：pass

## 明细（smoke 档可省略）

| 用例 | 结果 | 备注 |
|------|------|------|
| `skills/_shared/tests`（worktree_* / merge_check / check_* 等） | pass | 与下一行同批 `pytest` 运行 |
| `skills/and-validate-article/tests` | pass | 批次合计 68 passed |
| `check_no_loose_defaults.py` / `check_no_action_verbs.py` / `check_declaration_keys.py` / `check_skill_copy_sync.py` | pass | 4 项确定性契约校验，均 0 命中 |
| `openspec validate --all` | pass | 12 passed / 0 failed |

## 关键风险

- 本 change 为纯文本（模板 + references + 副本），无运行时产物；unit 覆盖模板/契约的确定性校验，不覆盖报告"可读性"的主观面。
