# Proposal

## Why

盘点数据面是所有环境治理结论的唯一输入，但它有三处把「源不可得 / 归属不可判」当成「真实空集」，结论反转且不可复核：

- **F-69（P0 · 75）变更源 fail-open**：`worktree_inventory.py` 的 `run()` 以字面命令名调用 `openspec`。本机实测 `shutil.which('openspec')` 命中 `D:\Program Files\nodejs\openspec.CMD`、`subprocess.run(['openspec','list','--json'])` 抛 `FileNotFoundError`，于是 `fetch_changes()` 返回空集并记 `cli-failed`，而 `build_inventory()` 照常出 JSON；`worktree_classify` 读 `changes=[]` 判「无 in-progress」→ 已合并干净分支直接 `cleanup`。今日治理轮即踩到（`dev-notes/governance/20261116-211500/report.md:6`），靠人工外部 `openspec list` 校对才未误删。
- **F-52（P0 · 74）会话归属折叠**：DSH 会话按 cwd 分目录存放——本仓实测 `~/.dsh/sessions/--D-code-andops--` 27 个会话，两个工作树目录各 1 个（`...-dsh-7d6abda0-796d--`、`...-dsh-c51d59cd-9b35--`）；而 `dsh_source.resolve_project` 只解析 master 目录、`dsh_sessions.scan` 只扫该目录，工作树会话在盘点里根本不存在；`worktree_classify` 把「无会话」当事实，在飞现场可能被判 `recycle`。
- **F-28（P0 · 69）源不可得 fail-open**：`sessions=[]` 且 `session_source=api+cli-failed` 时，`worktree_classify` 仍按空集判 `cleanup`（`dev-notes/issues.md:16`）；同族的 change 门控在 `worktree_merge_check.py` 另有入口，口径需统一。

共同根因：数据面只输出**对象**，不输出「源是否可得 / 归属是否可判」；下游把**缺数据**读成**否定事实**。修复方向不是再加一个捕获分支，而是把数据面状态升为一等输出，使处置在不可信输入上 fail-closed。

## What Changes

- **可执行程序解析统一**（F-69）：`worktree_inventory.py` 的 `run()` / `fetch_changes()` 及同类调用按 `shutil.which` 解析真实可执行文件（Windows PATHEXT 由 which 处理）；解析失败记 `unresolved:<name>` 而 [禁止] 以空集继续运行。
- **DSH 会话根集聚合**（F-52）：`dsh_source` 增「项目会话目录集」= master 的 mangled 目录 ∪ 本仓 `.agents/worktrees/*` 的 mangled 目录（正向计算 `mangled_name` 精确匹配，不做反解与前缀猜测）；`dsh_sessions.scan` 接收目录集，逐会话 `directory` 归属到其所属目录；归属不可判 → `attribution=degraded` 并记因，[禁止] 把该会话读作「无会话」。
- **数据面三态一等输出**（F-69 / F-52 / F-28）：盘点 JSON 增 `data_plane`，逐源输出 `ok` / `degraded:<reason>` / `unobserved:<reason>`，至少覆盖 `changes` / `sessions` / `attribution` / `target_branches` / `stashes`；`worktree_classify` 消费该字段——结论依赖的源非 `ok` 时该对象 `undecidable=true`，`disposal` 只可 `keep` / `solidify`，[禁止] `cleanup` / `recycle`；`worktree_merge_check` 的 change 门控输出同一原因码。
- **报告口径**（`and-env-tidy`）：治理报告「数据面」行 [必须] 引用 `data_plane` 三态，不再写自由文案；数据面不全绿时报告 [禁止] 给出「可清理」结论，只能给「未可判 + 原因」。
- 无 **BREAKING**：只增字段与状态标记，不扩处置值闭集；旧输入缺 `data_plane` 按 `degraded:legacy-input` 处理（默认拒判，见 design §D4）。

## Capabilities

不适用：本仓 `openspec/` 不设 specs（根 `AGENTS.md` §六.9，能力行为归 `skills/` 随包文件），本 change 于 `.openspec.yaml` 声明 `skip_specs: true`。

### New Capabilities

（不适用，同上。）

### Modified Capabilities

（不适用，同上。）

## Impact

| 面 | 触点 |
|---|---|
| 共享引擎 | `skills/_shared/worktree_inventory.py`（`run` / `fetch_changes` / `build_inventory` / `data_plane`）、`dsh_source.py`、`dsh_sessions.py`、`worktree_classify.py`、`worktree_merge_check.py` |
| 测试 | `skills/_shared/tests/test_worktree_inventory.py`、`test_worktree_classify.py`、`test_dsh_source.py`、`test_dsh_sessions.py`、`test_env_inventory_contract.py` |
| 看管标准 | `skills/and-env-tidy/references/governance-standards.md`（数据面三态与结论门槛）、`skills/_shared/references/inventory-contract.md`（能力表 / 降级三态） |
| 文档投影 | `docs/technical/shared-engine.md`（盘点引擎的数据面口径） |
| 台账承接 | F-69 / F-52 / F-28 关闭（准入轮登记，不进本 change tasks） |
| 明确不做 | 收口链可执行簇（F-59 / F-60 / F-61 / F-63 / F-68）、规范分层（W4 / W5）、`prune` 动词余项（F-53） |
