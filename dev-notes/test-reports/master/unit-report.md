# 单元测试报告（master 集成验证）

- 时间：2026-10-08 23:14:09
- 应用：3381949a6a784e6d7ad92b28025c45963eec03d0
- 执行入口：D:/code/andops（master）
- 层级：单元测试（unit）
- 执行状态：已执行
- 档位（profile）：delivery
- 触发：合并 `feature/decouple-openspec-charter-andops` + `feature/add-machine-env-skill`、归档 5 个 change 后，对 master 做集成验证

## 执行命令

```bash
python -m pytest skills/_shared/tests skills/and-validate-article/tests -q
```

## 结果

| 目录 | 用例总数 | 通过 | 失败 | 耗时 | 退出码 |
|------|---------|------|------|------|--------|
| skills/_shared/tests + skills/and-validate-article/tests | 68 | 68 | 0 | 0.59s | 0 |

覆盖：共享引擎（`worktree_inventory` / `worktree_gate` / `worktree_classify` / `worktree_merge_check` / `worktree_ops_gate` / `worktree_branch_changes`）、`check_norms` 规范一致性检查器、`and-validate-article` 缓存与引擎。

## 契约一致性校验（确定性）

| 脚本 | 结果 |
|------|------|
| `check_no_action_verbs.py` | 通过（共享契约动作动词 0 命中） |
| `check_no_loose_defaults.py` | 通过（默认常量散落 0 命中，扫 27 文件） |
| `check_declaration_keys.py` | 通过（声明面空头键 0 缺失） |
| `check_skill_copy_sync.py` | 通过（`skills/` 与 `.opencode/skills/` 副本 0 不一致） |
| `check_norms.py .` | 通过（规范体系确定性一致性：errors=0 / warnings=0） |
| `openspec validate --all` | 通过（11 passed / 0 failed） |

## 附：CLI TypeScript 编译校验

```bash
cd cli && npx tsc --noEmit -p tsconfig.json
```

退出码 0（本轮合并的 `add-machine-env-skill` 改动了 `cli/src/opencode.ts`，编译无错；`--noEmit`，不产出 dist）。

## 结论

单元层通过（0 失败）。本轮合入的 change（`add-discard-skill` / `decouple-openspec-charter-andops` / `tasks-iteration-only` / `add-machine-env-skill` / `rename-seed-to-branch`）未引入回归。
