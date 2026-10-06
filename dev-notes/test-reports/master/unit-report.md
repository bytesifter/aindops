# 单元测试报告（master 集成验证）

- 时间：2026-10-06 13:32:41
- 应用：3381949a6a784e6d7ad92b28025c45963eec03d0
- 执行入口：D:/code/andops（master）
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
| skills/_shared/tests | 39 | 39 | 0 | 0.37s | 0 |
| skills/and-validate-article/tests | 26 | 26 | 0 | 0.08s | 0 |
| 合计 | 65 | 65 | 0 | 0.45s | 0 |

覆盖：`worktree_inventory` / `worktree_gate` / `worktree_classify` / `worktree_merge_check` / `worktree_ops_gate` / `worktree_branch_changes` 共享引擎；`and-validate-article` 缓存与引擎。

## 结论

单元层通过（0 失败）。
