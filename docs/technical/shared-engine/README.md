# 共享引擎

## 1. 定位与读者

- **本文**：`skills/_shared/` 的**所有权与调用方矩阵**；契约见 `../../skills/_shared/references/`。
- **读者**：skill 作者、引擎维护者。
- **不覆盖**：各 skill 行为见 `SKILL.md`；规则正文见 `norms/`。

## 决策摘要

- **引擎只读**：不写主干、不合并、不删除；写操作归流程 / 入口 —— 引擎持有写权等于把流程的放行语义搬进代码；被否替代：引擎自带收口动作（§3、§4）。
- **数据面三态 + 拒判**：逐源输出 `ok` / `degraded:<原因>` / `unobserved:<原因>`，源不可信时只可拒判 —— [禁止] 把「取不到」读成「没有」；被否替代：缺数据按空集处理（会静默误判，§3）。
- **单一契约**：同一主题只有一个引擎 / 契约，[禁止] 各 skill 重写 —— 两份实现必然分叉；被否替代：各 skill 内联各自实现（§3）。
- **机械下沉、语义上浮**：机械判定进引擎，语义判断归流程 / 能力 —— 引擎不能替人做判断，也不该被判断污染；被否替代：引擎承担语义（§3）。

上游锚：`../../architecture/system-model.md` §7「mode / contract / 承载形态」（引擎属「机制部分」的承载形态，[禁止] 称其为「载体」）、§5「对象登记」。

## 2. 模块

| 模块 | 作用 | 调用方 |
|---|---|---|
| `worktree_inventory.py` | 盘点 worktree / 分支 / 会话 | tidy / audit / admit |
| `data_plane.py` | 数据面三态与拒判原因码（`ok` / `degraded:<原因>` / `unobserved:<原因>`） | inventory / classify / gate / branch-changes |
| `worktree_classify.py` | 游离态 vs feature 态 | tidy / gate |
| `worktree_gate.py` / `worktree_ops_gate.py` | 入口门禁 | admit / qualify |
| `worktree_merge_check.py` | 合并门禁 / G3 / 证据指纹 | qualify / admit / assess |
| `worktree_branch_changes.py` | 分支变更集 / 分支台账 | qualify / admit / discard |
| `report.py` | 报告渲染 / 校验 | 全部流程 |
| `local_copy_sync.py` | `.dsh` 副本同步 | 验证前 |
| `tests/check_*.py` | 守卫 | 收口套件 / 审计 |

## 3. 不变量

- **只读**：引擎不写主干、不合并、不删除；写操作归流程 / 入口。
- **数据面三态**：盘点逐源输出 `ok` / `degraded:<原因>` / `unobserved:<原因>`（`data_plane`）；源不可信时处置侧只可拒判，[禁止] 把缺数据读成否定事实（判据见 [classify-contract](../../../skills/_shared/references/classify-contract.md)「数据面三态与拒判」）。
- **会话归属取宿主目录**：DSH 会话按 cwd 分目录存放（master ∪ `.agents/worktrees/*`），归属以会话目录为准，首帧 cwd 只作校验（`dsh_source.project_session_dirs`）。
- **单一契约**：同一主题只有一个引擎 / 契约；[禁止] 各 skill 重写。
- **机械 vs 语义**：机械判定下沉引擎；语义判断归流程 / 能力。

## 4. 边界

- 引擎不是 skill，不分发为能力；随 skill 副本分发。
- 引擎不改业务规范；规范归 `norms/`。

**最后更新**：2026-12-10
**版本**：1.3.0
**相关文件**：[../../../skills/_shared/](../../../skills/_shared/)、[../../architecture/system-model.md](../../architecture/system-model.md)
