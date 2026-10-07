# 单元测试报告 restore-norm-consistency-gate

- 时间：2026-10-07 15:23:52
- 应用：andops
- 分支：feature/restore-norm-consistency-gate
- 档位（profile）：delivery
- 标准版本：1.2

## 摘要

- 用例数：68
- 通过：68
- 失败：0
- 覆盖率：未测量
- 结论：pass

## 明细

| 目录 | 用例数 | 结果 | 备注 |
|------|--------|------|------|
| skills/_shared/tests | 42 | pass | 共享引擎（inventory / gate / classify / merge_check / ops_gate / branch_changes）+ 新增规范一致性检查器用例 |
| skills/and-validate-article/tests | 26 | pass | 文章校验引擎 + 缓存 |
| 合计 | 68 | pass | 约 0.55s |

## 契约与规范一致性校验脚本（确定性）

| 脚本 | 结果 |
|------|------|
| check_no_loose_defaults.py | 通过（默认常量散落 0 处命中，扫 27 文件） |
| check_no_action_verbs.py | 通过（共享契约动作动词 0 处命中） |
| check_declaration_keys.py | 通过（声明面空头键 0 缺失） |
| check_skill_copy_sync.py | 通过（`skills/` 与 `.opencode/skills/` 副本 0 不一致） |
| **check_norms.py（本次新增）** | 通过（规范一致性 errors=0 warnings=0） |

## change 完整性前置门禁

- 判定：`worktree_merge_check.py --dir . --change restore-norm-consistency-gate --completeness-only` → `total 15 / done 15 / incomplete 0` → **complete**，无需人判。

## 关键风险

- 无（失败：0）。本变更为规范体系自带检查器恢复 + 审计发现协议：新增 `check_norms.py` 六类确定性判定，并以 `test_check_norms.py` 承载**注入样本反向验证**（层归属双向不一致 / 引用目标缺失 / 失效章节锚 / 章号错位 / 元数据缺或重复 / 加粗模态 / 散文 SHALL·MUST / 中英夹杂强调词），并含闸门反向验证（注入元数据违规 → 收口套件拦下；还原 → 通过）。
