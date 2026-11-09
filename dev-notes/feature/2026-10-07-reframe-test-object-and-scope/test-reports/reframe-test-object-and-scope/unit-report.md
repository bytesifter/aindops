# 单元测试报告 reframe-test-object-and-scope

- 时间：2026-10-07 11:14:45
- 应用：andops
- 分支：feature/reframe-test-object-and-scope
- 档位（profile）：delivery
- 标准版本：1.1

## 摘要

- 用例数：67
- 通过：67
- 失败：0
- 覆盖率：未测量
- 结论：pass

## 明细

| 目录 | 用例数 | 结果 | 备注 |
|------|--------|------|------|
| skills/_shared/tests | 41 | pass | 收口 / 看管共享引擎（inventory / gate / classify / merge_check / ops_gate / branch_changes） |
| skills/and-validate-article/tests | 26 | pass | 文章校验引擎 + 缓存 |
| 合计 | 67 | pass | 约 0.43s |

## change 完整性前置门禁

- 判定：`worktree_merge_check.py --dir . --change reframe-test-object-and-scope --completeness-only` → `total 10 / done 9 / incomplete 1`
- 未完成：`4.4 运行 and-norm-audit 对改动后体系抽查`（apply 阶段验证步骤）
- 交人判：判为**可放行**（4.4 后续补），留痕于此。

## 关键风险

- 无（失败：0）。本次变更为规范正文（`norms/AGENTS-test.md` §一 / §1.2、`AGENTS.md` §二、`norms/AGENTS-code.md` L36）与 openspec 变更产物，无新增行为代码。
