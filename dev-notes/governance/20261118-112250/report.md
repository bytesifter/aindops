# 受控废弃报告 20261118-112250

- 时间：2026-11-18 11:22:50
- 应用：andops（DSH 装配面，`project_id_source=dsh`）
- 执行入口：M（= D:/code/andops，master worktree）
- 候选来源：`dev-notes/governance/20261118-093255/report.md`（and-env-tidy 第 4 轮：worktree 环境治理报告，2026-11-18 09:32）
- 操作档（profile）：apply
- 废弃标准版本：1.8（`skills/and-feature-discard/references/discard-standards.md`）
- 授权形态：乙档（已合并且内容可还原，批量清单 + 一次授权）/ 甲档（未合并或含不可还原件，逐对象授权）/ 丙档（派生残留，本轮空集）

## 要点（先看这里）

- 候选共 35 项：乙档 13 项（9 棵可还原目标机工作树 + 3 条已合并孤儿分支 + 1 个本机空壳目录）；甲档 22 项（10 棵含不可还原件的目标机工作树 + 2 条未合并分支 + 8 个已归档会话 + 2 条 stash）。
- 丙档（`## 派生残留（无主）`）为本轮空集：目标机无 `andops-*` ns、无归属标注。
- 授权状态：**已授权并执行**——用户 2026-11-18 11:48 授权 B-1…B-13 + A-1…A-22（理由「无」），12:05 追加授权 19 条已合并分支 ref；结果见「授权与丢弃结果」。
- 候选面之外（只读发现，不处置）：目标机另检出 3 棵 detached 工作树（`converge-dev-notes-strata`、`master-t2-20261115-001218`、`master-t2-20261115-103758`）与父目录下 `dev-notes/`、`feature/` 两个非工作树目录，均未被 2026-11-18 治理报告枚举 → 见「异常 / 发现」。

## 废弃候选（逐个归纳 + 丢失清单）

### 乙档批量：已合并且内容可还原（批量清单 + 一次授权）

> 全部对象 `merged_to_master=true`（本地 master 8b22490a 实读 `merge-base --is-ancestor` 成立），无未入 master 提交；未跟踪 / 非白名单忽略件逐件 blob-reachable（证词见 `evidence/untracked-reachability.txt`、`evidence/ignored-nonwhitelist.txt`）。

| ID | 对象 | 类型 | 尖端 SHA | 未跟踪 / 忽略件 | 丢失清单 |
|---|---|---|---|---|---|
| B-1 | /root/.andops/worktrees/andops/feature/add-capability-unit-selection | target-worktree | 5259e655e4de9afbd26fc140467b1b6027eee864 | 未跟踪 13（全可还原）；忽略 9 白名单目录 + 1 .log（可还原） | 无不可还原内容 |
| B-2 | /root/.andops/worktrees/andops/feature/add-concept-docs-norm | target-worktree | 983bad991bf5ddcb528db712cf3ec1b9981d05f4 | 未跟踪 13（全可还原）；忽略 9 白名单 + 1 .log（可还原） | 无不可还原内容 |
| B-3 | /root/.andops/worktrees/andops/feature/add-g3-reverify-guidance | target-worktree | 2702ed0f7d8d688b086aad4782c8d7efc170c85e | 未跟踪 13（全可还原）；忽略 9 白名单 + 1 .log（可还原） | 无不可还原内容 |
| B-4 | /root/.andops/worktrees/andops/feature/add-prose-style-norm | target-worktree | 1998bd02c721fa1758ef22fe64e8c6e0f16b0d89 | 未跟踪 13（全可还原）；忽略 9 白名单 + 1 .log（可还原） | 无不可还原内容 |
| B-5 | /root/.andops/worktrees/andops/feature/define-andops-2x | target-worktree | 8c90e024138fafb99ba425cb5a65d0d9835187a5 | 未跟踪 15（全可还原）；忽略 11 白名单 + 1 .log（可还原） | 无不可还原内容 |
| B-6 | /root/.andops/worktrees/andops/feature/enforce-branch-change-binding | target-worktree | 279b7cf2083dbc5aa7ee2b798f9c403ecfb4d419 | 未跟踪 13（全可还原）；忽略 9 白名单 + 1 .log（可还原） | 无不可还原内容 |
| B-7 | /root/.andops/worktrees/andops/feature/issue-ledger-redesign | target-worktree | 97e6f5921bae9bd643e61acb2ef929370bf7127e | 未跟踪 8（全可还原）；忽略 9 白名单 + 2 文件（可还原） | 无不可还原内容 |
| B-8 | /root/.andops/worktrees/andops/feature/retire-fallback-evidence-face | target-worktree | 6e8043c6db1dc177c05b7ff925b336f91b9c925b | 未跟踪 24（全可还原）；忽略 11 白名单 | 无不可还原内容 |
| B-9 | /root/.andops/worktrees/andops/issue-ledger-redesign | target-worktree | 2cea432577da4af3c8a17262ae477b1116b600a5 | 未跟踪 13（全可还原）；忽略 9 白名单 + 1 文件（可还原） | 无不可还原内容 |
| B-10 | feature/closeout-chain-hardening（目标机 bare 仓，无工作树） | branch（orphan-merged） | cf3b077390f70640d5f12171d4d6f334a90193f9 | - | 无（已合并，ref 删除仅丢 ref 名） |
| B-11 | feature/governance-trust（目标机 bare 仓，无工作树） | branch（orphan-merged） | 3c2ba40f93371a35aa0938d715ae8ffb6c7659e8 | - | 无（已合并） |
| B-12 | feature/redefine-product-theme（目标机 bare 仓，无工作树） | branch（orphan-merged） | 6b537f3609549e9ce343817adeadfe8d3e0405f0 | - | 无（已合并；尖端落后 master 8 提交，内容已在主干） |
| B-13 | D:/code/andops/.agents/worktrees/redefine-product-theme | local-worktree（空壳） | b602c516131d160a5b7fb946dea1b6892fe6a1d3 | 目录空（0 件） | 无（空目录） |

- B-1…B-9 的执行通道：通道 2（逐件取证后白名单 `git clean -fd --` 清理未跟踪 / 忽略件 → `git worktree remove`）；删除前 [必须] 逐条复验 `merge-base --is-ancestor`，白名单目录按判据① 例外三前提逐目录列明（`git check-ignore` 覆盖、`git ls-files`=0、工具生成）。
- B-10…B-12 为已合并孤儿分支：执行 `git -C /root/.andops/repos/andops.git branch -d`（[禁止] `-D`）。**执行前置**：目标机 bare 仓 `master` 停在 `c92f5453`（stale），`-d` 的合并检查会假拒；需先将 bare `master` 以 `fetch origin master:master` 快进到 `8b22490a`（只快进、不改写提交；操作留痕）。
- B-13 为注册已移除的空目录，普通目录删除（非 git 动作）；历史处置因被进程占用失败（F-84），本轮复验占用是否解除。

### 甲档逐对象：含不可还原件 / 未合并（逐对象授权）

> 每个对象 [必须] 由人**逐条**授权（对象 + 理由）；以下「不可还原件」均已实读 blob 不在 `rev-list --objects --all` 可达集，删除后内容丢失。

| ID | 对象 | 类型 | 尖端 SHA | 不可还原件（丢失清单） |
|---|---|---|---|---|
| A-1 | feature/add-runner-go-image | target-worktree | 9fcff4817c699d8c381ff456e8b8fa0aa680ad70 | 2 件：`dev-notes/test-reports/add-runner-go-image/runs/20261106-093436-bb7f7a4/checks/shell-syntax/shell-syntax.json`（未跟踪）；`.../20261105-231316-c5293a1/systest/andops/suites.log`（忽略） |
| A-2 | feature/audit-qualify-admit-materials | target-worktree | 0e9ccffd05fb95e4268c07124ff5914743563ada | 1 件：`dev-notes/test-reports/audit-qualify-admit-materials/runs/20261106-090658-4ea2e90/checks/shell-syntax/shell-syntax.json`（未跟踪） |
| A-3 | feature/define-audience-faces-converge-templates | target-worktree | a07af17a3e7dae366de741ffb1ea02da1d981978 | 1 件：`dev-notes/feature/2026.11.08-define-audience-faces-converge-templates/test-reports/runs/20261108-233229-c0c4cb6/systest/andops/suites.log`（忽略） |
| A-4 | feature/fix-ev-root-clobber-in-verb-test | target-worktree | 6965ddae7c467a66747861fbb6c285147fef42d9 | 3 件：`runs/20261113-230708-d82b8a5/systest/andops/suites.rc`、`runs/20261113-230709-d82b8a5/checks/shell-syntax/shell-syntax.json`（未跟踪）；`runs/20261113-230708-d82b8a5/systest/andops/suites.log`（忽略） |
| A-5 | feature/fix-integration-evidence-integrity | target-worktree | b510faf8f013ef054925350110128ff87d83f81f | 4 件：`runs/20261113-215317-dc0536f/checks/shell-syntax/shell-syntax.json`、`runs/20261113-224543-dc0536f/systest/andops/suites.rc`（未跟踪）；`runs/20261113-214658-dc0536f|224543-dc0536f/systest/andops/suites.log`（忽略×2） |
| A-6 | feature/fix-residue-and-merge-form | target-worktree | ab3b79e45fc4659e39125b096f34e7927d2452d2 | 1 件：`.../runs/20261111-230448-d3fb94c/systest/andops/suites.log`（忽略） |
| A-7 | feature/fix-test-contract-audit-findings | target-worktree | dc254a9bb3fbae10fd864806890665c52cb3e655 | 5 件：`runs/20261102-204200-87a2d5b/unit/andops/junit.xml`、`runs/20261102-204216-87a2d5b/unit/cli/junit.xml`、`runs/20261102-204324-87a2d5b/systest/andops/junit.xml`（未跟踪）；`runs/20261102-194548-c7bcaee|204324-87a2d5b/systest/andops/suites.log`（忽略×2） |
| A-8 | feature/machine-pinning-guard | target-worktree | 44918771e526e921cda07ef30cfd7b433bf19698 | 14 件：12 个 `junit.xml` / `summary.json` / `suites.rc` / `shell-syntax.json`（未跟踪）+ 2 个 `suites.log`（忽略）；明细见附表 L-1 |
| A-9 | feature/rebind-andops-machine-101-temp | target-worktree | d51a36cf741fbcaf1fdb673af4480983e6a99a04 | 5 件：`runs/20261108-204512-26227f9/` 下 4 件（unit andops/cli 的 junit.xml + summary.json）+ 1 个 `suites.log`（忽略） |
| A-10 | feature/restore-executor-quota-and-dash-idle-semantics | target-worktree | 9d5b60729d201bf3894bb5c268dfb1e075974f41 | 3 件：`runs/20261108-021925-a91d851/unit/{andops,cli}/junit.xml`、`runs/20261108-022200-a91d851/checks/shell-syntax/shell-syntax.json`（未跟踪） |
| A-11 | feature/add-host-liveness-probe | branch（orphan-unmerged，目标机 bare 仓） | 529077cf2b4f3dc4e2b527ab6dcc510546186ec5 | 未合并提交 2 条（相对 master；改动约 24 文件 / +305 −19，主题「add-host-liveness-probe 补课段 qualify 留痕」）；[禁止] 视作已合并 |
| A-12 | feature/align-machine-dashboard-catalog | branch（orphan-unmerged，目标机 bare 仓） | 2905bdae908573297753c8006df1fdf37c24928b | 未合并提交 2 条（相对 master；约 25 文件 / +982 −53，主题「align machine dashboard catalog」） |
| A-13 | session-2ccbf186-9796-4c36-a6e4-1aa0c1ccdfff「F-19 与 F-05 修复会话」 | session（已归档） | - | 会话记录 30 KB（已归档；代码不受影响） |
| A-14 | session-3fbda75a-7ad1-4b65-8e64-5d69b44d15f0「数据恢复占位会话」 | session（已归档） | - | 会话记录 33 KB |
| A-15 | session-4dc33f2a-12f7-41d3-bf48-7026a32ec701「数据恢复占位会话」 | session（已归档） | - | 会话记录 29 KB |
| A-16 | session-667c8d9b-355c-4b8e-9e38-6ec43a53a6e5「数据恢复占位会话」 | session（已归档） | - | 会话记录 39 KB |
| A-17 | session-aff36d82-2484-49ee-8308-fde3149e0f9f「会话归档与删除功能开发」 | session（已归档） | - | 会话记录 1.2 MB |
| A-18 | session-be63b007-f1e7-4f9c-9fa4-f71493c7d59d「路线图第七行高优问题」 | session（已归档） | - | 会话记录 28 KB |
| A-19 | session-dcc15905-2459-4ce9-af55-2993bbb5038d「数据恢复占位会话」 | session（已归档） | - | 会话记录 30 KB |
| A-20 | session-a38e5d8b-d165-4b9a-b916-0420f8bdea2b「数据恢复占位会话」 | session（已归档，目录属 W2） | - | 会话记录 39 KB |
| A-21 | stash@{0} | stash | 394dd9cc06688fb71fb600ae26cf95448bbc0270 | 1 文件（`.opencode/commands/and-openspec-upstream-audit.md` 描述微调 + dist CRLF 噪音）；可还原 |
| A-22 | stash@{1} | stash | f04c071979f2bc47479a7d22735474fef62d1010 | **不可还原**：14 文件不在可达对象集（`.opencode/skills/and-machine-manage/*` 6、`skills/and-machine-manage/*` 6、`norms/agents-defaults.yaml`、`openspec/changes/upgrade-buildkit-and-realigned-gc-policy/tasks.md`） |

- A-1…A-10 的执行通道：通道 3（`path=authorized`）——逐对象授权后，先按白名单 `git clean -fd -- <取证路径>` + `git restore --`，再 `git worktree remove`；[禁止] `--force`。
- A-11 / A-12 为未合并分支（甲档）：删除 = 目标机 bare 仓 `git -C ~/.andops/repos/andops.git branch -D <分支>`（经授权 `-D` 为合法路径）；远端 `origin` 无同名 ref（`git ls-remote --heads origin` 实读为空），无需远端确认。
- A-13…A-20 为 DSH 会话：`delete_session` 前置已归档（`archivedSessionIds` 命中，实读目录存在），先 `dry_run:true` 预览再显式执行；[禁止] 直接删 `~/.dsh/sessions` 文件。
- A-21 / A-22 为 stash：`git stash drop <ref>` 逐对象授权；A-22 丢失清单 [必须] 逐条展示后方可执行。

### 丙档：派生残留（无主）

| 对象 | 归属分支 | 判定依据 | 丢失清单摘要 |
|---|---|---|---|
| （空集） | - | 治理报告「派生残留（无主）」为空；本轮复核目标机 `kubectl get ns` 无 `andops-*` / 无 `andops-ns-owner` 标注 | - |

## 保留（本轮不处置）

| 对象 | 原因 |
|---|---|
| /root/.andops/worktrees/andops/master | 部署基准工作树（discard-standards §五「[禁止] 触碰部署基准 master 与 ~/.andops/worktrees/andops/master」）→ 治理报告将其列入已合并载体残留属归类误判，本 skill 不处置 |
| /root/.andops/worktrees/andops/converge-dev-notes-strata（detached） | 候选面之外（治理报告未枚举）；目标机 detached 工作树未被盘点覆盖 → 见「异常 / 发现」 |
| /root/.andops/worktrees/andops/master-t2-20261115-001218、-103758（detached） | 同上（两棵 T2 隔离树残留，未在治理报告候选清单） |
| /root/.andops/worktrees/andops/dev-notes、feature/ | 父目录下两个非 git 工作树目录（疑似历史目录残留），未在报告候选清单 → 不处置 |
| W1 `dsh-bf4c3105-6c56` / W2 `feature/closeout-refactor` | feature 态脏，归 and-feature-qualify（治理报告已定） |
| M master 工作区脏 | 归 and-feature-admit 收口（治理报告已定） |

## 异常 / 发现

| 类型 | 说明 |
|---|---|
| 盘点覆盖缺口（新发现） | 治理报告 `target_branches` 只覆盖「分支承载」的工作树；目标机 detached 工作树 3 棵（converge + T2×2，均 dirty 22–31 件）未被枚举 → 建议登记台账（`inventory` 未覆盖 detached target worktree） |
| 归类误判 | 治理报告将部署基准 `master` 工作树列入「已合并载体残留」，与 discard 红线冲突 → 本 skill 保留不处置，建议 tidy 下一轮修正归类 |
| 认证前置 | 目标机 bare `master` stale（c92f5453），已合并孤儿分支 `-d` 会假拒 → 执行前需 `fetch origin master:master` 快进（只快进，不改写） |

## 授权与丢弃结果

### 授权记录

| 时间 | 授权范围 | 理由 | 留痕 |
|---|---|---|---|
| 2026-11-18 11:48 | 乙档 B-1…B-13；甲档 A-1…A-22（含 10 棵含不可还原件工作树、2 条未合并分支、8 个已归档会话、2 条 stash） | 「无」 | 本报告 + `evidence/run-2-reclaim.txt` |
| 2026-11-18 12:05 | 追加：19 条已合并分支 ref（工作树回收后新出现的无承载孤儿） | 「一并删除这 19 条已合并分支 ref」 | `evidence/branch-refs-deleted.txt` |

### 汇总（四态账）

| 对象组 | 数量 | 四态 | path 投影 | 证据 |
|---|---|---|---|---|
| 目标机已合并工作树（B-1…B-9，全部件可还原） | 9 | 已回收 | whitelist | 逐条复验 tip / merged / dirty 计数一致后 `clean -fd -- <取证路径>` → `worktree remove`，rc=0、注册 0、目录消失 |
| 目标机已合并工作树（A-1…A-10，含不可还原件） | 10 | 已回收 | authorized | 同上；不可还原件按逐对象授权删除（丢失清单见 A 表） |
| 目标机已合并孤儿分支（B-10…B-12） | 3 | 已回收 | authorized | 逐条 `merge-base --is-ancestor` 对 origin/master f54fd7c9 通过 → `update-ref -d`；`branch --list` 复核消失 |
| 目标机未合并孤儿分支（A-11 / A-12） | 2 | 已回收 | authorized | 首轮 `branch -D` rc=0（尖端 529077cf / 2905bdae）；次轮复验 absent，未重复动作 |
| 追加：无承载已合并分支 ref | 19 | 已回收 | authorized | 逐条 merge-base 通过 → `update-ref -d`；`branch --list` 复核仅剩 `master` |
| 已归档会话（A-13 / A-14 / A-15 / A-19） | 4 | 已回收 | - | `delete_session`（dry_run 预览 → 显式执行）：session-directory / projection-cache removed，archive-registration unarchived |
| 已归档会话（A-16 / A-17 / A-18 / A-20） | 4 | 保留（宿主拒绝） | - | `delete_session` dry_run 返回 `session-live`（会话仍加载在宿主内存）→ 未删除，`blocked-host` |
| stash（A-21 / A-22） | 2 | 已回收 | - | `git stash drop` 逐条：A-22 先（不可还原）、A-21 后；`git stash list` 空 |
| 本机空壳目录（B-13） | 1 | 失败 | - | 目录为空（0 件）但被其他进程占用，`Directory::Delete` 报 `being used by another process`；F-84 复现，交下一轮 |

- 合计：已回收 **49**（19 工作树 + 24 分支 ref + 4 会话 + 2 stash）／失败 **1**（本机空壳）／保留 **4**（宿主拒绝会话）／未执行 **0**。
- 丙档（派生残留）：空集，未调用入口 `recycle`。

### 逐对象结果（工作树，19）

| ID | 对象 | 尖端 SHA | 结果 |
|---|---|---|---|
| B-1 | feature/add-capability-unit-selection | 5259e655e4de9afbd26fc140467b1b6027eee864 | 已回收（whitelist） |
| B-2 | feature/add-concept-docs-norm | 983bad991bf5ddcb528db712cf3ec1b9981d05f4 | 已回收（whitelist） |
| B-3 | feature/add-g3-reverify-guidance | 2702ed0f7d8d688b086aad4782c8d7efc170c85e | 已回收（whitelist） |
| B-4 | feature/add-prose-style-norm | 1998bd02c721fa1758ef22fe64e8c6e0f16b0d89 | 已回收（whitelist） |
| B-5 | feature/define-andops-2x | 8c90e024138fafb99ba425cb5a65d0d9835187a5 | 已回收（whitelist） |
| B-6 | feature/enforce-branch-change-binding | 279b7cf2083dbc5aa7ee2b798f9c403ecfb4d419 | 已回收（whitelist） |
| B-7 | feature/issue-ledger-redesign | 97e6f5921bae9bd643e61acb2ef929370bf7127e | 已回收（whitelist） |
| B-8 | feature/retire-fallback-evidence-face | 6e8043c6db1dc177c05b7ff925b336f91b9c925b | 已回收（whitelist） |
| B-9 | issue-ledger-redesign | 2cea432577da4af3c8a17262ae477b1116b600a5 | 已回收（whitelist） |
| A-1 | feature/add-runner-go-image | 9fcff4817c699d8c381ff456e8b8fa0aa680ad70 | 已回收（authorized；2 件不可还原已删） |
| A-2 | feature/audit-qualify-admit-materials | 0e9ccffd05fb95e4268c07124ff5914743563ada | 已回收（authorized；1 件） |
| A-3 | feature/define-audience-faces-converge-templates | a07af17a3e7dae366de741ffb1ea02da1d981978 | 已回收（authorized；1 件） |
| A-4 | feature/fix-ev-root-clobber-in-verb-test | 6965ddae7c467a66747861fbb6c285147fef42d9 | 已回收（authorized；3 件） |
| A-5 | feature/fix-integration-evidence-integrity | b510faf8f013ef054925350110128ff87d83f81f | 已回收（authorized；4 件） |
| A-6 | feature/fix-residue-and-merge-form | ab3b79e45fc4659e39125b096f34e7927d2452d2 | 已回收（authorized；1 件） |
| A-7 | feature/fix-test-contract-audit-findings | dc254a9bb3fbae10fd864806890665c52cb3e655 | 已回收（authorized；5 件） |
| A-8 | feature/machine-pinning-guard | 44918771e526e921cda07ef30cfd7b433bf19698 | 已回收（authorized；14 件） |
| A-9 | feature/rebind-andops-machine-101-temp | d51a36cf741fbcaf1fdb673af4480983e6a99a04 | 已回收（authorized；5 件） |
| A-10 | feature/restore-executor-quota-and-dash-idle-semantics | 9d5b60729d201bf3894bb5c268dfb1e075974f41 | 已回收（authorized；3 件） |

### 逐对象结果（分支 ref，24）

| 对象 | 类型 | 尖端 SHA | 结果 |
|---|---|---|---|
| feature/closeout-chain-hardening | orphan-merged | cf3b077390f70640d5f12171d4d6f334a90193f9 | 已回收（merge-base 复核 → update-ref -d） |
| feature/governance-trust | orphan-merged | 3c2ba40f93371a35aa0938d715ae8ffb6c7659e8 | 已回收（同上） |
| feature/redefine-product-theme | orphan-merged | 6b537f3609549e9ce343817adeadfe8d3e0405f0 | 已回收（同上） |
| feature/add-host-liveness-probe | orphan-unmerged | 529077cf2b4f3dc4e2b527ab6dcc510546186ec5 | 已回收（branch -D rc=0） |
| feature/align-machine-dashboard-catalog | orphan-unmerged | 2905bdae908573297753c8006df1fdf37c24928b | 已回收（branch -D rc=0） |
| 追加 19 条（add-capability… / issue-ledger-redesign） | 无承载已合并 ref | 逐条见 `evidence/branch-refs-deleted.txt` | 已回收（merge-base 复核 → update-ref -d；复核仅剩 master） |

### 逐对象结果（会话，8）

| ID | 会话 | 结果 |
|---|---|---|
| A-13 | session-2ccbf186…「F-19 与 F-05 修复会话」 | 已回收（目录 + 投影缓存 removed） |
| A-14 | session-3fbda75a…「数据恢复占位会话」 | 已回收 |
| A-15 | session-4dc33f2a…「数据恢复占位会话」 | 已回收 |
| A-16 | session-667c8d9b…「数据恢复占位会话」 | 保留（宿主拒绝 `session-live`） |
| A-17 | session-aff36d82…「会话归档与删除功能开发」 | 保留（宿主拒绝 `session-live`） |
| A-18 | session-be63b007…「路线图第七行高优问题」 | 保留（宿主拒绝 `session-live`） |
| A-19 | session-dcc15905…「数据恢复占位会话」 | 已回收 |
| A-20 | session-a38e5d8b…「数据恢复占位会话」（W2 目录） | 保留（宿主拒绝 `session-live`；工作树未动） |

### 逐对象结果（stash / 空壳）

| ID | 对象 | 结果 |
|---|---|---|
| A-21 | stash@{0} 394dd9cc…（1 文件，可还原） | 已回收（`stash drop` rc=0） |
| A-22 | stash@{1} f04c0719…（14 文件，不可还原） | 已回收（`stash drop` rc=0；丢失清单见候选表） |
| B-13 | D:/code/andops/.agents/worktrees/redefine-product-theme（空壳） | 失败（被其他进程占用；F-84，下轮重试） |

### 执行偏差（留痕）

| 偏差 | 说明 | 影响 |
|---|---|---|
| 首轮 STOP | 首轮脚本以本地 master `4d9d95ce` 作合并判据，该提交未在目标机对象库 → `merge-base` 不可判，19 棵工作树全部 STOP（fail-closed，零写动作）；两条未合并分支在此轮已按甲档授权删除 | 无内容损失；次轮改判据后重跑 |
| 合并判据改用 bare `origin/master` | 目标机 bare `master` 停在 c92f5453 且被部署基准工作树 checkout，无法 fetch 快进；改用 bare `origin/master`（f54fd7c9，含全部尖端）作合并判据 | 判据仍为 master 线；[禁止] 改部署基准 |
| `update-ref -d` 代替 `branch -d` | 同上原因使 `branch -d` 的「合并到 HEAD」检查假拒；逐条 `merge-base` 复核通过后以 `update-ref -d` 删除已合并孤儿 ref | 通道偏差留痕；未使用 `-D` 删除任何已合并对象 |
| 追加 19 条 ref | 工作树回收后其分支 ref 成为无承载孤儿（治理报告当时未列）；经用户追加授权后删除 | 候选补充授权，SHA 全量留痕 |

### 保留 / 停

| 对象 | 原因 |
|---|---|
| B-13 本机空壳目录 | 删除未生效（进程占用，F-84）；保留报告，下轮复验 |
| A-16 / A-17 / A-18 / A-20 会话 | 宿主拒绝 `session-live`（仍加载在宿主内存）；等卸载后重试，`blocked-host` |
| /root/.andops/worktrees/andops/master | 部署基准，红线禁碰（治理报告归类误判） |
| converge-dev-notes-strata、master-t2-20261115-001218、-103758 | 3 棵 detached 工作树不在治理报告候选面（盘点缺口），未处置 |
| /root/.andops/worktrees/andops/dev-notes、feature/ | `dev-notes/` 为非 git 残留目录（含 `governance/` 子目录）；`feature/` 为 detached 树 `converge-dev-notes-strata` 的父目录（删除后仅余该树）；两者均非工作树根 |

## 图例

- 短把手：M = D:/code/andops（master worktree）；W1 = .agents/worktrees/dsh-bf4c3105-6c56；W2 = .agents/worktrees/dsh-c51d59cd-9b35
- 候选 ID：B-* = 乙档批量对象；A-* = 甲档逐对象；L-* = 丢失清单附表
