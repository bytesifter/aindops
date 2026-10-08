# 单元测试报告 decouple-openspec-charter-andops

- 时间：2026-10-08 16:07:22
- 应用：338194
- 分支：feature/decouple-openspec-charter-andops
- 档位（profile）：delivery
- 标准版本：1.4

## 摘要

- 用例数：42
- 通过：42
- 失败：0
- 覆盖率：未测量（本仓无覆盖率工具配置）
- 结论：pass

## 明细

| 用例 | 结果 | 备注 |
|------|------|------|
| `python -m pytest skills/_shared/tests -q` | pass | 42 passed in 0.55s |
| `python skills/_shared/tests/check_norms.py .` | pass | errors 0 / warnings 0（本变更直接相关） |

## 关键风险

- 本变更为规范文本变更（无代码）：单元证据以规范一致性检查器 + `_shared` 回归套件为主；覆盖率未测量。

## 前置门禁判定（留痕）

- 分支携带 changes：`decouple-openspec-charter-andops`、`tasks-iteration-only`（命名 ∪ diff 派生，`worktree_branch_changes.py`），**均 `complete`** → 放行，无需人判。
- **未决项（留痕）**：两个规范文件（`norms/AGENTS-openspec.md` / `norms/AGENTS-test.md`）的尾部元数据 `最后更新`/`版本` 本轮**未更新**——该项不在任何 change 的 tasks.md 内，按「不擅自扩大改动」处置，属未决，供后续决定。
