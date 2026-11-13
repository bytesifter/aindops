# worktree 价值盘点报告

## 头部记因（5 行封顶）

- 盘点时刻：2026-11-13 22:29:35
- master tip：`71b8e82a`
- 执行入口：`D:\code\andops`（master worktree）
- 数据面：会话记录 0 / 已保存 worktree 记录 0（均跳过）；git worktree 10、未并入本地分支 4、master 登记 change 2
- 口径与指纹：audit-standards 0.7；`opencode` 不可用（`command not found`）；命中表 0 / 3（`project` / `session_v2` / `worktree` 全未命中）

## 结论页

- `6 个在途，已完成待落地 3 / 实施中 3 / 探讨中 0｜残留 9 条｜待人工确认 6 条｜tip 71b8e82a`
- 只读声明：对被盘现场零写操作；唯一写为本报告与候选清单落盘、显式路径提交。

### 动词要点

**已完成待落地**

- 推进 GHCR 镜像加速现场，进度 10/10，已完成待落地，#1
- 推进 收口链补课现场，进度 22/22，已完成待落地，#2
- 推进 机器钉扎与 active 格式现场，进度 6/6 与 4/4，已完成待落地，#3

**实施中**

- 推进 退役 fallback 证据面现场，进度 1/18，实施中，#4
- 先修可行 证据根修复现场，进度 0/3，实施中，#5
- 推进 DSH 状态读面，进度 0/26，实施中，#6

**残留处置**

- 可回收 已并入且干净的会话现场 3 处，交 and-env-tidy，#7
- 可弃 已并入但带未提交副本的会话现场 1 处，人工点头后交 and-feature-discard，#8
- 待确认 库外空目录 1 处，#9
- 待确认 目标机已并入工作树 17 棵，证据脏致移除被拒，#10
- 可回收 目标机 bare 仓已并入分支 115 条，交 and-feature-discard 乙档，#11
- 裁决 只在目标机存在的未并入分支 2 条，#12
- 待确认 目标机一次性域无主残留 15 项，#13
- 待确认 DSH 会话目录 41 个，超闲置阈值 20、已归档仍占盘 14，#14
- 待确认 执行入口多余声明面 1 份，#15

### 残留清单

| # | 对象 | 它是什么 | 处置 | 交谁 |
|---|------|---------|------|------|
| 7 | 已并入且干净的会话现场 3 处 | 领先提交均为 11 月已并入主干的收口与准入凭证，工作区干净、无在途 change 工作 | 可回收 | and-env-tidy |
| 8 | 已并入但带未提交副本的会话现场 1 处 | 无领先提交，工作区含 4 个未跟踪文件，均为已归档 change 的目录副本 | 可弃 | 人工点头 → and-feature-discard |
| 9 | 库外空目录 1 处 | 目录不在 git 注册表内、0 文件、无会话归属 | 待确认 | 人工 |
| 10 | 目标机已并入工作树 17 棵 | 分支尖端均已并入主干，现场却留有测试证据改动与未跟踪件，移除被 git 拒绝 | 待确认 | 人工 → and-feature-discard 乙档 |
| 11 | 目标机 bare 仓已并入分支 115 条 | 分支尖端均为主干可达提交，无工作树占用者可直接删 | 可回收 | and-feature-discard 乙档 |
| 12 | 只在目标机存在的未并入分支 2 条 | 无 origin 对应、无本地分支载体，尖端未并入主干，工作去向未定 | 裁决 | 人工 |
| 13 | 目标机一次性域无主残留 15 项 | 无 ns 归属的旧域与临时件，最早一件生成于 11-05 | 待确认 | 人工 → and-feature-discard |
| 14 | DSH 会话目录 41 个 | 20 个超 2 天闲置阈值、14 个已归档仍占盘，宿主无会话删除写面 | 待确认 | 人工 |
| 15 | 执行入口多余声明面 1 份 | 声明面根之外再次出现宿主声明目录，声明根检查退出 2 | 待确认 | 人工，按 F-39 授权删除 |

## 证据附录（覆核层，不限长）

| # | 判据 | 对象 | 字段投影 | 复核 |
|---|------|------|---------|------|
| 1 | 双轴 值得=是 / 可以=是；载体 A（现场承载）；已完成待落地 | `D:/code/andops/.agents/worktrees/add-ghcr-mirror-acceleration` 主会话不可得（信号弱） | `merged_to_master=false` / `ahead_master=6` / `behind_master=0` / `dirty=true` / `in_merge=false` / `changes_tasks` add-ghcr-mirror-acceleration 10/10 complete / `last_activity=2026-11-13 22:25:06` source=branch / `stale_days=0` / mirror `not-mirror`（2 处新增） | `git -C D:/code/andops/.agents/worktrees/add-ghcr-mirror-acceleration log --oneline master..HEAD` |
| 2 | 双轴 值得=是 / 可以=是；载体 A；已完成待落地 | `D:/code/andops/.agents/worktrees/closeout-chain-gaps` 主会话不可得（信号弱） | `merged_to_master=false` / `ahead_master=9` / `behind_master=8` / `dirty=false` / `in_merge=false` / `changes_tasks` closeout-chain-gaps 22/22 complete（master 侧副本 21/22） / `last_activity=2026-11-13 20:57:27` source=branch / `stale_days=0` | `git -C D:/code/andops/.agents/worktrees/closeout-chain-gaps log --oneline master..HEAD` |
| 3 | 双轴 值得=是 / 可以=是；载体 A；已完成待落地 | `D:/code/andops/.agents/worktrees/dsh-712307ae-1487`（分支 feature/machine-pinning-guard） 主会话不可得（信号弱） | `merged_to_master=false` / `ahead_master=4` / `behind_master=8` / `dirty=false` / `changes_tasks` add-machine-pinning-guard 6/6 complete + align-machine-active-format 4/4 complete / `last_activity=2026-11-13 21:40:12` source=branch / `stale_days=0` | `git -C D:/code/andops/.agents/worktrees/dsh-712307ae-1487 log --oneline master..HEAD` |
| 4 | 双轴 值得=是 / 可以=是（前置 F-27 修复已并入 master，排序依赖解除，需重跑任务 1.1 核对）；载体 A；实施中 | `D:/code/andops/.agents/worktrees/retire-fallback-evidence-face` 主会话不可得（信号弱） | `merged_to_master=false` / `ahead_master=2` / `behind_master=8` / `dirty=false` / `changes_tasks` retire-fallback-evidence-face 1/18 in-progress / `last_activity=2026-11-13 20:47:53` source=branch / `stale_days=0` | `git -C D:/code/andops/.agents/worktrees/retire-fallback-evidence-face log --oneline master..HEAD` |
| 5 | 双轴 值得=是 / 可以=否（载体分支尖端已等于主干，需另建未并入分支）；载体 A（现场携带未提交 change）；实施中 | `D:/code/andops/.agents/worktrees/fix-integration-evidence-integrity` 主会话不可得（信号弱） | `merged_to_master=true` / `ahead_master=0` / `behind_master=0` / `dirty=true` / `changes_tasks` fix-ev-root-clobber-in-verb-test 0/3 in-progress（未跟踪）/ mirror `not-mirror`（19 处）/ `last_activity=2026-11-13 22:19:54` source=branch / `stale_days=0` | `git -C D:/code/andops/.agents/worktrees/fix-integration-evidence-integrity status --short --untracked-files=all` |
| 6 | 双轴 值得=是 / 可以=是；载体 C（master 登记未开工）；实施中 | master `openspec/changes/add-dsh-state-reader` | `changes_tasks` 0/26 in-progress / `last_activity=2026-11-10 20:44:52` source=master-registry / `stale_days=3` / `branch_tasks=null` | `openspec status --change add-dsh-state-reader --json`（入口目录） |
| 7.1 | E1：已并入且干净 | `D:/code/andops/.agents/worktrees/dsh-7c6d851b-6c28`（分支 dsh-7c6d851b-6c28，head 34f9061c） 主会话不可得 | `merged_to_master=true` / `dirty=false` / `in_merge=false` / `ahead_master=0` / `behind_master=74` / `last_activity` source=branch / `stale_days=1` | `git -C D:/code/andops/.agents/worktrees/dsh-7c6d851b-6c28 status --porcelain` |
| 7.2 | E1：已并入且干净 | `D:/code/andops/.agents/worktrees/dsh-b9b2645b-2568`（分支 dsh-b9b2645b-2568，head 230dc6e0） 主会话不可得 | `merged_to_master=true` / `dirty=false` / `in_merge=false` / `ahead_master=0` / `behind_master=8` / `stale_days=0` | `git -C D:/code/andops/.agents/worktrees/dsh-b9b2645b-2568 status --porcelain` |
| 7.3 | E1：已并入且干净（本执行会话现场，执行侧自保护剔除） | `D:/code/andops/.agents/worktrees/dsh-b59908da-36d8`（分支 dsh-b59908da-36d8，head ce82e525） | `merged_to_master=true` / `dirty=false` / `ahead_master=0` / `behind_master=1` / `stale_days=0` | `git -C D:/code/andops/.agents/worktrees/dsh-b59908da-36d8 status --porcelain` |
| 8 | E4：已并入载体；L2.5=过期副本（归档 change 的未跟踪副本） | `D:/code/andops/.agents/worktrees/dsh-bf4c3105-6c56`（分支 dsh-bf4c3105-6c56，head 34f9061c） 主会话不可得 | `merged_to_master=true` / `dirty=true` / `ahead_master=0` / reconcile fix-contract-test-ns-leak `reconciled`（归档 10/10）/ mirror `not-mirror`（4 处新增，均为 openspec/changes/fix-contract-test-ns-leak 副本）/ `stale_days=1` | `python skills/_shared/worktree_archive_reconcile.py --master-dir D:/code/andops --change fix-contract-test-ns-leak` |
| 9 | 待确认（无 git 载体、无会话归属；E3 表差集因 `worktree_source` 跳过而不可信） | `D:/code/andops/.agents/worktrees/feature/wire-priority-contract-consumers`（0 文件） | git worktree 注册表不含该路径；目录项 0；所属分支 wire-priority-contract-consumers 已归档（reconcile `reconciled` 10/10） | `git -C D:/code/andops worktree list --porcelain` |
| 10.1 | E1 未全命中（merged=true / dirty=true，F-38 复发路径） | 目标机 `/root/.andops/worktrees/andops/issue-ledger-redesign`（分支 issue-ledger-redesign，head 2cea4325） | `merged=true` / `dirty=2` / 证据为 test-reports 改动 | `ssh root@192.168.56.101 'git -C /root/.andops/worktrees/andops/issue-ledger-redesign status --porcelain'` |
| 10.2 | E1 未全命中（merged=true / dirty=true） | 目标机 `.../feature/add-capability-unit-selection`（head 5259e655） | `merged=true` / `dirty=2` | `ssh root@192.168.56.101 'git -C /root/.andops/worktrees/andops/feature/add-capability-unit-selection status --porcelain'` |
| 10.3 | E1 未全命中（merged=true / dirty=true） | 目标机 `.../feature/add-concept-docs-norm`（head 983bad99） | `merged=true` / `dirty=2` | `ssh root@192.168.56.101 'git -C /root/.andops/worktrees/andops/feature/add-concept-docs-norm status --porcelain'` |
| 10.4 | E1 未全命中（merged=true / dirty=true） | 目标机 `.../feature/add-g3-reverify-guidance`（head 2702ed0f） | `merged=true` / `dirty=1` | `ssh root@192.168.56.101 'git -C /root/.andops/worktrees/andops/feature/add-g3-reverify-guidance status --porcelain'` |
| 10.5 | E1 未全命中（merged=true / dirty=true） | 目标机 `.../feature/add-prose-style-norm`（head 1998bd02） | `merged=true` / `dirty=2` | `ssh root@192.168.56.101 'git -C /root/.andops/worktrees/andops/feature/add-prose-style-norm status --porcelain'` |
| 10.6 | E1 未全命中（merged=true / dirty=true） | 目标机 `.../feature/add-runner-go-image`（head 9fcff481） | `merged=true` / `dirty=7` | `ssh root@192.168.56.101 'git -C /root/.andops/worktrees/andops/feature/add-runner-go-image status --porcelain'` |
| 10.7 | E1 未全命中（merged=true / dirty=true） | 目标机 `.../feature/audit-qualify-admit-materials`（head 0e9ccffd） | `merged=true` / `dirty=2` | `ssh root@192.168.56.101 'git -C /root/.andops/worktrees/andops/feature/audit-qualify-admit-materials status --porcelain'` |
| 10.8 | E1 未全命中（merged=true / dirty=true；detached 现场） | 目标机 `.../feature/converge-dev-notes-strata`（detached，head a9b2952b） | `merged=true` / `dirty=2` / `branch=HEAD` | `ssh root@192.168.56.101 'git -C /root/.andops/worktrees/andops/feature/converge-dev-notes-strata status --porcelain'` |
| 10.9 | E1 未全命中（merged=true / dirty=true） | 目标机 `.../feature/define-andops-2x`（head 8c90e024） | `merged=true` / `dirty=1` | `ssh root@192.168.56.101 'git -C /root/.andops/worktrees/andops/feature/define-andops-2x status --porcelain'` |
| 10.10 | E1 未全命中（merged=true / dirty=true） | 目标机 `.../feature/define-audience-faces-converge-templates`（head a07af17a） | `merged=true` / `dirty=2` | `ssh root@192.168.56.101 'git -C /root/.andops/worktrees/andops/feature/define-audience-faces-converge-templates status --porcelain'` |
| 10.11 | E1 未全命中（merged=true / dirty=true） | 目标机 `.../feature/enforce-branch-change-binding`（head 279b7cf2） | `merged=true` / `dirty=2` | `ssh root@192.168.56.101 'git -C /root/.andops/worktrees/andops/feature/enforce-branch-change-binding status --porcelain'` |
| 10.12 | E1 未全命中（merged=true / dirty=true） | 目标机 `.../feature/fix-integration-evidence-integrity`（head b510faf8） | `merged=true` / `dirty=1` | `ssh root@192.168.56.101 'git -C /root/.andops/worktrees/andops/feature/fix-integration-evidence-integrity status --porcelain'` |
| 10.13 | E1 未全命中（merged=true / dirty=true） | 目标机 `.../feature/fix-residue-and-merge-form`（head ab3b79e4） | `merged=true` / `dirty=2` | `ssh root@192.168.56.101 'git -C /root/.andops/worktrees/andops/feature/fix-residue-and-merge-form status --porcelain'` |
| 10.14 | E1 未全命中（merged=true / dirty=true） | 目标机 `.../feature/fix-test-contract-audit-findings`（head dc254a9b） | `merged=true` / `dirty=9` | `ssh root@192.168.56.101 'git -C /root/.andops/worktrees/andops/feature/fix-test-contract-audit-findings status --porcelain'` |
| 10.15 | E1 未全命中（merged=true / dirty=true） | 目标机 `.../feature/issue-ledger-redesign`（head 97e6f592） | `merged=true` / `dirty=7` | `ssh root@192.168.56.101 'git -C /root/.andops/worktrees/andops/feature/issue-ledger-redesign status --porcelain'` |
| 10.16 | E1 未全命中（merged=true / dirty=true） | 目标机 `.../feature/rebind-andops-machine-101-temp`（head d51a36cf） | `merged=true` / `dirty=7` | `ssh root@192.168.56.101 'git -C /root/.andops/worktrees/andops/feature/rebind-andops-machine-101-temp status --porcelain'` |
| 10.17 | E1 未全命中（merged=true / dirty=true） | 目标机 `.../feature/restore-executor-quota-and-dash-idle-semantics`（head 9d5b6072） | `merged=true` / `dirty=2` | `ssh root@192.168.56.101 'git -C /root/.andops/worktrees/andops/feature/restore-executor-quota-and-dash-idle-semantics status --porcelain'` |
| 11 | E1：已并入 | 目标机 bare 仓 `/root/.andops/repos/andops.git` 本地分支 119 条，其中已并入 master 115 条 | 逐条尖端 SHA 与提交日期见同目录 `candidates-target-merged-branches.tsv`（115 行） | `ssh root@192.168.56.101 'git -C /root/.andops/repos/andops.git branch --merged master'` |
| 12.1 | 双轴 值得？=待确认（无 change、无远端） | 目标机分支 `feature/add-host-liveness-probe`（head 529077cf，2026-11-05） | `merged=false` / origin 无对应 ref / 本地无分支 ref / 仅目标机 bare 仓有 ref | `ssh root@192.168.56.101 'git -C /root/.andops/repos/andops.git rev-parse feature/add-host-liveness-probe'` |
| 12.2 | 双轴 值得？=待确认（无 change、无远端） | 目标机分支 `feature/align-machine-dashboard-catalog`（head 2905bdae，2026-11-08） | `merged=false` / origin 无对应 ref / 本地无分支 ref / 仅目标机 bare 仓有 ref | `ssh root@192.168.56.101 'git -C /root/.andops/repos/andops.git rev-parse feature/align-machine-dashboard-catalog'` |
| 13.1 | 待确认（无主域，判据未落） | 目标机 `/root/.andops/tmp/andops/a.hash` | 生成于 11-06，无 ns 归属 | `ssh root@192.168.56.101 'ls -la /root/.andops/tmp/andops/'` |
| 13.2 | 待确认（无主域） | `a.list` | 生成于 11-06 | 同上 |
| 13.3 | 待确认（无主域） | `a.nul` | 生成于 11-06 | 同上 |
| 13.4 | 待确认（无主域） | `admit-unit-run.log` | 生成于 11-06 | 同上 |
| 13.5 | 待确认（无主域） | `andops-unit-andops-1794207148/` | 生成于 11-09 | 同上 |
| 13.6 | 待确认（无主域） | `andops-unit-cli-1794186116/` | 生成于 11-09 | 同上 |
| 13.7 | 待确认（无主域） | `check.err` | 0 字节，生成于 11-13 | 同上 |
| 13.8 | 待确认（无主域） | `check.out` | 0 字节，生成于 11-13 | 同上 |
| 13.9 | 待确认（无主域） | `cleanup-tmp.sh` | 生成于 11-08 | 同上 |
| 13.10 | 待确认（无主域，证据暂存目录） | `governance-orphan-20261113/` | 8 个 T2 执行时间戳子目录 | 同上 |
| 13.11 | 待确认（无主域） | `mdiffs` | 生成于 11-06 | 同上 |
| 13.12 | 待确认（无主域） | `stale-evidence-20261105/` | 生成于 11-05 | 同上 |
| 13.13 | 待确认（无主域） | `w.hash` | 生成于 11-06 | 同上 |
| 13.14 | 待确认（无主域） | `w.list` | 生成于 11-06 | 同上 |
| 13.15 | 待确认（无主域） | `w.nul` | 生成于 11-06 | 同上 |
| 14 | 待确认（活跃不可得：`session_source=skipped:projectID-unresolved`） | 宿主 DSH 会话目录 `~/.dsh/sessions/--D-code-andops--` | 扩面只读探针：目录 41 / 超 2 天阈值 20 / 已归档仍占盘 14 / 43.5 MB；`archivedSessionIds` 全局 39 | `Add-DSH 会话面探针`（见「口径与记因」录原命令） |
| 15 | 待确认（声面分裂，声明根检查退出 2） | 执行入口 `.opencode/`（1 份多余声明面） | `.opencode/andops.yaml` 写于 2026-11-13 21:35:59；`declaration_root.py .` 退出 2 | `python .dsh/skills/_shared/declaration_root.py .` |

### 待人工确认

| # | 存疑点 | 双方证据 | 建议问法 |
|---|--------|---------|---------|
| 9 | 库外空目录无 git 载体、无会话归属，处置判据（E3 表差集）因 `worktree_source` 跳过而不可用 | 正方：`git worktree list --porcelain` 不含该路径、目录 0 文件；反方：无注册表记录可作差集 | 「该 0 文件空目录既无 git 载体也无会话，是否交乙档直接删除？」 |
| 10 | 17 棵已并入工作树带未跟踪/已改证据，`worktree remove` 被拒且 `--force` 属红线 | 正方：分支尖端均可由 `merge-base --is-ancestor` 证已并入、内容可弃；反方：未跟踪证据不能由 git 还原，删除前须先归档 | 「这 17 棵已并入但证据脏的目标机工作树，是先归档证据再批量移除，还是先立 F-38 收敛通道？」 |
| 12 | 2 条只在目标机存在的未并入分支无 origin、无本地载体，值得与否无 change 依据 | 正方：分支尖端有实质提交（11-05 / 11-08）；反方：无远端、无本地面、无 change 记录，可能为已弃实验 | 「这 2 条只存在于目标机的未并入分支，是捞回 origin 保全还是判弃？」 |
| 13 | 15 项一次性域无主残留，域级回收判据只绑「ns 删除连带」，无自身终态判据 | 正方：最早一件生成于 11-05，均无 ns 归属；反方：部分为 11-13 证据暂存目录，归属未明 | 「无 ns 归属的旧一次性域是否按无主残留经乙档回收？」 |
| 14 | 宿主会话面整体不可得：读面缺失、写面 N/A，闲置阈值无法执行 | 正方：扩面探针见 41 目录 / 20 超阈值 / 14 已归档仍占盘；反方：`session_source=skipped`，无法进入 `opencode db` 口径判定 | 「会话闲置回收在 DSH 上无写面，是否先立项补删除或归档回收能力？」 |
| 15 | 声明面分裂复发：`.opencode/` 于 21:35 再次出现，声明根检查退出 2 | 正方：`.opencode/andops.yaml` 与 `.dsh/andops.yaml` 同时存在；反方：上一轮（14:57）已按授权删除过同一目录 | 「是否按 F-39 授权再次删除这份多余声明面？」 |

### 口径与记因

- `project_id_source`：`db-failed:command not found: ['opencode', 'db', 'select id, worktree from project', '--format', 'json'];api-failed:command not found: ['opencode', 'api', 'GET', '/api/project']`
- `session_source`：`skipped:projectID-unresolved`；`worktree_source`：`skipped:projectID-unresolved`；`changes_source`：`cli`
- `source_reasons`：`{"project":"db-failed:command not found: ...;api-failed:command not found: ..."}`（原值见上）
- `db_probe`：`{"opencode_version":null,"tables":["project"],"queries":[{"table":"project","ms":9,"ok":false}]}`
- 地址缩写：附录 #10 各行的对象列省略目标机公共前缀 `/root/.andops/worktrees/andops/`，完整地址见同号「复核」列
- 候选清单附件：`candidates-target-merged-branches.tsv`（115 行，列 `branch` / `sha` / `committerdate`）随本报告同目录提交，为 #11 的逐条尖端 SHA 底账
- 关联伪影：`change_to_branch` 对 closeout-chain-gaps 报 `branch=null`（分支名未带 `feature/` 前缀，`named_change` 不识别；现场 `changes_tasks` 22/22 证明其为 A 形态现场承载），已在 #2 按现场承载判定
- E3 不可用：`orphan_records` 与 `unregistered_worktrees` 均为 0，但 `worktree_source=skipped` 时反向差集不可信（见 audit-standards §四 E3），故不以 0 作为「无幽灵」结论
- 环境扩面·集群侧：ns 2 个在途（closeout-chain-gaps / feature-machine-pinning-guard，均属未并入在途分支，不构成残留）；Job/pod 10 个 Completed 均在 7200 秒 TTL 内、0 个超 TTL（按 `spec.ttlSecondsAfterCompletion` 与完成时刻比对）；registry 未导出镜像画像，andops 分支派生 tag 候选为空集
- 环境扩面·会话侧探针原命令：`Get-ChildItem ~/.dsh/sessions/--D-code-andops-- -Directory`（计数 41）；`LastWriteTime -lt (Get-Date).AddDays(-2)`（计数 20）；`workspace.json` 的 `archivedSessionIds` 命中（14）；仅作扩面观察，不进入 E 判据
- 历史轮对照：上两轮为 `dev-notes/analysis/20261107-worktree-audit-twoface-run/` 与 `...-twoface-rerun/`；本轮为 0.7 口径首轮含 2.x 扩面
- 时效：盘点期间 master 由 `ce82e525` 前进至 `71b8e82a`（并发准入会话 22:19 提交 T2），本报告 tip 取 `71b8e82a`；执行入口工作区 254 处未提交（`.opencode/` 声明面 + `.dsh/.andops-manifest.json`），未纳入任何处置判定
