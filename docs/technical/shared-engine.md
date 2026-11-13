# 共享引擎

## 1. 定位与读者

- **本文**：`skills/_shared/` 的**所有权与调用方矩阵**；契约见 `../../skills/_shared/references/`。
- **读者**：skill 作者、引擎维护者。
- **不覆盖**：各 skill 行为见 `SKILL.md`；规则正文见 `norms/`。

## 2. 模块

| 模块 | 作用 | 调用方 |
|---|---|---|
| `worktree_inventory.py` | 盘点 worktree / 分支 / 会话 | tidy / audit / admit |
| `worktree_classify.py` | 游离态 vs feature 态 | tidy / gate |
| `worktree_gate.py` / `worktree_ops_gate.py` | 入口门禁 | admit / qualify |
| `worktree_merge_check.py` | 合并门禁 / G3 / 证据指纹 | qualify / admit / assess |
| `worktree_branch_changes.py` | 分支变更集 / 分支台账 | qualify / admit / discard |
| `report.py` | 报告渲染 / 校验 | 全部流程 |
| `local_copy_sync.py` | `.dsh` 副本同步 | 验证前 |
| `tests/check_*.py` | 守卫 | 收口套件 / 审计 |

## 3. 不变量

- **只读**：引擎不写主干、不合并、不删除；写操作归流程 / 入口。
- **单一契约**：同一主题只有一个引擎 / 契约；[禁止] 各 skill 重写。
- **机械 vs 语义**：机械判定下沉引擎；语义判断归流程 / 能力。

## 4. 边界

- 引擎不是 skill，不分发为能力；随 skill 副本分发。
- 引擎不改业务规范；规范归 `norms/`。

**最后更新**：2026-11-13
**版本**：2.0
**相关文件**：[../../skills/_shared/](../../skills/_shared/)、[../architecture/system-model.md](../architecture/system-model.md)
