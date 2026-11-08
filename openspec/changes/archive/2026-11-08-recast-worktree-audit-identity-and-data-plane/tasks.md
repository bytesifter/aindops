# Tasks

## 1. 采集契约与脚本（数据面换代）

- [x] 1.1 改写 `skills/_shared/references/inventory-contract.md`：数据源表补 `opencode db` 三条查询（Q1 `project` / Q2 `session_v2` / Q3 `worktree`）与三级回退顺序；「CLI 回退」章改为 db → API → CLI 且逐级记因；写入四条护栏（SELECT 闸 / argv 数组 / schema 指纹 / 禁碰 db 文件）与「空集 ≠ 失败」判定；输出 JSON 增 `sessions[].time_idle` 与 `session_source: "db"` 等取值；版本记录补条目。验证：契约内可 grep 到三条 SQL、`time_idle`、`db-failed`，且旧有键一个未删。
- [x] 1.2 `worktree_inventory.py` 新增 `opencode_db(sql, opencode_bin)`：先过 40 位 projectID 校验与 SELECT 前缀闸，`run([opencode_bin, "db", sql, "--format", "json"])` 调用，坏 SQL / 非零退出返回 `(None, "db-failed:<...>")`；同时修 `run()` 的 BOM 解析（`lstrip("\ufeff")`）。验证：新增单元测试覆盖「非 SELECT 被拒」「空集 `[]` 视为成功」「坏 SQL 记为 db-failed」「带 BOM 可解析」四例并全绿。
- [x] 1.3 `resolve_project_id` 改走 Q1：取全表后在 Python 侧按 `normalize` + 小写比较 `project.worktree`，命中回 `resolved`，否则 `not-found`；db 失败才回退 `GET /api/project`，再回退完整 id 入参。验证：单测覆盖三条路径；本机实跑 `--master-dir D:/code/andops` 得 `3381949a…` 且 `project_id_source = "resolved"`（不再出现 `arg` / `api-failed`）。
- [x] 1.4 `fetch_sessions` 改走 Q2：读 `session_v2`，归一 `{id, title, projectID, time_idle, time_updated, time_created, directory, parent_id, category}`；同目录多会话按「顶层 `parent_id is null` + `time_idle` 最新」作主标题并在 `correlations` 计条数。db 失败回退 API，再回退 CLI（BOM 已修）。验证：单测覆盖多会话选主、`time_idle` 优先、三级回退 source 标注；本机实跑 myagent 得 20 条 worktree 会话且标题非空。
- [x] 1.5 `fetch_worktrees_api` 改走 Q3，`orphan_records` 由「Q3 ∖ `git_worktrees`」机械产出（两侧 `normalize` + 小写比较）；Q3 失败才回退 API。验证：单测覆盖「记录在 git 无」与「git 在记录无」两类差集；本机实跑 andops 的 `orphan_records` 与手工差集一致。
- [x] 1.6 用 `site_last_activity` 的会话侧改取 `time_idle`（不可得回退 `time_updated` 并记 `session_clock`）；`sessions[]` 与既有键向后兼容。验证：`pytest skills/_shared/tests/test_worktree_activity_fields.py skills/_shared/tests/test_worktree_inventory.py` 全绿，且新增用例证明同一会话 `time_idle` 早于 `time_updated` 时以 `time_idle` 计活跃。

## 2. 报告口径（身份换代）

- [x] 2.1 `audit-standards.md` §3.2 行结构改双层：主表按现场立目（`现场(会话标题) | 在做什么 | change / 进度 | 活跃 | 建议下一步`），无现场在途（B/C）单列附表；一个现场多 change 行内并列、[禁止] 拆行；保留 `载体A/B/C` 字母前缀与进度来源标注。验证：§3.2 可 grep 到「主表」「附表」「标题为索引」，且不再出现「行键 = change」的单层定义。
- [x] 2.2 §5.1 明确三层分工：会话标题升级为**索引信号**（无会话时以 HEAD 提交主题兜底并标「信号弱」），[禁止] 单独以标题充当主要内容（陷阱 4 条款保留）；§5.2 现场型活跃的会话侧改 `time_idle`。验证：两条「[禁止]」仍在，且 `time_idle` 出现在 §5.2 取源表。
- [x] 2.3 §四 E3 改机械判据：`worktree` 表 ∖ `git worktree` = 注册表幽灵、`git worktree` ∖ `worktree` 表 = 无会话孤儿；处置对账仍指针引用 `and-env-tidy` 标准。验证：E3 行可 grep 到「差集」，且无复述 tidy 判据正文。
- [x] 2.4 §六 只读红线改写：元数据 [必须] 经 `opencode db` SELECT 只读查询（失败按回退链记因）；[禁止] sqlite3 或任何方式直接打开 db 文件；[禁止] 非 SELECT。验证：红线三条完整、无「API 是版本化契约面」旧表述残留。
- [x] 2.5 §七 收口：结论页现场行 [禁止] 出现目录 / 分支 / 提交短哈希（地址只入证据附录，附可粘贴 `git -C` 命令）；头部记因由 4 行增为 5 行（新增「口径版本 + opencode 版本 + 命中表名」）；组装顺序、`#` 回指、动作词表、排版禁令原样保留。验证：§七 可 grep 到第 5 行记因与地址下沉条款，且 0.5 的四条排版禁令一条未删。
- [x] 2.6 补 §七 与文末版本记录，版本 0.5 → 0.6。验证：`git diff skills/and-worktree-audit/references/audit-standards.md` 仅落 §3.2 / §5.1 / §5.2 / §四 E3 / §六 / §七 / 版本记录 / 版本号；§一 / §二 / §5.3 / §八 无 diff。

## 3. 编排层与装配面

- [x] 3.1 `SKILL.md` 同步：安全红线改为 `opencode db` SELECT 只读口径；义务 L0 补「db 一审 + 回退记因」；Step 1 与 Step 5 的口径指针改双层看板；frontmatter description 提及双层看板 / 会话标题人话索引；版本 0.3.0 → 0.4.0 并补版本记录。验证：`python -c "import yaml;yaml.safe_load(open('skills/and-worktree-audit/SKILL.md',encoding='utf-8').read().split('---')[1])"` 通过，且 SKILL.md 未复述 §七 正文。
- [x] 3.2 同步装配面副本：运行 `python skills/_shared/local_copy_sync.py`（或按入口等价路径），使 `.opencode/skills/and-worktree-audit/` 与源仓一致。验证：`python skills/_shared/tests/check_skill_copy_sync.py` 通过；副本 `SKILL.md` 版本为 0.4.0、`audit-standards.md` 为 0.6。
- [x] 3.3 跑规范与契约守卫：`python skills/_shared/tests/check_skill_contracts.py`、`check_skill_residue.py`、`check_skill_self_ref.py` 全绿。验证：三个守卫零退出；新增函数无死引用、无标准外动词。

## 4. 集成验收

- [x] 4.1 在 myagent 实跑采集：`python skills/_shared/worktree_inventory.py --project 540c5ad6… --master-dir D:/code/myagent --json`。验证：`session_source = "db"`、worktree 会话 ≥ 20 条且标题非空、`sessions[]` 带 `time_idle`、`project_id_source = "resolved"`、`orphan_records` 非靠 API 供数。
- [x] 4.2 在 myagent 实跑一轮审计报告，按 proposal「验收」四条自查：每现场有人话标题（无会话标「信号弱」或以 HEAD 主题兜底）、幽灵 / 孤儿为表差集判定、头部有口径版本行、结论页无目录 / 分支 / 哈希。验证：报告落 `dev-notes/analysis/`，四条逐项对照通过；B/C 无现场 change 全部出现在附表。
- [x] 4.3 在 myagent 执行 `and update` 刷新装配面副本后重跑一次审计，确认不再读 0.1.1 旧副本。验证：`D:/code/myagent/.opencode/skills/and-worktree-audit/SKILL.md` 版本为 0.4.0，且第二次报告与第一次结论一致（仅时效差异）。

## Workflow follow-up

- 按 `and-feature-qualify` 走测试与准出，产出测试报告；按 `and-feature-admit` 合入 master 并归档本 change。
- 归档后核对 `dev-notes/analysis/` 新旧两轮报告的口径版本行，确认历史报告不重排。
