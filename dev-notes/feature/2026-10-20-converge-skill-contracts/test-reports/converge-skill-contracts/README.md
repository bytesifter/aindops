# 测试报告 —— converge-skill-contracts

- 时间：2026-10-20
- 分支：`feature/converge-skill-contracts`
- 基线提交：`ad35e09`（工作树含本 change 的未提交改动）
- 环境：本仓，`env: skip`（无部署域 / 目标机）

## 一、执行结果

| 项 | 命令 | 结果 |
|----|------|------|
| change 校验 | `openspec validate converge-skill-contracts --strict` | `valid` |
| 单元（新增） | `python -m pytest skills/_shared/tests/test_check_skill_contracts.py -q` | 6 passed |
| 单元（全量） | `python -m pytest skills/_shared/tests skills/and-article-validate/tests -q` | 123 passed |
| 规范一致性 | `python skills/_shared/tests/check_norms.py .` | errors 0 / warnings 0 |
| allow 台账 | `python skills/_shared/tests/check_skill_contracts.py --check-allow` | 0 处问题 |
| 契约守卫（活面） | `python skills/_shared/tests/check_skill_contracts.py` | 五面 0 / 指针式 0 / 旧名 4 |
| 副本同步 | `python skills/_shared/tests/check_skill_copy_sync.py` | 0 处不一致 |
| 副本刷新 | `node cli/bin/and.js update --repo <本 worktree> --yes --allow-dirty-source --no-register` | `updated`，8 个文件变更 |

## 二、未闭合项

- 活面旧名 4 行，全部位于 3 份待归档 spec 的、将被 delta 删除的 requirement 中：
  - `openspec/specs/and-design-system-audit/spec.md` 2 行（`audit-openspec` / `validate-article`）
  - `openspec/specs/and-implementation-audit/spec.md` 1 行（`audit-openspec` / `audit-design-system` / `validate-article`）
  - `openspec/specs/and-norm-audit/spec.md` 1 行（`audit-openspec` / `audit-design-system` / `audit-implementation` / `validate-article`）
- 归档后 [必须] 复跑 `check_skill_contracts.py`，确认旧名归零、指针式保持 0。

## 三、环境层

| 层 | 状态 | 原因 |
|----|------|------|
| 系统内（integration） | `pass` | 见上表 change 校验 / 守卫 / 副本同步 |
| 端到端（e2e） | `not_executed` | `env: skip`，无运行时与目标机 |

**最后更新**：2026-10-20 ｜ **版本**：1.0
