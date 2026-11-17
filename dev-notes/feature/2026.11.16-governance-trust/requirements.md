# 迭代需求：2026.11.16-governance-trust

- 分支：feature/governance-trust
- 批次：2026.11.16

## 需求清单

- R-1 外部命令解析统一：所有外部命令（openspec / opencode / git）经 which（Windows 按 PATHEXT）解析为真实可执行路径；解析失败记 `unresolved:<name>` 并按数据面退化处理，[禁止] 当成「命令可用但输出空」。
- R-2 DSH 会话归属：会话目录集 = master 目录 ∪ 本仓 `.agents/worktrees/*` 的 mangled 目录（正向计算，只收存在目录）；逐会话归属取其**所属目录**，会话首帧 cwd 只作校验（不符记 mismatch，不改归属）。
- R-3 数据面三态输出：盘点输出 `data_plane`（至少 `changes` / `sessions` / `attribution` / `target_branches` / `stashes` / `worktrees`），三态 `ok` / `degraded:<原因>` / `unobserved:<原因>`；`attribution=partial:<n>` 视同降级；旧输入缺字段按 `degraded:legacy-input`。
- R-4 处置拒判矩阵：结论依赖的源非 `ok` 时，`cleanup`（代码对象 / 游离纯残留）、`recycle`、`purge` 一律降 `keep` 并置 `undecidable=true`；`solidify` / `stuck` / `keep` 不变；`disposal` 闭集不扩。
- R-5 单一原因码：门禁侧（`worktree_gate` G4）与 change 三态判定侧（`worktree_branch_changes`）在 `changes` 源退化时输出同一 `changes_undecidable:<status>`，与 classify 共用同一常量。
- R-6 报告与契约口径：治理报告「数据面」行 [必须] 引用 `data_plane` 三态；`inventory-contract` / `classify-contract` / `governance-standards` / `docs/technical/shared-engine.md` 同步字段与判据指针。
- R-7 判据① 生成物例外：工具生成且不承载人工改动的忽略物按目录白名单（`node_modules/` / `__pycache__/` / `.pytest_cache/` / `.ruff_cache/` / `.mypy_cache/`）免逐件 blob 证据；[必须] 同时满足 gitignore 覆盖、无受跟踪文件、报告逐目录列明；[禁止] 纳入 `temp/` / `runs/` / `build/` / `dist/`。
- R-8 乙档可还原前置：乙档 = 已合并且判据① 全部满足；含不可还原未跟踪 / 忽略件者降逐对象授权（`path=authorized`，走通道 3），判据树第③支给出授权出口（[禁止] `force`）。
- R-9 准入交接：已合并载体带不可还原件时记 `blocked-human`，在「已合并载体残留（无主）」的未收敛项栏标注「不可还原（N 件）」，交 discard 逐对象；[禁止] 假定乙档无损。
- R-10 通道分流演练判据：演练对象按通道 1 / 2 / 3 各 ≥1；逐条记四态 + `path`（clean / whitelist / authorized）+ `proof`（same-path-equal / blob-reachable / null），失败纪律“git 拒绝即停”，证据落治理报告；真实删除归准入后 discard，feature 侧不持删除权。

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 / R-2 / R-3 / R-4 | P0 | 对应台账 F-69（75）/ F-52（74）/ F-28（69）：盘点数据面 fail-open 会让治理结论反转，且每轮复现 |
| R-7 / R-8 | P0 | 对应 F-64（69）/ F-38（72）：判据不可满足 + 授权形态与可还原性错配，目标机 20 棵已合并载体回收活锁 |
| R-5 | P1 | F-28 的门禁投影面：影响面与 R-4 同源，单列以便逐条核验 |
| R-6 | P1 | 口径同步：不修则报告与盘面两套读法，长期漂移 |
| R-9 | P1 | F-38 的交接面：防 admit 继续把脏载体当「乙档无损」 |
| R-10 | P1 | 对应 F-65（62）：演练判据不固定则 9.2 无法承接，欠账永久悬空 |

## 判据摘要

- R-1：`resolve_executable('openspec')` 返回绝对可执行路径（Windows 命中 `.CMD`）；解析失败时 `fetch_changes()` 返回 `([], "unresolved:openspec")`，盘点据此把 `data_plane.changes` 记为 `degraded:unresolved:openspec`（[禁止] 记 `cli`）。
- R-2：构造 master + 两根工作树目录的会话夹具，`project_session_dirs` 返回三条正向映射；工作树会话在盘点里的 `directory` 等于其工作树路径，首帧 cwd 与目录不符时仍按目录归属并记 `cwd=mismatch`。
- R-3：盘点 JSON 含 `data_plane`，六源各带 `{status, reason}`；输入缺该字段时处置侧按 `legacy-input` 拒判（`test_worktree_classify` 的 legacy 用例）。
- R-4：退化夹具下已合并干净分支、未合并无会话分支、孤儿记录分别不产出 `cleanup` / `recycle` / `purge`，而是 `keep` + `undecidable=true`；同一夹具下脏游离态仍为 `solidify`。
- R-5：同一 `cli-failed:boom` 退化输入，`worktree_branch_changes.collect` 的 reason 与 `worktree_gate` 的 reason 以同一 `changes_undecidable:` 前缀开头（`test_data_plane.py` 断言）。
- R-6：`governance-standards.md` 含「数据面三态先于处置」与报告行引用条款；`check_contracts.py` / `check_skill_contracts.py` / `check_docs.py` rc=0。
- R-7：`safety-redlines.md` §三 出现「判据① 例外」与三前提（`git check-ignore` / `git ls-files` / 报告列明）；白名单行不含 `temp/`、`runs/`、`build/`、`dist/`（`test_closeout_standards.py` 断言）。
- R-8：`reclaim-contract.md` 乙档定义含「且判据① 全部满足」，且含「含不可还原内容者不适用本档 → 逐对象授权 / `path=authorized`」；判据树第③支含「逐对象授权后走通道 3」。
- R-9：`integration-standards.md` 回收义务含 `blocked-human` 与「不可还原（N 件）」标注，并明写 [禁止] 假定乙档无损。
- R-10：`discard-standards.md` §九「通道分流演练」含三层通道各 ≥1 的对象选择、四态与 `path` / `proof` 闭集、失败纪律、证据落点；断言其取值闭集与 `reclaim-contract.md` §三 一致。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无（本仓零工作负载；规范与 skill 随包分发，本迭代未改契约形状，目标项目无需迁移） | 否 | 无 |
