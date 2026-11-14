# worktree 价值盘点报告

## 头部记因（5 行封顶）

- 盘点时刻：2026-11-14 09:58:00
- master tip：`1353666a`（`git -C D:\code\andops rev-parse master`）
- 执行入口：`D:\code\andops`（master worktree）
- 数据面：会话 0 条、注册表 worktree 记录 0 条（均跳过）；git worktree 9 个、本地分支 11 个、远端分支 4 个、master 登记 change 1 个
- 口径与指纹：audit-standards 0.7 + 报告模板 2026-11-08；`opencode --version` 不可得（命令不存在）；命中表 `project` 查询失败，`session_v2` / `worktree` 未发起（projectID 未解析）

## 结论页

- `2 个在途，其中现场承载 1 / master 登记 1，已完成待落地 0 / 实施中 2 / 探讨中 0｜残留 11 条｜待人工确认 2 条｜tip 1353666a`
- 只读声明：本轮对被盘对象零写操作，未 commit、未 merge、未删除 worktree 或分支、未切换他人 worktree、未写目标机。唯一写入为本报告落盘与提交。

### 动词要点

**在途**

- 推进 主干同步提交现场，进度 1/18，实施中，交 and-feature-qualify 复验后转 and-feature-admit，#1
- 推进 master 登记 change add-dsh-state-reader，进度 0/26，实施中，#2

**残留处置**

- 可回收 已并入干净的旧现场 5 个，交 and-env-tidy，#3–#7
- 可回收 已并入的孤立分支 2 个，交 and-env-tidy，#8–#9
- 可回收 已并入的远端旧分支 2 个，交 and-env-tidy，#10–#11
- 可弃 过期副本残留 2 处，人工点头后交 and-feature-discard，#12–#13

**存疑**

- 待确认 E3 双向表差集不可得，交人工，#14
- 待确认 集群侧派生残留未观测，交人工，#15

### 残留清单

| # | 对象 | 它是什么 | 处置 | 交谁 |
|---|------|---------|------|------|
| 3–7 | 已并入干净的旧现场 5 个 | 五处均为已并入主干的会话现场且工作区干净，无领先提交，末次提交主题集中在集成验证证据与报告填实、集成收口报告骨架、修复 change 分层证据与验证报告、立项评分独立列迁移与门禁接线，信号弱 | 可回收 | and-env-tidy |
| 8–9 | 已并入的孤立分支 2 个 | 两个分支尖端均为主干可达提交且无工作树承载，末次提交主题为台账按优先级判据全表回填分数与集成验证证据与收口报告，信号弱 | 可回收 | and-env-tidy |
| 10–11 | 已并入的远端旧分支 2 个 | 两个远端分支尖端均为主干可达提交，分别落后主干 61 与 1104 个提交，信号弱 | 可回收 | and-env-tidy |
| 12–13 | 过期副本残留 2 处 | 一处为治理证据的字节级副本 19 件，一处为已归档 change 的文档副本 4 件且任务清单仅差勾选态，信号弱 | 可弃 | 人工点头后交 and-feature-discard |

## 证据附录（覆核层，不限长）

| # | 判据 | 对象 | 字段投影 | 复核 |
|---|------|------|---------|------|
| 1 | 载体 A 现场承载 / 值得？是 / 可以？是 / 实施中 / 活跃 | `D:/code/andops/.agents/worktrees/retire-fallback-evidence-face`；分支 `feature/retire-fallback-evidence-face`；HEAD `495948044817da7952aef1d5e7cf5f4124853a1e`；主会话不可得（信号弱，行标识取 HEAD 提交主题「Merge remote-tracking branch 'origin/master' into feature/retire-fallback-evidence-face」） | `merged_to_master=false`；`ahead_master=5`；`behind_master=0`；`dirty=true`（1 处 `deploy/tests/entry-contract.test.sh` 真实修改，19 增 15 删）；`in_merge=false`（MERGE_HEAD 为空）；`changes_tasks` = retire-fallback-evidence-face 1/18 in-progress、add-dsh-state-reader 0/26 in-progress（基线继承副本）；reconcile `retire-fallback-evidence-face=not-reconciled`（无同名归档）；mirror `not-mirror`（1 mismatch，内容指纹不等）；`last_activity=2026-11-14 09:52:00`（source=branch，`session_clock` 不适用）；`stale_days=0`；`origin_ref=origin/feature/retire-fallback-evidence-face`、`ahead_origin=20` / `behind_origin=0`；领先提交 5 条 = 2 条主干同步合并提交 + 3 条 `docs(openspec)` 主题 | `git -C D:/code/andops/.agents/worktrees/retire-fallback-evidence-face log --oneline master..HEAD`；`git -C D:/code/andops/.agents/worktrees/retire-fallback-evidence-face status --porcelain`；`git -C D:/code/andops log -1 --format=%cI master..feature/retire-fallback-evidence-face`；`python .dsh/skills/_shared/worktree_archive_reconcile.py --master-dir D:/code/andops --change retire-fallback-evidence-face`；`python .dsh/skills/_shared/worktree_mirror_check.py --dir D:/code/andops/.agents/worktrees/retire-fallback-evidence-face --master-dir D:/code/andops` |
| 2 | 载体 C master 登记未开工 / 值得？是 / 可以？是 / 实施中 / 活跃 | change `add-dsh-state-reader`（`changes_registry` 行）；无关联分支（`change_to_branch.branch=null`）；无现场携带（工作树内副本为基线继承）；master 执行入口 `D:/code/andops`；会话亲缘无 | `changes_registry.last_activity=2026-11-10 20:44:52`（source=master-registry）；`stale_days=3`；`branch_tasks=null`；master `changes_tasks` = add-dsh-state-reader 0/26 in-progress；`openspec list --json` status=`in-progress`；reconcile `not-reconciled`（master 归档无同名归档，信号成立）；提案 Why = 治理面一审数据源绑定 `opencode db` 三表，DSH 侧无等价入口致盘点与回收失效 | `openspec list --json`（cwd=D:/code/andops）；`git -C D:/code/andops log -1 --format=%cI -- openspec/changes/add-dsh-state-reader`；`python .dsh/skills/_shared/worktree_archive_reconcile.py --master-dir D:/code/andops --change add-dsh-state-reader` |
| 3 | E1：已并入且干净 | `D:/code/andops/.agents/worktrees/dsh-34f12d95-eb37`；分支 `dsh-34f12d95-eb37`；HEAD `71b8e82a42c13c423fba815b1fa00c6d58e0d26e`；主会话不可得（信号弱） | `merged_to_master=true`；`dirty=false`；`in_merge=false`；`ahead_master=0`；`behind_master=62`；`last_activity=2026-11-13 22:19:54`（source=branch）；`stale_days=0`；`changes_tasks` = add-dsh-state-reader 0/26、closeout-chain-gaps 21/22；reconcile `closeout-chain-gaps=reconciled`（归档 22/22）、`add-dsh-state-reader=not-reconciled` | `git -C D:/code/andops/.agents/worktrees/dsh-34f12d95-eb37 status --porcelain`；`git -C D:/code/andops merge-base --is-ancestor 71b8e82a42c13c423fba815b1fa00c6d58e0d26e master`；`python .dsh/skills/_shared/worktree_archive_reconcile.py --master-dir D:/code/andops --change closeout-chain-gaps` |
| 4 | E1：已并入且干净 | `D:/code/andops/.agents/worktrees/dsh-7c6d851b-6c28`；分支 `dsh-7c6d851b-6c28`；HEAD `34f9061c6aca9c4df7217ba3fa53c6b598ddc9f5`；主会话不可得（信号弱） | `merged_to_master=true`；`dirty=false`；`in_merge=false`；`ahead_master=0`；`behind_master=136`；`last_activity=2026-11-12 22:17:34`（source=branch）；`stale_days=1`；`changes_tasks` = add-dsh-state-reader 0/26、closeout-chain-gaps 21/22、wire-priority-contract-consumers 0/9；reconcile `closeout-chain-gaps=reconciled`（22/22）、`wire-priority-contract-consumers=reconciled`（10/10） | `git -C D:/code/andops/.agents/worktrees/dsh-7c6d851b-6c28 status --porcelain`；`git -C D:/code/andops merge-base --is-ancestor 34f9061c6aca9c4df7217ba3fa53c6b598ddc9f5 master`；`python .dsh/skills/_shared/worktree_archive_reconcile.py --master-dir D:/code/andops --change wire-priority-contract-consumers` |
| 5 | E1：已并入且干净 | `D:/code/andops/.agents/worktrees/dsh-b59908da-36d8`；分支 `dsh-b59908da-36d8`；HEAD `ce82e525c481c3319a9a0f84cfa0e7e8edc6ee0d`；主会话不可得（信号弱） | `merged_to_master=true`；`dirty=false`；`in_merge=false`；`ahead_master=0`；`behind_master=63`；`last_activity=2026-11-13 22:01:33`（source=branch）；`stale_days=0`；`changes_tasks` = add-dsh-state-reader 0/26、closeout-chain-gaps 21/22；reconcile `closeout-chain-gaps=reconciled`（22/22） | `git -C D:/code/andops/.agents/worktrees/dsh-b59908da-36d8 status --porcelain`；`git -C D:/code/andops merge-base --is-ancestor ce82e525c481c3319a9a0f84cfa0e7e8edc6ee0d master` |
| 6 | E1：已并入且干净 | `D:/code/andops/.agents/worktrees/dsh-b9b2645b-2568`；分支 `dsh-b9b2645b-2568`；HEAD `230dc6e03e0bd3828c9ce0902a548e32a808a039`；主会话不可得（信号弱） | `merged_to_master=true`；`dirty=false`；`in_merge=false`；`ahead_master=0`；`behind_master=70`；`last_activity=2026-11-13 17:15:31`（source=branch）；`stale_days=0`；`changes_tasks` = add-dsh-state-reader 0/26、closeout-chain-gaps 21/22；reconcile `closeout-chain-gaps=reconciled`（22/22） | `git -C D:/code/andops/.agents/worktrees/dsh-b9b2645b-2568 status --porcelain`；`git -C D:/code/andops merge-base --is-ancestor 230dc6e03e0bd3828c9ce0902a548e32a808a039 master` |
| 7 | E1：已并入且干净 | `D:/code/andops/.agents/worktrees/fix-integration-evidence-integrity`；分支 `feature/fix-ev-root-clobber-in-verb-test`；HEAD `52061ead8a60d33051c080b3a5749fc88c5308c1`；主会话不可得（信号弱） | `merged_to_master=true`；`dirty=false`；`in_merge=false`；`ahead_master=0`；`behind_master=53`；`last_activity=2026-11-13 23:15:37`（source=branch）；`stale_days=0`；`changes_tasks` = add-dsh-state-reader 0/26、closeout-chain-gaps 21/22、fix-ev-root-clobber-in-verb-test 0/3；reconcile `fix-ev-root-clobber-in-verb-test=reconciled`（归档 3/3）、`closeout-chain-gaps=reconciled`（22/22） | `git -C D:/code/andops/.agents/worktrees/fix-integration-evidence-integrity status --porcelain`；`git -C D:/code/andops merge-base --is-ancestor 52061ead8a60d33051c080b3a5749fc88c5308c1 master`；`python .dsh/skills/_shared/worktree_archive_reconcile.py --master-dir D:/code/andops --change fix-ev-root-clobber-in-verb-test` |
| 8 | E1：已并入且无工作树承载（孤立分支） | 本地分支 `dsh-050fd9e7-eeda`；尖端 `7041f41796120a16917943c9e8e494d63cce7ac8`；无工作树 checkout；无远端同名 ref | `merge-base --is-ancestor` 退出 0；`ahead_master=0`；`behind_master=137`；`origin_ref=null`；`feature_branches` 未枚举（仅枚举 `refs/heads/feature/*`，本行经 git 侧补充只读读取）；末次提交 `docs(dev-notes): 台账按优先级判据全表回填分数并复评档位（F-35 关闭）` @ `2026-11-12 21:30:36 +0800` | `git -C D:/code/andops merge-base --is-ancestor dsh-050fd9e7-eeda master`；`git -C D:/code/andops rev-list --left-right --count master...dsh-050fd9e7-eeda`；`git -C D:/code/andops log -1 dsh-050fd9e7-eeda` |
| 9 | E1：已并入且无工作树承载（孤立分支） | 本地分支 `dsh-712307ae-1487`；尖端 `230dc6e03e0bd3828c9ce0902a548e32a808a039`；同名目录已 checkout 到 `feature/machine-pinning-guard`，本分支无工作树 | `merge-base --is-ancestor` 退出 0；`ahead_master=0`；`behind_master=70`；`origin_ref=null`；与 `dsh-b9b2645b-2568` 同尖端；末次提交 `docs(admit): 集成验证证据与收口报告 20261113-171500` | `git -C D:/code/andops merge-base --is-ancestor dsh-712307ae-1487 master`；`git -C D:/code/andops rev-list --left-right --count master...dsh-712307ae-1487`；`git -C D:/code/andops worktree list --porcelain` |
| 10 | E1：已并入远端分支（无本地载体） | `origin/feature/fix-integration-evidence-integrity`；尖端 `752923c7620b1d538322c4f178ea4d564de44300`；本地无同名分支 | `merge-base --is-ancestor` 退出 0；`behind_master=61`；committerdate `2026-11-13 22:45:02 +0800` | `git -C D:/code/andops merge-base --is-ancestor origin/feature/fix-integration-evidence-integrity master`；`git -C D:/code/andops rev-list --left-right --count master...origin/feature/fix-integration-evidence-integrity` |
| 11 | E1：已并入远端分支（无本地载体） | `origin/update-vision-add-article`；尖端 `8f542a3e0928c42e1db8b3a5755e283c5a7828b7`；本地无同名分支 | `merge-base --is-ancestor` 退出 0；`behind_master=1104`；committerdate `2026-09-27 19:55:44 +0800`；末次提交 `Merge branch 'master' into update-vision-add-article` | `git -C D:/code/andops merge-base --is-ancestor origin/update-vision-add-article master`；`git -C D:/code/andops rev-list --left-right --count master...origin/update-vision-add-article` |
| 12 | E4：已并入载体 / L2.5=过期副本（治理证据的字节级副本） | `D:/code/andops/.agents/worktrees/dsh-712307ae-1487`；分支 `feature/machine-pinning-guard`；HEAD `f0a24373fdb32b96b190d583db98f097ae4682b0`；未跟踪目录名为 Windows 路径形态的错误残留 `D<U+F03A>codeandopsdev-notesgovernance20261114-092523 2`（U+F03A 为私有使用区字符，替代全部路径分隔符），主会话不可得 | `merged_to_master=true`；`dirty=true`（18 处未跟踪，全部落在该残影目录）；`in_merge=false`；`ahead_master=0`；`behind_master=8`；mirror `not-mirror`（18 mismatch，均为「master 无此 blob」）；L2.5 定谳：该目录 19 件逐文件对照 master `dev-notes/governance/20261114-092523/evidence/` 同路径，18 件 blob 完全相等、第 19 件 `suites.log` 与 master 盘上件字节相同；reconcile `add-machine-pinning-guard=reconciled`（6/6）、`align-machine-active-format=reconciled`（4/4） | `python .dsh/skills/_shared/worktree_mirror_check.py --dir D:/code/andops/.agents/worktrees/dsh-712307ae-1487 --master-dir D:/code/andops`；`git -C D:/code/andops/.agents/worktrees/dsh-712307ae-1487 status --porcelain --untracked-files=all`；`git -C D:/code/andops ls-tree -r --name-only master -- dev-notes/governance/20261114-092523`（同路径逐件 `hash-object` 对照）；`python .dsh/skills/_shared/worktree_archive_reconcile.py --master-dir D:/code/andops --change add-machine-pinning-guard --change align-machine-active-format` |
| 13 | E4：已并入载体 / L2.5=过期副本（已归档 change 的文档副本） | `D:/code/andops/.agents/worktrees/dsh-bf4c3105-6c56`；分支 `dsh-bf4c3105-6c56`；HEAD `34f9061c6aca9c4df7217ba3fa53c6b598ddc9f5`；主会话不可得 | `merged_to_master=true`；`dirty=true`（4 处未跟踪：`openspec/changes/fix-contract-test-ns-leak/{.openspec.yaml,design.md,proposal.md,tasks.md}`）；`in_merge=false`；`ahead_master=0`；`behind_master=136`；mirror `not-mirror`（4 mismatch，均为「master 无此 blob」）；L2.5 定谳：3 件文档 blob 与 master `openspec/changes/archive/2026-11-13-fix-contract-test-ns-leak/` 同路径完全相等，`tasks.md` 仅勾选态与 BOM 差异（11 勾→11 未勾）；reconcile `fix-contract-test-ns-leak=reconciled`（归档 10/10）、`closeout-chain-gaps=reconciled`（22/22）、`wire-priority-contract-consumers=reconciled`（10/10） | `python .dsh/skills/_shared/worktree_mirror_check.py --dir D:/code/andops/.agents/worktrees/dsh-bf4c3105-6c56 --master-dir D:/code/andops`；`git -C D:/code/andops diff --no-index openspec/changes/archive/2026-11-13-fix-contract-test-ns-leak/tasks.md D:/code/andops/.agents/worktrees/dsh-bf4c3105-6c56/openspec/changes/fix-contract-test-ns-leak/tasks.md`；`python .dsh/skills/_shared/worktree_archive_reconcile.py --master-dir D:/code/andops --change fix-contract-test-ns-leak` |

### 待人工确认

| # | 存疑点 | 双方证据 | 建议问法 |
|---|--------|---------|---------|
| 14 | E3 双向表差集不可判定：脚本原值 `worktree_source="skipped:projectID-unresolved"`、`unregistered_worktrees=null` | 正方：`orphan_records=[]`、git worktree 9 个目录均一一在列；反方：OpenCode 注册表未取到，`orphan_records` 为空表而非「确无幽灵」，反向差集按契约置 `null`（API/CLI 回退时会全量误报） | 「是否在 opencode 命令面可用的环境补跑一次盘点，以判定注册表幽灵记录与无会话孤儿？」 |
| 15 | 集群侧派生残留对账未观测：`env: "auto"` 已声明，非 `skip`，本应执行只读 `kubectl get ns` 对账 | 正方：`.dsh/andops.yaml` 声明 `env: "auto"`，目标机由 `.dsh/machines/active` 指向 101、`HOST=192.168.31.101`；反方：`ssh -o BatchMode=yes -o ConnectTimeout=5 root@192.168.31.101 "kubectl get ns -o json"` 退出 255，`connect to host 192.168.31.101 port 22: Connection timed out` | 「目标机恢复可达后，是否补跑一次只读 ns 对账并回填本报告的派生残留节？」 |

### 口径与记因

- `project_id_source`：`db-failed:command not found: ['opencode', 'db', 'select id, worktree from project', '--format', 'json'];api-failed:command not found: ['opencode', 'api', 'GET', '/api/project']`——本机无 `opencode` 命令面，projectID 不可解析；回退链三档（db → API → 完整 id 入参）均不可得，按契约跳过 OpenCode 侧对象并逐级记因，未伪造任何 id。
- `session_source=skipped:projectID-unresolved`；`worktree_source=skipped:projectID-unresolved`；`changes_source=cli`（`openspec list --json` 成功，master 未归档 change 仅 1 条）。
- `source_reasons`：`{"project":"db-failed:command not found: ...;api-failed:command not found: ..."}`（原值同上）。
- `db_probe`：`{"opencode_version":null,"tables":["project"],"queries":[{"table":"project","ms":7,"ok":false}]}`。
- 采集入口：`python .dsh/skills/_shared/worktree_inventory.py --project= --master-dir D:\code\andops --json`（`--project` 必填而无完整 id 可传，按空值入参使解析失败路径生效；两次独立运行结果一致，取 09:58 一轮）。
- 会话面缺失：主表现场行与残留行标识退化为 HEAD 提交主题并标「信号弱」；`worktree_to_session` 为空、会话计数 0，未把「无会话」当作「无现场」。
- E3 不可用：`orphan_records` 与 `unregistered_worktrees` 两侧均不可信（见 #14），不以空表作为「无幽灵」结论。
- 枚举面差异：`feature_branches` 仅枚举 `refs/heads/feature/*`（3 条，全部已 checkout 到工作树，故 B 形态为空集）；非 feature 的 `dsh-*` 分支 7 条与远端分支 4 条不在脚本枚举面，附录 #8–#11 为 git 侧补充只读读取（`merge-base --is-ancestor` / `rev-list --left-right --count`），未另写采集器。
- 关联伪影：`change_to_branch` 对 `add-dsh-state-reader` 报 `branch=null`，各工作树内该 change 的 0/26 为基线继承副本，不作现场在途依据；其载体判定为 C 形态（master 登记）。
- L2 核销原值：`reconciled`——`closeout-chain-gaps` 22/22、`add-machine-pinning-guard` 6/6、`align-machine-active-format` 4/4、`wire-priority-contract-consumers` 10/10、`fix-contract-test-ns-leak` 10/10、`fix-ev-root-clobber-in-verb-test` 3/3；`not-reconciled`——`add-dsh-state-reader`、`retire-fallback-evidence-face`（master 归档无同名归档）。无 `undecidable`。
- L2 镜像原值：4 个 dirty 现场均 `not-mirror`（master 执行入口 1 处未跟踪件、`dsh-712307ae-1487` 18 处、`dsh-bf4c3105-6c56` 4 处、`retire-fallback-evidence-face` 1 处），无 `mirror` / `undecidable`。
- 执行入口 master 自身：`dirty=true`，1 处未跟踪 `norms/business/.andops-norms.json`（CLI 生成物，mirror `not-mirror`「master 无此 blob」）；执行入口不属被盘残留，未计入 E 清单。
- 时效：盘点期间 `retire-fallback-evidence-face` 现场 HEAD 由 `61526aa4` 前进至 `49594804`（09:52 主干同步合并提交），且出现 1 处未提交修改（09:53 后），该现场为并发在飞，本报告为其瞬时快照；master 工作区在 09:58 后新增并发产物 `dev-notes/governance/20261114-095911/`（未跟踪，非本报告产物）；master tip 全程未移动（`1353666a`）。消费前 [必须] 复核 tip 与分支尖端是否已移动。
- 集群侧：`env: "auto"`，目标机 192.168.31.101 不可达，ns / 镜像 tag 派生残留未观测（原因见 #15），未以「不适用」替代。
- 历史轮对照：`dev-notes/analysis/20261114-worktree-audit-inflight-and-residue/report.md`（tip `019a09e4`，在途 3 / 残留 6，含目标机侧 17 棵工作树）；`dev-notes/analysis/20261113-worktree-audit-inflight-and-residue/report.md`（在途 6 / 残留 9）。本轮为 pre-tidy 口径，未复跑目标机侧探针。
- 只读边界：未对任何被盘现场执行 commit / merge / 删除对象 / 切换 worktree / 目标机写；报告落盘与提交按 audit-standards §八 属产物必达，不属现场状态变更。

**最后更新**：2026-11-14
**版本**：0.1
