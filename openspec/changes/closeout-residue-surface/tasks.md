# Tasks

## 1. 盘点引擎：目标机 bare 仓分支枚举

- [x] 1.1 在 `skills/_shared/worktree_inventory.py` 新增 `fetch_target_branches(master_dir)`：经 ssh 目标机只读执行一条 `git -C <base clone> for-each-ref --format='%(refname:short)|%(objectname)' refs/heads` 与一条 `git worktree list --porcelain`，按分支名求差，产出 `target_branches` 每行 `{name, tip_sha, worktree_attached, worktree_path, merged_to_master, behind_master, subject, last_commit_unix}`。验证：`python skills/_shared/worktree_inventory.py --project= --master-dir . --json` 输出含 `target_branches`，且逐行 `tip_sha` 匹配 `^[0-9a-f]{40}$`。
- [x] 1.2 祖先判定在本机对象库执行（单条 `git rev-list --objects --all` 建集合 / `git merge-base --is-ancestor`），[禁止] 逐条 ssh 判祖先；本机缺对象时 `merged_to_master: null` 并记 `undecidable` 原因。验证：`python -m pytest skills/_shared/tests/test_worktree_inventory.py -q` 新增用例覆盖「已合并 / 未合并 / 对象缺失」三态并全绿。
- [x] 1.3 失败语义落地：`target_branches_source ∈ {observed, unobserved:<reason>}`，未观测时 `target_branches: null`（[禁止] 用 `[]` 冒充空集）。验证：单测断言不可达场景返回 `null` + `unobserved:*`；`[]` 仅出现在 `observed` 且确无分支的分支上。
- [x] 1.4 在 `skills/_shared/references/inventory-contract.md` 的「输出 JSON 结构」增 `target_branches` / `target_branches_source` 字段与降级三态说明。验证：`python skills/_shared/tests/check_contracts.py` 通过，且 `grep -n "target_branches" skills/_shared/references/inventory-contract.md` 命中字段与 `unobserved` 两处。

## 2. 盘点引擎：已归档会话候选集

- [x] 2.1 在 `skills/_shared/dsh_sessions.py` 抽出内部单次扫描（目录枚举 + 首帧 / 投影读取），`build_sessions` 保持返回 `(sessions, reasons)` 不变；`skills/_shared/worktree_inventory.py` 的既有调用零改动。验证：`python -m pytest skills/_shared/tests/test_dsh_sessions.py -q` 全绿，且引擎实跑 JSON 的 `sessions` 内容与本改动前逐字段一致（用一次改动前后 `--json` 对比）。
- [x] 2.2 新增 `build_archived_sessions(project_dir, home=None)` 返回 `archived_sessions`（`id` / `title` / `directory` / `dir_path` / `size_bytes` / `mtime_unix` / `idle_days` / `archived=true`），来源 = `archivedSessionIds ∩ 目录存在`。验证：单测用 fixture 造「已归档且有目录 / 已归档无目录 / 未归档」三例，断言列表只含第一类且与 `sessions` 的 id 集合**无交集**。
- [x] 2.3 引擎装配 `archived_sessions` / `archived_sessions_source`（`dsh` 源失败记 `unobserved:<reason>`，[禁止] 记空集）。验证：`python skills/_shared/worktree_inventory.py --project= --master-dir . --json` 出现两字段；`python -m pytest skills/_shared/tests/test_worktree_inventory.py -q` 有用例断言降级路径。
- [x] 2.4 在 `skills/_shared/references/inventory-contract.md` 的「DSH 输出要点」增 `archived_sessions` 字段与「`sessions` 语义不变」的边界说明。验证：`python skills/_shared/tests/check_contracts.py` 通过，`grep -n "archived_sessions" skills/_shared/references/inventory-contract.md` 命中。

## 3. 盘点引擎：stash 清单

- [x] 3.1 在 `skills/_shared/worktree_inventory.py` 新增 `fetch_stashes(master_dir)`：`git stash list` 取 ref / message / base commit，`git show --name-status <ref>` 取改动文件面，产出 `stashes` 每行 `{ref, commit, message, base_branch, files[], restorable, unreachable_files[]}`。验证：`python -m pytest skills/_shared/tests/test_worktree_inventory.py -q` 新增用例断言字段齐全，且无 stash 时返回 `[]` + `stashes_source="git"`。
- [x] 3.2 `restorable` 判定复用「内容可由 git 还原」的机械投影：每个改动文件的 stash 侧 blob 是否在 `git rev-list --objects --all` 可达集合内；不可达文件入 `unreachable_files`。验证：单测构造「全可达 / 含 1 件不可达」两例，断言 `restorable` 分别为 `true` / `false` 且 `unreachable_files` 精确命中该文件。
- [x] 3.3 引擎输出 `stashes_source`（`git` / `unobserved:<reason>`），失败 [禁止] 落 `[]`。验证：单测断言非 git 目录返回 `null` + `unobserved:*`。
- [x] 3.4 在 `skills/_shared/references/inventory-contract.md` 增 `stashes` / `stashes_source` 字段与「`restorable` 的判据指针 = `skills/_shared/references/safety-redlines.md` §三」（只指不抄）。验证：`python skills/_shared/tests/check_contracts.py` 通过，`grep -n "stashes" skills/_shared/references/inventory-contract.md` 命中。

## 4. 报告模板：三个契约小节

- [x] 4.1 在 `skills/_shared/templates/governance-report.md` 增三个稳定小节：`## 目标机分支残留（无主）`、`## 已归档会话（可删候选）`、`## stash 残留`，位置固定在 `## 已合并载体残留（无主）` 之后、`## 生命周期对象清单` 之前；每节含表格骨架 + 「空集也 [必须] 落行」说明。验证：脚本断言三个标题各出现 1 次且行号顺序满足上述相邻关系（新增 `skills/_shared/tests/test_governance_report_template.py` 用例）。
- [x] 4.2 「填写规则」节为三小节各增一条：判定来源（盘点 JSON 字段）、空集写法、「候选 ≠ 授权」纪律（指向 `skills/and-feature-discard/references/discard-standards.md`）。验证：同一测试断言三小节在「填写规则」中各有对应条目（按小节名+关键词匹配）。
- [x] 4.3 模板「版本记录」追加一行（日期 + 一句话）。验证：`grep -c "目标机分支残留" skills/_shared/templates/governance-report.md` ≥ 1 且版本记录新增行可检索。

## 5. 标准同步：tidy 与 discard 的候选来源

- [x] 5.1 `skills/and-env-tidy/references/governance-standards.md` §四 / §八 增三类对象的**审计义务**（只读枚举 + 落小节），正文以指针引用报告模板与 `inventory-contract.md`，[禁止] 复述列语义。验证：`python skills/_shared/tests/check_skill_contracts.py` 通过；`grep -n "目标机分支残留\|已归档会话\|stash 残留" skills/and-env-tidy/references/governance-standards.md` 三个小节名各命中。
- [x] 5.2 `skills/and-feature-discard/references/discard-standards.md` §二 / §三 把候选来源从「三小节」扩为「六小节」，并写明「会话 / stash 候选 ≠ 授权，删除仍按 §四 逐对象授权与复验」。验证：`check_skill_contracts.py` 通过；grep 命中六小节名且新增「候选 ≠ 授权」句。
- [x] 5.3 两份标准的「最后更新」与「版本」字段同步递增。验证：grep 两文件的 `最后更新` 行日期为本次改动日。

## 6. tidy 的盘点委托改实态口径

- [x] 6.1 `skills/and-env-tidy/SKILL.md` 的「[必须] 委托 `and-worktree-audit`，无报告即停」改为：复用最近一份盘点报告（按目录名排序 + 头部标识校验，[禁止] 用 mtime）→ 命中记 `inventory_source=reuse:<路径>`；未命中则自跑 `worktree_inventory.py` 并记 `inventory_source=self-run:<reason>`。验证：`check_skill_contracts.py` 通过；grep 断言 SKILL 含 `inventory_source` 且不再含「无盘点报告 → 停」整句。
- [x] 6.2 `governance-standards.md` §八 的报告要求补 `inventory_source` 记法（与 `数据面` 行同处）。验证：grep 命中 `inventory_source`；`check_skill_contracts.py` 通过。
- [x] 6.3 与 §5.1 的三类审计义务对齐：确认 SKILL 的委托段不重复列三小节内容（只留指针）。验证：grep 断言 SKILL 中三个小节名 **0 命中**（正文只在标准里）。

## 7. 四份 SKILL 的五段近重复收编

- [x] 7.1 新增 `skills/_shared/references/closeout-orchestration.md`，承载五段正文：门禁三件套、长动作异步、内容面审计路由、标准驱动、与共享模块的协作边界；每段带稳定 §锚。验证：`python skills/_shared/tests/check_contracts.py` 通过；grep 五个锚点标题各命中 1 次。
- [x] 7.2 四份 SKILL（`and-feature-qualify` / `and-feature-admit` / `and-env-tidy` / `and-feature-discard`）各替换为一行钩子 + 指向对应 §锚；安全红线**只留指针**到 `skills/_shared/references/safety-redlines.md`，[禁止] 复制其正文。验证：`python skills/_shared/tests/check_skill_contracts.py` 通过；grep 断言每份 SKILL 含钩子行，且五段旧正文的关键句在四份 SKILL 中 0 命中（逐句列出、逐句断言）。
- [x] 7.3 `skills/_shared/tests/check_skill_contracts.py` 增「四份 SKILL 必须各自引用 `closeout-orchestration.md` 且引用 `safety-redlines.md`」的断言。验证：`python -m pytest skills/_shared/tests/test_check_skill_contracts.py -q` 全绿，且故意删除一份钩子时该断言失败（手工验证后还原）。
- [x] 7.4 同步运行期副本：`python skills/_shared/local_copy_sync.py` → `python skills/_shared/tests/check_skill_copy_sync.py`。验证：两条命令均 rc=0（覆盖 §4–§7 对 `skills/**` 的全部改动）。

## 8. 集成验收（跨组）

- [x] 8.1 结构断言脚本（沿用 §1–§3 字段）：`target_branches` 三类投影之和 = 行数、`archived_sessions` 与 `sessions` 的 id 集合交集为空、每条 `stashes` 都有布尔 `restorable`。验证：`python skills/_shared/worktree_inventory.py --project= --master-dir . --json` 输出经脚本断言 rc=0（数量一律「按现值核对」，[禁止] 写死条数）。
- [x] 8.2 全量单测：`python -m pytest skills/_shared/tests -q`。验证：全绿、0 failed。
- [x] 8.3 守卫套件：`python skills/_shared/tests/check_contracts.py`、`check_skill_contracts.py`、`check_skill_copy_sync.py`、`check_norms.py` 逐个 rc=0。
- [x] 8.4 只读边界自查：确认本 change 未新增任何删除 / 强制动词，未触碰 `skills/_shared/references/safety-redlines.md` 的正文强度。验证：`git diff --stat` 不含 `safety-redlines.md`；`git diff` 中 `grep -n "branch -d\|branch -D\|--force\|worktree remove\|delete_session"` 仅出现在「引用既有纪律」的表述里且无新增调用点。

## Workflow follow-up

- 按项目评审要求完成准入后归档本 change（`openspec archive`）。
- 下一轮 `and-env-tidy` 实跑，产出首份含三个新小节的治理报告；该实跑属后续轮次，不进入本 change 的验收。
