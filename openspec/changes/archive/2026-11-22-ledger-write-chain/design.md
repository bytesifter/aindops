# Design：台账写链闭环

动机见 `proposal.md`「Why」；本文件只写「怎么改」。

## Context

- **写入口现状**：`cmd_append`（`ledger.py`）→ `append_event`（CAS 追加）→ `commit_event`（`git add` 事件文件 + 两本投影 → commit）。`commit_event` 已经 add 投影，但**渲染发生在写盘之外**，所以 add 的是旧件。
- **回退机制已有**：`commit_event` 失败时 `_remove_event_line` 移除本次事件行并报错（`rolled_back` 语义已实现），本 change 复用同一回退路径。
- **payload 结构**：F 册开放行 9 列（`编号 / 领域 / 问题 / 证据（短指针）/ 影响 / 评分 / 优先级 / 状态 / 去向`）；D 册 8 列（缺「领域」）；`validate_event` 当前只校事件骨架。
- **表结构守卫**：`check_issue_ledger` / `check_demand_backlog` 已有「投影 ≡ render(events)」对拍与状态闭集断言，但**没有表体行形态断言**。
- **复核入口**：`verify_dispatch_targets` 用 `_git(root, branch --show-current)` 判 master，并以 `root / .agents/worktrees / feat_dir` 作树路径；`_master_root(root)` 已实现「任意 worktree → 主树」解析。

## Goals / Non-Goals

**Goals:**
- 一次 `append` 结束即「事件 + 投影 + 提交」三面一致，不再需要人工补渲染。
- 畸形 payload 在写入面被拒，不进投影。
- 断表在 checker 面可判，不再靠人眼。
- 终态复核在 master 侧与目标树内都能执行，结论一致。

**Non-Goals:**
- 不改事件 schema 的既有字段语义（只增必填键断言）。
- 不改投影渲染算法（`render_ledger` / `_render_table` 不动）。
- 不重写历史台账（存量断表如有，按现场修复，不改历史事件）。
- 不改 dispatch 六步与承接三段格式。

## Decisions

### D1 `commit_event` 内先渲染，失败同退

`commit_event` 在 `git add` 之前调 `render_to_files(root)`；渲染 findings 非空 → 走与提交失败同一回退路径（移除本次事件行 + 报错 + `rolled_back`）。新增 `render` 子命令（`ledger.py render`），供人工补渲染与排障使用。

- 理由：把「写事件」与「投影一致」绑成一次事务边界；调用方不必知道渲染存在。
- 替代否掉：让每个写 mode skill 自己调 render——接口泄漏、必然有人忘。
- 成本：每次 append 多一次全量重放（毫秒级）。

### D2 `validate_event` 增 payload 必填键

按 `type` 分级：
- `register`：F 册必须含 9 键、D 册 8 键（键名与 checker `OPEN_HEADER` 一致）；
- `编号` 键：所有 type 的 payload 只要含 payload 就必须有 `编号`（否则投影首格为空）；
- `update` / `grade` / `dispatch`：至少含一个变更列（`状态` / `去向` / `评分` / `优先级`），空 payload 拒。

- 理由：畸形行的根因就是「缺键静默」，在写入面拦成本最低。
- 替代否掉：只在 checker 面报——红在提交之后，已经产生了畸形提交。

### D3 表行插入模板 + 断表断言

- 四 skill 的写入义务段固化三句：① 表行插入 [禁止] 带前导 / 尾随空行；② [禁止] 以「表尾 + 空行 + 标题」为插入锚；③ 插入后 [必须] 用 `check_issue_ledger` / `check_demand_backlog` 复核。
- `check_issue_ledger` 与 `check_demand_backlog` 增断言：`## 开放…` 与 `## 已关闭…` 两张表的表体连续行之间 [禁止] 出现空行（空行 = 断表）。
- 现场复核：本轮实扫 `dev-notes/issues.md` 无断表；`backlog.md` 同样复核后再上线断言。

- 理由：用 checker 把「人眼发现」换成「机械红」；写入义务只写三句，不复述表结构。
- 替代否掉：只在 skill 义务里写「注意不要加空行」——历史上已证明无效。

### D4 `dispatch-verify` 双入口

`verify_dispatch_targets` 改为：

1. 用 `_master_root(root)` 解析主树（任意树调用都能定位）；
2. 当前分支 == `feature/<feat_dir>` 且 `root` 的 `git rev-parse --show-toplevel` == 主树下 `.agents/worktrees/<feat_dir>` → **树内复核**：校验该树已注册、分支绑定、条目命中；
3. 当前分支 == master → **master 侧复核**：维持原「三名一致 + `--require-worktree`」；
4. 其余（游离树 / 分支与 feat_dir 不符）→ 红并给出「两侧允许的位置」提示。

- 理由：脚本应能在任何合法位置复核，而不是要求人记住「只能在 master 跑」。
- 替代否掉：改 skill 第 6 步为「master 侧复核」——把矛盾转嫁给流程，且树内复核仍有真实用途（迁入后立刻验）。
- 不变式：无论哪侧，「三名一致」与「树已注册」都必须成立。

## Risks / Trade-offs

- [历史台账若有断表，断言上线即红] → 上线前先实扫两本台账；如发现，现场修复后再落断言（本 change 允许先修后上线）。
- [渲染失败率上升导致写动作更容易失败] → 与提交失败共用回退路径，失败面可控；渲染是纯内存重放，失败极少。
- [树内复核可能放过「树未注册」] → D4 第 2 步显式校验 `git worktree list` 注册与分支绑定，不放宽。

## Migration Plan

1. 提交 D1（render 动词 + commit_event 内渲染）——后续所有写动作立刻受益；
2. 提交 D2（payload 断言）——上线前扫一遍近月的 append 事件确认无缺键；
3. 提交 D3（四 skill 义务 + checker 断表断言）——上线前实扫两本台账；
4. 提交 D4（双入口复核）；
5. 全量回归（`test_check_issue_ledger` / `test_check_demand_backlog` / `test_workitem_ledger` / 契约测试）。

回滚：各提交独立；D1 回滚后退回「人工补渲染」，不产生假状态。

## Open Questions

- 无（F-143 的三选一已在 D4 定为「脚本适应流程」；若实施中发现 `_master_root` 在 linked worktree 下解析异常，退化为「树内只校验分支绑定」并留痕）。
