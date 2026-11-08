# 分层测试报告 · 单元（fix-worktree-orphan-residue）

- 层：单元（本地，零依赖）
- 运行位置：当前 worktree `swift-star`（分支 `feature/fix-worktree-orphan-residue`）
- 时间：2026-10-17
- 用例数：67
- 通过：67
- 失败：0
- 覆盖率：未测（本仓无覆盖率工具；以契约检查器 + `openspec validate` 作补充门）
- 关键风险：无（本地零依赖）

## 运行证据

```
python -m pytest skills/_shared/tests/ -q      -> 67 passed
```

补充门（共享契约套件，全部 exit 0）：

```
check_norms.py              0
check_skill_copy_sync.py    0
check_declaration_keys.py   0
check_base_definition.py    0
check_no_action_verbs.py    0
check_no_loose_defaults.py  0
openspec validate fix-worktree-orphan-residue --strict  -> valid
```

## 本轮新增/修改的测试

- `skills/_shared/tests/test_worktree_inventory.py`：`orphan_records` 识别（记录在、git 无）+ 空 projectID 跳过 OpenCode 侧对象 + `resolve_project_id`（canonical 匹配 / not-found）+ `is_full_project_id`。
- `skills/_shared/tests/test_worktree_classify.py`：孤儿记录三态处置（缺目录→purge / 空→purge / 非空→keep / 被活跃会话引用→keep）。
