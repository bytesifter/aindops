# Design

## 上下文与约束

- 现状：`project_session_dirs(master_dir)` 的候选集 = `normalize(master_dir)` ∪ `master/.agents/worktrees/*`（现存目录），再按 `mangled_name` 正向计算会话根目录；只收**实际存在**的会话目录（`dsh_source.py:171-195`）。
- 后果：会话的 `cwd` 若指向已删 worktree，其 mangled 目录不在候选集内 → 整目录的会话行被跳过且无记因（`dsh_sessions.scan` 只遍历传入的 `pairs`，`dsh_sessions.py:115-118`）。
- 约束：只读面（[禁止] 写 / 删 / 调宿主 CLI）；归属以**会话目录**为准（dir 权威，`cwd` 只作校验）；三态纪律（`ok` / `partial:<n>` / `degraded:<reason>`）。

## 决策

### D1 枚举面从「活 worktree 推导」改为「宿主会话根全域 + 项目前缀归属」

新增 `project_session_dirs` 的第二来源：遍历 `~/.dsh/sessions/*` 全部目录，取「mangled 名以项目锚点前缀开头」者：

- 项目锚点前缀 = `mangled_name(master_dir)` 去掉尾部 `--`（本仓 = `--D-code-andops`）；
- 边界判定：前缀后**必须**紧跟 `-` 或 `--`（避免 `--D-code-andops2--` 之类相邻项目误收）；
- 对入选目录做首帧 / 投影 `cwd` 校验：`cwd` 落在 `master_dir` 或 `master_dir/.agents/worktrees/*` 之下才收；不符 → 记 `degraded:cwd-mismatch` 并排除（fail-closed）。

返回映射 `{目录: worktree|None}`：无法匹配现存 worktree 的记 `None`（由调用方投影为 `directory = worktree-missing`）。

### D2 归属态与 `directory` 三值

`scan` 产出的会话行 `directory` 取值闭集：① 现存 worktree 路径；② master 路径；③ `worktree-missing`（原 cwd 保留在 `cwd_hint` 字段，仅报告侧可读）。第三态**不**参与「会话 → 工作树」归属判定（避免把已删树复活成归属）。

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
| 把 `worktree-missing` 当成可回收归属 | D2 明确第三态不参与归属；删除仍归会话通道（另案） |

## 上游引用

- `docs/architecture/lines/environment.md`
- `skills/_shared/references/inventory-contract.md`（数据面 / 三态 / 记因）
- `skills/_shared/references/lifecycle-object-contract.md` §二 A 表 `session`
- `norms/AGENTS-deploy.md` §八
