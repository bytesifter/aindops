# worktree 价值盘点报告

## 头部记因（5 行封顶）

- 盘点时刻：2026-11-14 09:19:05
- master tip：019a09e4
- 执行入口：D:\code\andops
- 数据面：worktree 9 / 分支 3 / change 1 / 会话 0 / 注册记录 0
- 口径与指纹：audit-standards 0.7 + opencode 无命令面 + 命中表 project 查询失败

## 结论页

- `3 个在途，已完成待落地 0 / 实施中 2 / 探讨中 1｜残留 6 条｜待人工确认 0 条｜tip 019a09e4`
- 只读声明：本轮对被盘对象零写操作；仅新增本报告并在执行入口提交。

### 动词要点

- 推进 清理认领行残留的重验轮，进度 10/10，实施中，#1
- 推进 任务 1.1 复判解阻的退役现场，进度 1/18，探讨中，#2
- 推进 dsh 状态读取面，进度 0/26，实施中，#3
- 可回收 5 个已并入且干净的工作现场，#4
- 可弃 1 个已并入但带未跟踪副本的现场，人工点头后，#5

### 残留清单

| # | 对象 | 它是什么 | 处置 | 交谁 |
|---|------|---------|------|------|
| 4 | 5 个已并入且干净的工作现场 | 会话工作树，分支均已并入 master 且无未提交内容 | 可回收 | and-env-tidy |
| 5 | 1 个已并入但带未跟踪副本的现场 | 分支已并入 master，未跟踪副本属已归档 change 的过期拷贝 | 可弃 | 人工点头后 and-feature-discard / and-env-tidy |

## 证据附录（覆核层，不限长）

| # | 判据 | 对象 | 字段投影 | 复核 |
|---|------|------|---------|------|
| 1 | A 现场承载 / 值得？是 / 可以？是 | `D:/code/andops/.agents/worktrees/dsh-712307ae-1487`；分支 `feature/machine-pinning-guard`；行标识取 HEAD 提交主题「chore(qualify): 清理认领行残留 .handle ×3（重验环）」 | `merged_to_master=false`；`ahead_master=6`；`behind_master=0`；`dirty=true`（1 处 `.dsh` 镜像同步）；mirror `not-mirror`（1 mismatch：`.dsh/skills/and-feature-assess/references/assessment-standards.md` 内容 = HEAD `skills/` 源文件 blob `691bd29a`）；`changes_tasks` = add-machine-pinning-guard 6/6、align-machine-active-format 4/4；`last_activity=2026-11-14 09:11:40`（source=branch）；`stale_days=0` | `git -C D:/code/andops/.agents/worktrees/dsh-712307ae-1487 log --oneline master..HEAD`；`git -C D:/code/andops/.agents/worktrees/dsh-712307ae-1487 status --porcelain`；`python skills/_shared/worktree_mirror_check.py --dir D:/code/andops/.agents/worktrees/dsh-712307ae-1487 --master-dir D:/code/andops` |
| 2 | A 现场承载 / 值得？是 / 可以？是 | `D:/code/andops/.agents/worktrees/retire-fallback-evidence-face`；分支 `feature/retire-fallback-evidence-face`；行标识取 HEAD 提交主题「docs(openspec): 任务 1.1 复判解阻（F-27 两 change 均已并入 master；分支同步 05bec40a）」 | `merged_to_master=false`；`ahead_master=4`；`behind_master=4`；`dirty=false`；`changes_tasks` = retire-fallback-evidence-face 1/18；`last_activity=2026-11-13 23:46:04`（source=branch）；`stale_days=0`；`origin_ref=origin/feature/retire-fallback-evidence-face`，`ahead_origin=0` / `behind_origin=0`；领先提交全落 `openspec/changes/retire-fallback-evidence-face/**` | `git -C D:/code/andops/.agents/worktrees/retire-fallback-evidence-face log --oneline master..HEAD`；`git -C D:/code/andops/.agents/worktrees/retire-fallback-evidence-face status --porcelain` |
| 3 | C master 登记未开工 / 值得？是 / 可以？是 | change `add-dsh-state-reader`；无关联分支、无现场携带；会话亲缘无 | `changes_registry.last_activity=2026-11-10 20:44:52`（source=master-registry）；`stale_days=3`；`branch_tasks=null`；`openspec list` status=`in-progress`，0/26 | `openspec list --json`；`git -C D:/code/andops log -1 -- openspec/changes/add-dsh-state-reader` |
| 4 | E1 已并入干净 | ① `D:/code/andops/.agents/worktrees/dsh-34f12d95-eb37`，分支 `dsh-34f12d95-eb37`，HEAD `71b8e82a`<br>② `D:/code/andops/.agents/worktrees/dsh-7c6d851b-6c28`，分支 `dsh-7c6d851b-6c28`，HEAD `34f9061c`<br>③ `D:/code/andops/.agents/worktrees/dsh-b59908da-36d8`，分支 `dsh-b59908da-36d8`，HEAD `ce82e525`<br>④ `D:/code/andops/.agents/worktrees/dsh-b9b2645b-2568`，分支 `dsh-b9b2645b-2568`，HEAD `230dc6e0`<br>⑤ `D:/code/andops/.agents/worktrees/fix-integration-evidence-integrity`，分支 `feature/fix-ev-root-clobber-in-verb-test`，HEAD `52061ead` | 五处均 `merged_to_master=true`、`dirty=false`、`in_merge=false`；`behind_master` 依次为 47 / 121 / 48 / 55 / 38；`stale_days` 依次为 0 / 1 / 0 / 0 / 0 | `git -C <各目录> status --porcelain`；`git -C D:/code/andops merge-base --is-ancestor <各 HEAD> master` |
| 5 | E4 过期副本 / 可弃 | `D:/code/andops/.agents/worktrees/dsh-bf4c3105-6c56`；分支 `dsh-bf4c3105-6c56`，HEAD `34f9061c` | `merged_to_master=true`；`dirty=true`（4 处未跟踪：`openspec/changes/fix-contract-test-ns-leak/{.openspec.yaml,design.md,proposal.md,tasks.md}`）；`in_merge=false`；reconcile `fix-contract-test-ns-leak=reconciled`（归档 10/10），`closeout-chain-gaps=reconciled`（归档 22/22）；mirror `not-mirror`（4 mismatch，均为 master 无此 blob 的新增内容）→ L2.5 过期副本 | `python skills/_shared/worktree_archive_reconcile.py --master-dir D:/code/andops --change fix-contract-test-ns-leak --change closeout-chain-gaps`；`python skills/_shared/worktree_mirror_check.py --dir D:/code/andops/.agents/worktrees/dsh-bf4c3105-6c56 --master-dir D:/code/andops` |

### 口径与记因

- `project_id_source`：`db-failed:command not found: ['opencode','db','select id, worktree from project','--format','json'];api-failed:command not found: ['opencode','api','GET','/api/project']`——本机为 dsh 宿主，无 opencode 命令面，projectID 不可解析。
- `session_source=skipped:projectID-unresolved`、`worktree_source=skipped:projectID-unresolved`、`changes_source=cli`；`orphan_records=[]`；`unregistered_worktrees=null`（worktree_source 非 db，表差集不可信，不判 E3）。
- `db_probe`：`opencode_version=null`，`tables=['project']`，`queries=[{table:'project', ms:5, ok:false}]`。
- 会话面 N/A（dsh 不支持 命令面）：主表现场行标识退化为 HEAD 提交主题并标「信号弱」；DSH 本地会话缓存不在 `worktree_inventory.py` 的 opencode 数据面内，本轮不使用，会话计数为 0。
- 执行入口 master 自身 `dirty=true`：`.dsh/.andops-manifest.json` 已修改 + `norms/business/.andops-norms.json` 未跟踪，均为 CLI 生成物，不属现场工作，未计入 E 清单。
- L2 核销：`add-machine-pinning-guard` / `align-machine-active-format` / `retire-fallback-evidence-face` 均 `not-reconciled`（master 归档无同名归档，worktree 侧信号成立）；`fix-contract-test-ns-leak` `reconciled`（10/10）；`closeout-chain-gaps` `reconciled`（22/22）。
- 活跃取源：A 形态 `last_activity` 均 source=branch（会话侧不可得）；C 形态 source=master-registry；无 `last_activity=null` 的现场。
- 历史轮对照：`dev-notes/analysis/20261113-worktree-audit-inflight-and-residue/report.md`（上一轮：在途 6 / 残留 9）。
- 只读边界：未对任何被盘现场执行 commit / merge / 删除 / 切换 worktree / 目标机写；报告落盘与提交按 audit-standards §八 属产物必达，不属现场状态变更。
