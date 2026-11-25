# Proposal

## Why

盘点的会话面自称全量，实际静默缺行：`dsh_source.project_session_dirs` 只枚举「master 目录 ∪ 现存 worktree 目录」的 mangled 会话根，工作树一旦被回收，其会话目录就掉出候选集——**归属到已删 worktree 的会话从此不被扫描**。F-157 实测：`~/.dsh/sessions/--D-code-andops--/` 磁盘 68 个会话目录（扣除 4 个已归档顶层应扫 64），引擎只出 63，差集恰为子代理会话 `663e6b84`（其 `dir` = 已删 worktree `reclaim-and-fingerprint-scope`），且 `source_reasons.sessions` 无任何漏扫记因。这违反「未观测 [禁止] 记空集」的记因纪律：处置面把不可见面当「无对象」，面外闲置会话只能靠宿主工具交叉核对偶然兜住。

## What Changes

- **枚举面扩展**：项目会话目录集从「活 worktree 推导」扩为「`~/.dsh/sessions/` 全域中按项目前缀归属 + 首帧 / 投影 cwd 校验」——含已删 worktree 的孤儿会话目录；碰撞（前缀交叠）fail-closed 记 `ambiguous`，不猜测。
- **归属态沿用既有三值（不新增枚举）**：未匹配任何现存 worktree 的会话按 `category = orphan` 归口（`directory` 保留原始 cwd），不再因目录不存在而被丢弃——`category` 的 `master` / `attached` / `orphan` 三值已由 `inventory-contract.md` 与引擎投影定义，新增值会与既有契约冲突。
- **记因显式化**：`source_reasons.sessions` 增逐类计数（`orphan-dirs:<n>` / `skipped:<reason>`），漏扫必须留痕；三态纪律沿用（失败记 `degraded:<reason>`，[禁止] 空集冒充）。
- 落点：`skills/_shared/dsh_source.py`（目录发现）、`skills/_shared/dsh_sessions.py`（归属与记因）、`skills/_shared/references/inventory-contract.md`（数据面与记因口径）。

## Capabilities

### New Capabilities

（无——本项目不设 specs，见根 `AGENTS.md` §六.9；`.openspec.yaml` 声明 `skip_specs: true`）

### Modified Capabilities

（无）

## Impact

- `skills/_shared/dsh_source.py`（`project_session_dirs` 扩面 + `ambiguous` fail-closed）
- `skills/_shared/dsh_sessions.py`（`scan` 归属态与 `reasons` 逐类计数）
- `skills/_shared/tests/test_dsh_sessions.py`（新增孤儿目录 / 碰撞 / 记因用例）
- `skills/_shared/references/inventory-contract.md`（`source_reasons.sessions` 口径）
- 台账承接：F-157；关联 F-138（子会话归档通道，通道侧不同对象）

## 上游引用

- 愿景：`docs/charter.md` §七（环境环）
- 架构：`docs/architecture/lines/environment.md`
- 契约：`skills/_shared/references/inventory-contract.md`（数据面 / 三态 / 记因）、`skills/_shared/references/lifecycle-object-contract.md`（A 表 `session`）
- 规范：`norms/AGENTS-deploy.md` §八、`skills/_shared/references/safety-redlines.md`（只读面）
