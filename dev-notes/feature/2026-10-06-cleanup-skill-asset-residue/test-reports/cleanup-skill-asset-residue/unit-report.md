# 单元测试报告（cleanup-skill-asset-residue 验证）

- 时间：2026-10-06 13:55:13
- 应用：3381949a6a784e6d7ad92b28025c45963eec03d0
- 执行入口：feature/cleanup-skill-asset-residue（当前会话 worktree）
- 层级：单元测试（unit）
- 执行状态：已执行

## 执行命令

```bash
python -m pytest skills/_shared/tests -q
python -m pytest skills/and-validate-article/tests -q
```

## 结果

| 目录 | 用例总数 | 通过 | 失败 | 耗时 | 退出码 |
|------|---------|------|------|------|--------|
| skills/_shared/tests | 41 | 41 | 0 | 0.35s | 0 |
| skills/and-validate-article/tests | 26 | 26 | 0 | 0.12s | 0 |
| 合计 | 67 | 67 | 0 | 0.47s | 0 |

失败：0

覆盖：`worktree_inventory` / `worktree_gate` / `worktree_classify` / `worktree_merge_check` / `worktree_ops_gate` / `worktree_branch_changes` 共享引擎；`and-validate-article` 缓存与引擎。

## 结论

单元层通过（失败：0）。

## 关键风险

- **归档顺序约束（需 and-integrate 遵守）**：本分支为 multi-change（cleanup-skill-asset-residue / compound-verdict-gates / rename-local-governance-to-dev-governance）；`andops-cli` 的「注册清单」需求被 cleanup 与 rename 两个 delta 先后修改，**必须 cleanup 先归档、rename 后归档**，否则 rename 的文本被 cleanup 覆盖、旧名 `and-local-governance` 回归。
