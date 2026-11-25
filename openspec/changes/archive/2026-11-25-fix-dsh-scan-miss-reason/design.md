# Design

## 上下文与约束

- 现状：`project_session_dirs(master_dir)` 的候选集 = `normalize(master_dir)` ∪ `master/.agents/worktrees/*`（现存目录），再按 `mangled_name` 正向计算会话根目录；只收**实际存在**的会话目录（`dsh_source.py:171-195`）。
- 后果：会话的 `cwd` 若指向已删 worktree，其 mangled 目录不在候选集内 → 整目录的会话行被跳过且无记因（`dsh_sessions.scan` 只遍历传入的 `pairs`，`dsh_sessions.py:115-118`）。
- 既有投影：`sessions[].category` 三值 `master` / `attached` / `orphan` 由 `directory` 与现存 worktree 目录集自动归口（`worktree_inventory.py:1070-1081`）——目录指向已删 worktree 时**本来就会落到 `orphan`**，无需新增枚举。
- 约束：只读面（[禁止] 写 / 删 / 调宿主 CLI）；归属以**会话目录**为准（dir 权威，`cwd` 只作校验）；三态纪律（`ok` / `partial:<n>` / `degraded:<reason>`）。

## 决策

### D1 枚举面从「活 worktree 推导」改为「宿主会话根全域 + 项目前缀归属」

新增 `project_session_dirs` 的第二来源：遍历 `~/.dsh/sessions/*` 全部目录，取「mangled 名以项目锚点前缀开头」者：

- 项目锚点前缀 = `mangled_name(master_dir)` 去掉尾部 `--`（本仓 = `--D-code-andops`）；
- 边界判定：前缀后**必须**紧跟 `-` 或 `--`（避免 `--D-code-andops2--` 之类相邻项目误收）；
- 对入选目录做首帧 / 投影 `cwd` 校验：`cwd` 落在 `master_dir` 或 `master_dir/.agents/worktrees/*` 之下才收；不符 → 记 `degraded:cwd-mismatch` 并排除（fail-closed）。

返回映射 `{目录: worktree|None}`：无法匹配现存 worktree 的记 `None`（调用方不据此改 `directory`，只用于记因）。

### D2 归属态沿用 `category` 三值，不新增枚举

`scan` 仍只产出既有字段：`directory` = 会话目录推导出的 cwd（原值，不改写、不替换成标记字符串）；归属类别由引擎在归一化阶段按 `directory` 与现存 worktree 集合自动算成 `master` / `attached` / `orphan`（`worktree_inventory.py:1070-1081`）。

理由：`inventory-contract.md` 已把 `category` 闭集定为三值，且 `orphan` 的定义就是「不属于任何 git worktree」——指针指向已删工作树正是该定义的字面情形。另立 `worktree-missing` 值会同时打穿三处：契约闭集、报告分区键、`classify` 的处置矩阵。

[禁止] 用标记字符串（如 `worktree-missing`）替换 `directory`——`directory` 承载可寻址的原始 cwd，替换即丢失唯一还原线索。

### D3 记因显式化

`reasons["sessions"]` 结构化：`source`（既有）+ `orphan-dirs:<n>`（落在前缀内但无现存 worktree 对应）+ `skipped:<reason>`（逐因计数：`cwd-mismatch` / `format-unknown` / `no-session-file`）。任一目录被跳过必须落一类计数；无法归类 → `degraded:unclassified:<n>`。

理由：本轮缺陷的实质是**静默**，不是缺对象；记因先于补对象。

### D4 与 F-138 / F-151 的边界

子会话（`parentSession` 非空）的**归档通道不可用**是宿主通道问题（F-138 / F-151 主题）；本 change 只保证「子会话目录被枚举、行被产出、归属态可读」，不改归档动作。

## 风险与缓解

| 风险 | 缓解 |
|---|---|
| 全域遍历放大 I/O（会话目录多项目） | 只 stat 目录名做前缀预筛，仅命中前缀者才读首帧 / 投影 |
| 前缀误收相邻项目 | 分隔符边界 + cwd 校验双闸；不符记因排除 |
| 误把 `orphan` 归属当「可回收」 | `orphan` 只是归属类别，不产生删除动作；删除仍归会话通道（另案） |
| 有人再度引入新枚举值 | D2 写明闭集与三处打穿点，评审时按此判 |

## 上游引用

- `docs/architecture/lines/environment.md`
- `skills/_shared/references/inventory-contract.md`（`category` 闭集 / 三态 / 记因）
- `skills/_shared/references/classify-contract.md`（`data_plane` 依赖矩阵）
- `skills/_shared/references/lifecycle-object-contract.md` §二 A 表 `session`
