# Proposal：台账写链闭环（append 即渲染 / 表行模板 / 复核入口）

## Why

台账的**唯一写入口**自身有三处不自洽，每一处都在最近几轮实测发生：

- **`append` 不渲染投影**：`ledger.py` 没有 `render` 子命令（内部函数 `render_to_files()` 只被 `migrate` 调用），`cmd_append` 追加事件后不重渲染——`commit_event` 虽然把两本 md 一起 `git add`，但加进去的是**旧投影**。于是每次写动作后 `check_issue_ledger` / `check_demand_backlog` 必红，只能人工补调渲染再补一笔「render 投影对齐」提交。本轮派发 11 条锁定时即手工走了这条补偿路径（`d751fd62` 同款）（F-133）。
- **payload 缺键不拦**：`validate_event` 只校 `ts` / `actor` / `type` / `ledger` / `id` 与闭集，**不校 payload 必填键**；缺 `编号` 键时投影首格渲染为空，产出畸形行且无 schema 拦截（F-133 同源）。
- **表行插入无契约，断表反复**：4 天内 5 次引入断表 / 2 次修复，根因是写入以「表尾行 + 空行 + 标题行」为插入锚、替换串再带前导空行；多出的空行在表尾潜伏，下一次插入即显形；`check_issue_ledger` 当前**没有断表断言**，只能靠人眼发现（F-120）。
- **终态复核入口自相矛盾**：`dispatch-verify` 硬要求当前分支 = master，而 `and-workitem-dispatch` 第 6 步要求「迁入后终态复核 `--require-worktree`」——在目标树内跑必红（两条 finding），只能改到 master 侧跑（F-143）。

这三条都落在「台账写链 + 复核入口」，改完才能让写动作一次成型、复核可在两侧执行。

## What Changes

- **append 即渲染**：`ledger.py` 增 `render` 子命令；`commit_event` 提交前先重渲染投影（渲染失败 → 移除本次事件行并报错，事件面与 git 面不产生半提交态）。
- **payload 必填键断言**：`validate_event` 对 `register` 事件校全行键（F 册 9 列 / D 册 8 列），并统一校 `编号` 键必存在；缺键即拒。
- **表行插入模板**：`and-workitem-register` / `-close` / `-dispatch` / `and-feature-admit` 四 skill 的写入义务固化「表行插入不带前导 / 尾随空行、不以标题锚插表行」；`check_issue_ledger` 增断表断言（表体出现空行即红）。
- **复核入口双可达**：`dispatch-verify` 改用仓库既有 `_master_root` 解析主树——master 侧跑维持原「三名一致 + 树注册」校验；目标树内跑时校验「当前树 = 目标 `feat_dir` 树的注册与分支绑定」，两侧均可作终态复核（[禁止] 以「树内跑不了」当作流程豁免）。

## Capabilities

### New Capabilities

- 无（本仓不设 specs，`AGENTS.md` §六.9；本 change 改台账引擎与 skill 写入义务，属实现面，无 spec 级行为声明）。

### Modified Capabilities

- 无。

## Impact

- **引擎**：`skills/_shared/scripts/ledger/ledger.py`（`commit_event` / `cmd_append` / `validate_event` / 新增 `render` 子命令 / `verify_dispatch_targets`）。
- **检查器**：`skills/_shared/tests/check_issue_ledger.py`（断表断言）、`test_workitem_ledger.py`、`test_check_issue_ledger.py`。
- **skill 义务**：`and-workitem-register` / `and-workitem-close` / `and-workitem-dispatch` / `and-feature-admit` 的 SKILL 写入义务段（四份）。
- **标准**：`skills/and-workitem-register/references/ledger-standards.md` §九（落库序列）、`dev-notes/issues.md` 头部（投影生成口径）。
- **台账**：F-133（F-140 已并入）、F-120、F-143（本批已锁定，承接 `2026.11.22-skill-evidence-engine`）。
- **风险**：`commit_event` 内渲染会让每次 append 多一次全量重放（毫秒级，可接受）；断表断言上线后历史台账若真有断表会立刻红——**现场需先复核当前两本台账**（本轮实扫 `issues.md` 无断表）。
