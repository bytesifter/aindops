# worktree 价值盘点报告

## 头部记因（5 行封顶）

- 盘点时刻：2026-11-16 11:28:23
- master tip：`7f94ff98`
- 执行入口：`D:\code\andops`
- 数据面：会话 2 条 / worktree 5 棵；`worktree_source=git`（宿主无注册表，E3 记 N/A）
- 口径与指纹：`audit-standards` 0.8 + dsh 0.2.2-rc.3 + `session_source=dsh`（`dsh-projcache` 投影 + `file-mtime`）

## 结论页

- `1 个在途，已完成待落地 0 / 实施中 1 / 探讨中 0｜残留 3 条｜待人工确认 2 条｜tip 7f94ff98`
- 只读声明：本轮对被盘对象零写操作——未 commit、未 merge、未删对象、未切换任何现场工作树；仅在执行入口侧落盘本报告。

### 动词要点

- 先修可行 受控废弃报告 20261115-170633 现场，进度 0/19、0/18、0/23、0/19，实施中，信号弱，#3
- 可弃 合并 master 后重验证据 现场，过期副本已定谳，信号弱，#1
- 可弃 立项 wire-priority-contract-consumers 现场，过期副本已定谳，信号弱，#2
- 可回收 登记 D-07 会话归档义务定位 现场，干净且已并入 master，信号弱，#4
- 待确认 四个现场的会话归属缺失，是否补扫投影后重盘，#5
- 待确认 master 工作区两处未提交改动，是否单独收口，#6

### 残留清单

| # | 对象 | 它是什么 | 处置 | 交谁 |
|---|------|---------|------|------|
| 1 | 合并 master 后重验证据 现场，信号弱 | 一次准出重验的证据与报告提交，现场只剩一次治理跑批的证据副本，且副本路径被写坏成一串无分隔符目录名 | 可弃 | 人工点头 → and-feature-discard |
| 2 | 立项 wire-priority-contract-consumers 现场，信号弱 | 一次 change 立项提交，未提交内容是该 change 归档副本的同字节拷贝 | 可弃 | 人工点头 → and-feature-discard |
| 4 | 登记 D-07 会话归档义务定位 现场，信号弱 | 停在 master 尖端、无未提交内容的空转现场 | 可回收 | and-env-tidy |

## 证据附录（覆核层，不限长）

| # | 判据 | 对象 | 字段投影 | 复核 |
|---|------|------|---------|------|
| 1 | E4 · L2.5 过期副本 · 残留 | `D:/code/andops/.agents/worktrees/dsh-712307ae-1487`，分支 `feature/machine-pinning-guard`，主会话「无（投影缺失）」 | `merged_to_master=true`、`dirty=true`、`in_merge=false`、`ahead_master=0`、`behind_master=70`；mirror `not-mirror`（`dirty_count=18`、`compared=18`、`equal=0`，reason「存在与 master 不等的未提交内容（18 处），dirty 信号成立」）；L2.5：18 个文件的 git blob SHA1 与 master `dev-notes/governance/20261114-092523/evidence/` 同名文件逐一相等，例 `3b5fb3db8df22260ed19038ce714d8b31de21a0a`（`runs/20261114-092844-3c1fbfe/unit/andops/junit.xml`）；例外 1 件 `suites.log`（`8e081569b7f8bb92c7521fb250af988b6ad898ad`）不在 master 证据闭集；change 核销 3/3 `reconciled`（`add-dsh-state-reader` 26/26、`add-machine-pinning-guard` 6/6、`align-machine-active-format` 4/4）；`last_activity=2026-11-14 09:20:34`（`source=branch`）、`stale_days=2` | `git -C "D:\code\andops\.agents\worktrees\dsh-712307ae-1487" status --short`；`python .dsh\skills\_shared\worktree_mirror_check.py --dir "D:\code\andops\.agents\worktrees\dsh-712307ae-1487" --master-dir D:\code\andops`；`git -C D:\code\andops ls-tree -r master -- dev-notes/governance/20261114-092523`；`python .dsh\skills\_shared\worktree_archive_reconcile.py --master-dir D:\code\andops --change add-dsh-state-reader --change add-machine-pinning-guard --change align-machine-active-format` |
| 2 | E4 · L2.5 过期副本 · 残留 | `D:/code/andops/.agents/worktrees/dsh-bf4c3105-6c56`，分支 `dsh-bf4c3105-6c56`，主会话「无（投影缺失）」 | `merged_to_master=true`、`dirty=true`、`in_merge=false`、`ahead_master=0`、`behind_master=198`；mirror `not-mirror`（`dirty_count=4`、`equal=0`，reason「存在与 master 不等的未提交内容（4 处），dirty 信号成立」）；未提交 4 件全为 `openspec/changes/fix-contract-test-ns-leak/` 下 `.openspec.yaml` / `design.md` / `proposal.md` / `tasks.md`；L2.5：`proposal.md` 未跟踪 blob `b1e1ddd77e3a4f39e876178971cca5ce4325b33f` 与 master 归档 `openspec/changes/archive/2026-11-13-fix-contract-test-ns-leak/proposal.md` blob 同值；change 核销 4/4 `reconciled`（`add-dsh-state-reader` 26/26、`closeout-chain-gaps` 22/22、`fix-contract-test-ns-leak` 10/10、`wire-priority-contract-consumers` 10/10）；`last_activity=2026-11-12 22:17:34`（`source=branch`）、`stale_days=3` | `git -C "D:\code\andops\.agents\worktrees\dsh-bf4c3105-6c56" status --short`；`python .dsh\skills\_shared\worktree_mirror_check.py --dir "D:\code\andops\.agents\worktrees\dsh-bf4c3105-6c56" --master-dir D:\code\andops`；`git -C D:\code\andops ls-tree -r master -- openspec/changes/archive/2026-11-13-fix-contract-test-ns-leak`；`git -C "D:\code\andops\.agents\worktrees\dsh-bf4c3105-6c56" hash-object openspec/changes/fix-contract-test-ns-leak/proposal.md` |
| 3 | 在途 · 实施中 · 值得？是 · 可以？否 → 先修可行（阻塞：W4 需先 update-change，F-47） | `D:/code/andops/.agents/worktrees/dsh-c51d59cd-9b35`，分支 `feature/closeout-refactor`，主会话「无（投影缺失）」 | `merged_to_master=true`、`dirty=true`、`in_merge=false`、`ahead_master=0`、`behind_master=1`；mirror `not-mirror`（`dirty_count=17`、`equal=0`）；未提交 17 件 = 4 个 change 目录 + `dev-notes/analysis/20261115-requirements-harvest/report.md`；change 核销 4/4 `not-reconciled`（reason「master 归档无同名归档（worktree 侧信号成立）」）；勾选比分（`changes_tasks_source=cli`）：`add-duplicate-implementation-audit` 0/19、`align-assembly-face` 0/18、`align-norm-tiers` 0/23、`refactor-closeout-standards` 0/19；`last_activity=2026-11-15 17:34:46`（`source=branch`）、`stale_days=0`；值得？证据：四个 `openspec/changes/<name>/proposal.md` 的 Why 段均指向台账仍开放的缺口（`code` 内容面无审计、`.dsh` 三层混装无所有权表、`business` 层名实不符、两份收口标准复述漂移）；可以？证据：`dev-notes/issues.md` F-47「W4 `align-norm-tiers` 仍按 W7 之前写…apply 前需 update-change」 | `git -C "D:\code\andops\.agents\worktrees\dsh-c51d59cd-9b35" status --short`；`python .dsh\skills\_shared\worktree_archive_reconcile.py --master-dir D:\code\andops --change add-duplicate-implementation-audit --change align-assembly-face --change align-norm-tiers --change refactor-closeout-standards`；`Select-String -Path "openspec\changes\<name>\tasks.md" -Pattern '\[x\]'`（工作树内，实测 0 命中） |
| 4 | E1 · 残留 | `D:/code/andops/.agents/worktrees/dsh-7d6abda0-796d`，分支 `dsh-7d6abda0-796d`，主会话「无（投影缺失）」 | `merged_to_master=true`、`dirty=false`、`in_merge=false`、`ahead_master=0`、`behind_master=0`；`head=7f94ff98133ee447ca2d1841ac76b64460149d63`（= master tip）、`changes_tasks=[]`；`last_activity=2026-11-15 17:47:17`（`source=branch`）、`stale_days=0` | `git -C "D:\code\andops\.agents\worktrees\dsh-7d6abda0-796d" status --short`；`git -C D:\code\andops worktree list` |

### 待人工确认

| # | 存疑点 | 双方证据 | 建议问法 |
|---|--------|---------|---------|
| 5 | 会话面归属缺失：inventory 只取到 4 个现场的「无会话」，而工作树目录名内含会话 id 前缀，投影无对应会话（`source_reasons.sessions=source=dsh-projcache`） | 得：`sessions` 共 2 条，`directory` 均 `D:/code/andops`，`worktree_to_session` 仅 master 一行（`eac85a76`「数据恢复占位会话」）；失：目录名 `dsh-712307ae-1487` / `dsh-7d6abda0-796d` / `dsh-bf4c3105-6c56` / `dsh-c51d59cd-9b35` 的 id 前缀在 `sessions` 中 0 命中 | 这四个现场的会话已在 DSH 投影里缺失，本轮按分支活跃单源作了判定；是否先补扫会话投影再重盘一轮？ |
| 6 | 执行入口工作区有两处未提交改动，既不属 E 清单也不属在途行（无载体 change），处置归属拿不准 | `git -C D:\code\andops status --porcelain` = ` M dev-notes/issues.md`、`?? norms/business/.andops-norms.json`；前者为 2026-11-15 19:11 一轮会话写入台账后的残留（`dev-notes/issues.md` 版本 2.4→2.5、F-55/F-56/F-57 三行），后者为 F-49 已知生成物 | master 上这两处未提交改动是否本轮之外单独收口提交？ |

### 口径与记因

- `changes_source` 原值 `cli-failed:command not found: ['openspec', 'list', '--json']`：引擎经 python `subprocess` 调 `openspec` 在 Windows 上无法解析 `.cmd` shim。同一命令在 PowerShell 直跑 `rc=0`，`changes=[]`、`root={"path":"D:\\code\\andops","source":"nearest"}`，即 master 侧确无在册 change，附表 C 形态为空；此为空表事实的复核，[禁止] 以空表当「全量未登记」。宿主侧 `openspec` 版本 1.14.3。
- `worktree_source=git`（dsh 宿主无 worktree 注册表）→ E3 记 N/A：`unregistered_worktrees=null`、`orphan_records=[]`，未做双向表差集。
- `projectID` 为空、`project_id_source=dsh`；`session_source=dsh`、`idle_source=file-mtime`；`db_probe` 空（`opencode_version=null`、`tables=[]`、`queries=[]`）。
- 会话活跃取 `time_idle`（`session_clock=idle`）：master 现场 2 条会话，主会话按「顶层 + `time_idle` 最新」取「数据恢复占位会话」，`time_idle=1794799421617`；另一条 `aff36d82` 标题为空、`time_idle=1794791530649`。
- L2.5 定谳方法：对未跟踪文件按 git blob 规则（`blob <size>\0` + 内容）现算 SHA1，与 `git ls-tree -r master` 同路径 blob 比对；#1 命中 18/18、#2 命中 1/1，故均判「过期副本」。`suites.log` 不在 master 证据闭集（对应 F-50「runs 归档不含 `*.log`」），未计入定谳样本。
- 关联伪影：`correlations.orphans.branches` 含两条已合并分支，`orphans.worktrees`、`orphans.sessions` 为空——E3 N/A 下该字段不作幽灵判定。
- 历史轮对照：上一轮治理报告 `dev-notes/governance/20261115-164949/report.md`（tidy 只读审计）与 `dev-notes/governance/20261115-170633/`（受控废弃）；F-52 已登记 dsh `projcache` 会话归属折叠，本轮的 #5 为其同类现象。
- 时效：master tip `7f94ff98` 与盘点时刻一致；若并发收口会话推进 master，本报告结论即刻过期，须按新 tip 重跑。
- 产物提交记账：本报告以显式路径提交落库；推送 `origin/master` 两度失败——首次 `git push` rc=128，MSYS ssh 报 `NtCreateDirectoryObject(...) 0xC0000022`；解除只读沙箱后重试仍 rc=128，改为 `Host key verification failed`（ssh 主机指纹未受信）。按 §八「提交 / 推送失败 → 记账、不阻断盘点链收尾」处理——报告已在盘上且已入库，本地领先远端 1 个提交，远端同步待人工补 `known_hosts` 或改用 HTTPS 时执行。
