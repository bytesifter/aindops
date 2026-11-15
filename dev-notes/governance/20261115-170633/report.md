# worktree 受控废弃报告 20261115-170633

- 时间：2026-11-15 17:06:33
- 应用：未解析出 40 位 projectID（`project_id_source=dsh`）
- 执行入口：`D:/code/andops`（master worktree）
- 数据面：dsh（`session_source=dsh` / `worktree_source=git` / `idle_source=file-mtime`）
- 候选来源：`and-env-tidy` 治理报告 [`dev-notes/governance/20261115-164949/report.md`](../20261115-164949/report.md)（``## 候选对象（未合并）`` / ``## 已合并载体残留（无主）`` / ``## 派生残留（无主）` 三个稳定小节）+ 分支台账实读复核
- 受众面：人读面 = 要点/候选归纳/授权结果/保留；交接面 = 稳定小节（候选对象 / 派生残留 / 已合并载体残留）；机器读面 = 无
- 操作档（profile）：apply
- 废弃标准版本：1.6

## 要点（先看这里）

- 候选：甲档 1 迭代（W2 未合并，**已被 master 取代**，含 2 个 git 载体）｜乙档 34 对象（本地 5 棵工作树 + 7 条分支 + 目标机 22 棵）｜丙档空集
- 授权：乙档 B1–B9（批量一次授权）+ 甲档 A1（逐对象授权）；未选中的目标机 22 棵与 W5 一律保留
- 结果：**已回收 9 个 git 载体**（4 棵本地工作树 + 5 条本地分支）｜不应删 27（附因）｜失败 1（空壳目录被进程占用）
- 需你处理：目标机 22 棵与本地 B8/B9 因「未跟踪文件不可由 git 还原」保留，根因归账 **F-38**（入口侧清理通道）

## 废弃候选（逐个归纳 + 丢失清单）

### 候选对象（未合并）· 甲档

> **契约小节**：甲档 = 未合并 master 对象，[必须] 逐对象授权。

| 编号 | 对象 | 类型 | 尖端 SHA |
|------|------|------|----------|
| A1 | W2 `.agents/worktrees/add-session-archive-handoff` + `feature/add-session-archive-handoff` | worktree + local-branch | `bb680ccb4517f6da6f4d96f02aec9fef62f5c992` |

**A1 归纳**

- **主要内容**：`feat(skill): add session archive handoff baseline`（2026-11-15 13:57:21，领先 master 1 个提交），28 文件 525 增 / 31 删；核心是**三 owner 版本**的会话归档交接机制（A/B/C 之前的设计）：`.dsh/skills` 与 `skills/` 双份镜像修改（`inventory-contract` / `reclaim-contract` / `governance-report` / `integration-report` / `and-env-tidy` / `and-feature-admit` / `and-feature-discard`）+ 新增 `test_session_archive_handoff.py`（80 行）+ 4 篇 `openspec/changes/add-session-archive-handoff/` 文档；change 任务 13/13 完成。
- **是否已被 master 取代**：**是**。已归档 change `2026-11-15-unify-lifecycle-object-list` 的 tasks 7.1 明文「W1 `add-session-archive-handoff` 标 `superseded`：不合并三 owner 版本；移植 session 机制（`archivedSessionIds` / `blocked-host` / 本地工作树前置 / session 测试）到 A/B/C」（`openspec/changes/archive/2026-11-15-unify-lifecycle-object-list/tasks.md:46`）。实读核验：master 已含 `_shared/references/lifecycle-object-contract.md` 的 `handoff` / `archive-session` 动作与 `pending-archive` / `blocked-host` 状态、`inventory-contract.md` 的 `archivedSessionIds` 登记行，且有等价测试覆盖（`master:skills/_shared/tests/test_check_lifecycle_object_list.py`、`master:skills/_shared/tests/test_dsh_sessions.py` 均含 `archivedSessionIds`）。
- **丢失清单（删除会丢什么）**：
  - 未入 master 的提交 **1 个**：`bb680ccb`（`feat(skill): add session archive handoff baseline`）。
  - 未跟踪文件：**无**（工作区干净）。
  - 仅本地存在的对象：本地分支 `feature/add-session-archive-handoff`；**无远端 ref**（未推送，`origin` 上无同名分支）。
  - 分支派生：**无**（无目标机工作树、无 ns、无镜像 tag）。
  - 内容性损失：被取代的**三 owner 版本**文档改动 + `test_session_archive_handoff.py`（该测试件在 master 不存在；其覆盖点已由 master 的 A/B/C 测试件覆盖）。

### 已合并载体残留（无主）· 乙档

> **契约小节**：乙档 = 已合并 git 载体，**无损档**（提交已在 master，SHA 是索引）——批量清单 + **一次**授权；执行前逐条复验 `merge-base --is-ancestor`，漂移即摘出该条。

| 编号 | 对象 | 类型 | 尖端 SHA | 预判 |
|------|------|------|----------|------|
| B1 | W1 `.agents/worktrees/add-dsh-state-reader` | local-worktree | `9b2efebe4669ad34172a1a88d5b107705db23a10` | 可回收（干净、无未跟踪，可由 git 还原） |
| B2 | W6 `.agents/worktrees/retire-fallback-evidence-face` | local-worktree | `29302f48058eb13227f2a66d2ee629e64e7063d6` | 可回收（同上） |
| B3 | W7 `.agents/worktrees/unify-lifecycle-object-list` | local-worktree | `6d7e69db7a74f4119300254d42b6e36e3d8ae910` | 可回收（同上） |
| B4 | `feature/add-dsh-state-reader` | local-branch | `9b2efebe4669ad34172a1a88d5b107705db23a10` | 可回收（需先摘过期 upstream 误拒） |
| B5 | `feature/retire-fallback-evidence-face` | local-branch | `29302f48058eb13227f2a66d2ee629e64e7063d6` | 可回收（同上） |
| B6 | `feature/unify-lifecycle-object-list` | local-branch | `6d7e69db7a74f4119300254d42b6e36e3d8ae910` | 可回收（同上） |
| B7 | `dsh-c51d59cd-9b35` | local-branch | `a99951fa16fc5c75ee229b98f4d804037143215c` | 可回收（孤立分支、无工作树承载、无 upstream） |
| B8 | W3 `.agents/worktrees/dsh-712307ae-1487` | local-worktree | `f0a24373fdb32b96b190d583db98f097ae4682b0` | **不应删**：18 处未跟踪（L2.5 定谳为过期副本，但 `worktree remove` 仍会拒、[禁止] `--force`） |
| B9 | W4 `.agents/worktrees/dsh-bf4c3105-6c56` | local-worktree | `34f9061c6aca9c4df7217ba3fa53c6b598ddc9f5` | **不应删**：4 处未跟踪（同上） |
| B10 | `feature/machine-pinning-guard` | local-branch | `f0a24373fdb32b96b190d583db98f097ae4682b0` | **不应删**：仍被 B8 checkout（该工作树未收敛） |
| B11 | `dsh-bf4c3105-6c56` | local-branch | `34f9061c6aca9c4df7217ba3fa53c6b598ddc9f5` | **不应删**：仍被 B9 checkout |
| B12 | `feature/closeout-refactor` | local-branch | `cea6a2a08ef72a7691dd6667a4f55fd16bb3e2d8` | **不应删**：仍被 W5 checkout，且该现场有 17 处未提交新工作（归 `and-feature-qualify`） |
| B13–B34 | 目标机 22 棵工作树（19 个 `feature/*` + `issue-ledger-redesign` + 2 个 `master-t2-*`） | target-worktree | 见下表 | **不应删**：全部含 3–32 处未跟踪文件，`worktree remove` 必被拒且 [禁止] `--force`（根因 F-38） |

**乙档丢失清单（整体）**

- 未入 master 的提交：**无**（全部尖端 `merge-base --is-ancestor <尖端> master` 成立；复验记录见「口径与记因」）。
- 未跟踪文件：B1–B7 **无**；B8/B9/B13–B34 有（故列「不应删」）。
- 仅本地存在的对象：B4–B7 的本地分支名 + B1–B3 的 worktree 注册与目录。
- 远端分支 ref：**无**（gitee 仅 `refs/heads/master`；B4–B6 配的 `refs/remotes/origin/feature/*` 为**过期本地追踪 ref**，远端已无对应 ref）。
- 分支派生：目标机工作树 22 棵（B13–B34，预判保留）；ns / 镜像 tag **空集**（丙档）。

**目标机 22 棵尖端 SHA（B13–B34）**

| # | 目标机工作树 | 尖端 SHA | 未跟踪件数 | 预判 |
|---|---|---|---|---|
| B13 | `feature/add-capability-unit-selection` | `5259e655e4de9afbd26fc140467b1b6027eee864` | 13 | 不应删（未跟踪） |
| B14 | `feature/add-concept-docs-norm` | `983bad991bf5ddcb528db712cf3ec1b9981d05f4` | 13 | 不应删（未跟踪） |
| B15 | `feature/add-g3-reverify-guidance` | `2702ed0f7d8d688b086aad4782c8d7efc170c85e` | 13 | 不应删（未跟踪） |
| B16 | `feature/add-prose-style-norm` | `1998bd02c721fa1758ef22fe64e8c6e0f16b0d89` | 13 | 不应删（未跟踪） |
| B17 | `feature/add-runner-go-image` | `9fcff4817c699d8c381ff456e8b8fa0aa680ad70` | 8 | 不应删（未跟踪） |
| B18 | `feature/audit-qualify-admit-materials` | `0e9ccffd05fb95e4268c07124ff5914743563ada` | 3 | 不应删（未跟踪） |
| B19 | `feature/converge-dev-notes-strata`（detached） | `a9b2952b78efa5b627f8f757320dc80b41b21052` | 31 | 不应删（未跟踪） |
| B20 | `feature/define-andops-2x` | `8c90e024138fafb99ba425cb5a65d0d9835187a5` | 15 | 不应删（未跟踪） |
| B21 | `feature/define-audience-faces-converge-templates` | `a07af17a3e7dae366de741ffb1ea02da1d981978` | 19 | 不应删（未跟踪） |
| B22 | `feature/enforce-branch-change-binding` | `279b7cf2083dbc5aa7ee2b798f9c403ecfb4d419` | 13 | 不应删（未跟踪） |
| B23 | `feature/fix-ev-root-clobber-in-verb-test` | `6965ddae7c467a66747861fbb6c285147fef42d9` | 6 | 不应删（未跟踪） |
| B24 | `feature/fix-integration-evidence-integrity` | `b510faf8f013ef054925350110128ff87d83f81f` | 29 | 不应删（未跟踪） |
| B25 | `feature/fix-residue-and-merge-form` | `ab3b79e45fc4659e39125b096f34e7927d2452d2` | 19 | 不应删（未跟踪） |
| B26 | `feature/fix-test-contract-audit-findings` | `dc254a9bb3fbae10fd864806890665c52cb3e655` | 11 | 不应删（未跟踪） |
| B27 | `feature/issue-ledger-redesign` | `97e6f5921bae9bd643e61acb2ef929370bf7127e` | 8 | 不应删（未跟踪） |
| B28 | `feature/machine-pinning-guard` | `44918771e526e921cda07ef30cfd7b433bf19698` | 31 | 不应删（未跟踪） |
| B29 | `feature/rebind-andops-machine-101-temp` | `d51a36cf741fbcaf1fdb673af4480983e6a99a04` | 32 | 不应删（未跟踪） |
| B30 | `feature/restore-executor-quota-and-dash-idle-semantics` | `9d5b60729d201bf3894bb5c268dfb1e075974f41` | 13 | 不应删（未跟踪） |
| B31 | `feature/retire-fallback-evidence-face` | `6e8043c6db1dc177c05b7ff925b336f91b9c925b` | 24 | 不应删（未跟踪） |
| B32 | `issue-ledger-redesign` | `2cea432577da4af3c8a17262ae477b1116b600a5` | 13 | 不应删（未跟踪） |
| B33 | `master-t2-20261115-001218`（detached） | `0f1d60b43b5a5e1201e308a515007ae412023793` | 22 | 不应删（未跟踪） |
| B34 | `master-t2-20261115-103758`（detached） | `6305e1937c8a548f9f812ba396e6f04d1bd654c6` | 22 | 不应删（未跟踪） |

### 派生残留（无主）· 丙档

> **契约小节**：丙档 = 已合并对象的派生残留（ns / 镜像 tag），仅经标准入口 `recycle --ns --branch` 回收。

| 对象 | 归属分支 | 判定依据 | 丢失清单摘要 |
|------|----------|----------|--------------|
| 空集 | - | 治理报告 `## 派生残留（无主）` 记「已观测、空集」：8 个 ns 中无 `andops` 前缀、无 `*-ns-owner` 归属标注；`mynewapi-master` 属他项目 | - |

- 丙档候选为**空集** → 无需授权、无需入口调用（不阻断甲 / 乙档流程）。

## 动作结果（证据）

### 授权记录

| 档 | 对象 | 授权方式 | 理由（用户选择） |
|----|------|----------|------------------|
| 乙档 | B1–B7 | **一次批量授权**（批量清单 + 全量尖端 SHA） | 无损档：提交均已在 master |
| 乙档 | B8–B9（追加） | 一次批量授权，**附条件**：逐件复核未跟踪件与 master 同路径 blob 相等，不满足即保留 | 过期副本，预期可清 |
| 甲档 | A1 | **逐对象授权** | 三 owner 版本已被 master 的 A/B/C 取代（tasks 7.1 标 `superseded`） |
| — | 目标机 B13–B34、B12 | **未授权** | 用户未选中 |

### 丢弃结果（四态账）

| 对象 | 类型 | 尖端 SHA | 结果 | 说明 |
|------|------|----------|------|------|
| B1 `add-dsh-state-reader` | local-worktree | `9b2efebe4669ad34172a1a88d5b107705db23a10` | 已回收 | `git worktree remove` 退出 0；目录已不存在 |
| B2 `retire-fallback-evidence-face` | local-worktree | `29302f48058eb13227f2a66d2ee629e64e7063d6` | 已回收 | 同上 |
| B3 `unify-lifecycle-object-list` | local-worktree | `6d7e69db7a74f4119300254d42b6e36e3d8ae910` | 已回收（注册与内容） | `worktree remove` 因目录句柄占用返回 255，但**注册已移除**、内容已清；残留**空目录**另记「失败」（见下） |
| B4 `feature/add-dsh-state-reader` | local-branch | `9b2efebe4669ad34172a1a88d5b107705db23a10` | 已回收 | 先 `--unset-upstream` 摘过期误拒 → `branch -d` 成功 |
| B5 `feature/retire-fallback-evidence-face` | local-branch | `29302f48058eb13227f2a66d2ee629e64e7063d6` | 已回收 | 同上 |
| B6 `feature/unify-lifecycle-object-list` | local-branch | `6d7e69db7a74f4119300254d42b6e36e3d8ae910` | 已回收 | 同上 |
| B7 `dsh-c51d59cd-9b35` | local-branch | `a99951fa16fc5c75ee229b98f4d804037143215c` | 已回收 | 孤立分支，`branch -d` 成功（无 upstream） |
| A1 `add-session-archive-handoff` | local-worktree | `bb680ccb4517f6da6f4d96f02aec9fef62f5c992` | 已回收 | `worktree remove` 退出 0；目录已不存在 |
| A1 `feature/add-session-archive-handoff` | local-branch | `bb680ccb4517f6da6f4d96f02aec9fef62f5c992` | 已回收 | 未合并 → 经甲档授权 `branch -D`（唯一一处强制删除，[禁止] 用于已合并对象） |
| B8 `dsh-712307ae-1487` | local-worktree | `f0a24373fdb32b96b190d583db98f097ae4682b0` | **不应删**（附因） | 19 件未跟踪中 18 件与 master 同路径 blob 相等，但 `runs/20261114-093112-3c1fbfe/systest/andops/suites.log` **不在 master 树内**（仅存在于 master 盘上未跟踪副本，hash 相同）→ 不满足「可由 git 还原」，[禁止] `--force` |
| B9 `dsh-bf4c3105-6c56` | local-worktree | `34f9061c6aca9c4df7217ba3fa53c6b598ddc9f5` | **不应删**（附因） | 4 件未跟踪中 3 件与 master 归档同路径 blob 相等，`tasks.md` **不相等**（仅勾选态 + BOM 差异）→ 条件不满足，保留 |
| B10 `feature/machine-pinning-guard` | local-branch | `f0a24373fdb32b96b190d583db98f097ae4682b0` | **不应删**（附因） | 仍被 B8 checkout（该工作树保留） |
| B11 `dsh-bf4c3105-6c56` | local-branch | `34f9061c6aca9c4df7217ba3fa53c6b598ddc9f5` | **不应删**（附因） | 仍被 B9 checkout |
| B12 `feature/closeout-refactor` | local-branch | `cea6a2a08ef72a7691dd6667a4f55fd16bb3e2d8` | **不应删**（附因） | 未授权；且仍被 W5 checkout，该现场有 17 处未提交新工作（归 `and-feature-qualify`） |
| B13–B34 目标机 22 棵 | target-worktree | 见候选表逐条 SHA | **不应删**（附因） | 全部含 3–32 处未跟踪文件，`worktree remove` 必被拒且 [禁止] `--force`；根因 F-38 |
| 丙档 ns / 镜像 tag | - | - | not_applicable | 候选空集（无 `andops` 前缀 ns、无归属标注、无应用镜像） |

- **计数**：已回收 9（4 worktree + 5 branch）｜不应删 27（2 worktree + 4 branch + 22 target-worktree，另 B12 计入）｜失败 1（B3 空壳目录）｜not_applicable 1 类（丙档空集）。
- **远端删除**：**无**（B1–B12 均无远端 ref；`git ls-remote origin` 仅 `refs/heads/master`）→ 无需「远端单独确认」环节。

### 删除终态核查（四项）

| 对象 | git 注册 | 目录内容 | 目录节点 | 宿主记录 | 终态 |
|------|---------|----------|----------|----------|------|
| B1 | 已移除 | 已清除 | 已不存在 | N/A（dsh 无注册表） | 已收敛 |
| B2 | 已移除 | 已清除 | 已不存在 | N/A | 已收敛 |
| B3 | 已移除 | 已清除 | **仍存在（空目录，被其他进程占用）** | N/A | **空壳残留 → 删除失败，保留待下轮复验** |
| A1 | 已移除 | 已清除 | 已不存在 | N/A | 已收敛 |
| B4–B7、A1 分支 | ref 已移除 | - | - | N/A | 已收敛（`show-ref` 复核不存在） |

### 保留 / 停

| 对象 | 原因 | 去向 |
|------|------|------|
| B3 空壳目录 `.agents/worktrees/unify-lifecycle-object-list` | `Remove-Item` 两次报「目录被另一进程占用」；[禁止] 以强制手段绕过 | 下轮 discard / tidy 复验后清空壳（普通目录删除） |
| B8 / B9 工作树与其分支 B10 / B11 | 未跟踪件不满足「可由 git 还原」三条判据 | 保留；根因归 F-38（入口侧清理通道） |
| 目标机 22 棵（B13–B34） | 同上；全部 `worktree remove` 必被拒 | 保留；F-38 |
| W5 `feature/closeout-refactor` | 在飞迭代 + 17 处未提交新工作 | 归 `and-feature-qualify` 固化 |
| 目标机 `master` worktree、bare 仓 | 部署基准 | 不处置 |
| 目标机 ns `mynewapi-master` | 他项目对象、无本项目归属标注 | 保守保留 |

### 异常

| 停止点 | 原因 |
|--------|------|
| B3 空目录删除 | Windows 目录句柄被其他进程占用（两次重试均失败）；已记账，不阻断其余对象（停止纪律：单对象失败 → 记账 + 继续） |

## 口径与记因

- **门禁**：执行入口 = `D:/code/andops` 且 checkout 在 `master`（`git branch --show-current` = `master`）；候选来源存在（`and-env-tidy` 报告 20261115-164949）→ 门禁通过。
- **候选取用**：严格按三个稳定小节取候选（`## 候选对象（未合并）` / `## 已合并载体残留（无主）` / `## 派生残留（无主）`），[禁止] 按散文节名取；报告 = 菜单非通行证，删除决策待人工授权 + 逐对象复验。
- **甲档取代证据**：`openspec/changes/archive/2026-11-15-unify-lifecycle-object-list/tasks.md:46`（W1 标 `superseded`）+ master 实读（A/B/C 契约的 `handoff` / `archive-session` / `pending-archive` / `blocked-host`、`inventory-contract` 的 `archivedSessionIds`、等价测试件）→ 「为何可弃」依据成立。
- **乙档复验（删前实读，2026-11-15 17:05）**：`merge-base --is-ancestor` 对 B1–B12 全部退出 0（`feature/add-dsh-state-reader` 领先 0 / 落后 48、`feature/retire-fallback-evidence-face` 0 / 42、`feature/unify-lifecycle-object-list` 0 / 7、`dsh-c51d59cd-9b35` 0 / 29；其余见报告 20261115-164949 逐条）；B13–B34 于 16:56 逐个 `cat-file -e` + `merge-base --is-ancestor` 全部 `MERGED`。
- **远端追踪 ref**：本地 `git branch -r` 仅 `origin` / `origin/master`；B4–B6 的 `%(upstream)` 指向不存在的 `refs/remotes/origin/feature/*` → 按安全地板 §三 先 `--unset-upstream` 再去误因删除。
- **目标机可达性**：`ssh root@192.168.56.101` 正常（按机器声明面 `.dsh/machines/active`→`101`→`machines/101.env`）；目标机 `~/.andops/worktrees/andops/master` worktree 注册表可读。
- **当前会话排除**：当前会话落点 = `D:/code/andops`（会话 `b839f95e`），不在任何候选内；[禁止] 删除当前会话所在 worktree（本条无触发）。
- **只读边界到授权前**：本总览节落盘前对候选对象**零写操作**。
- **删前复验（2026-11-15 17:31 实时读）**：A1–B9 逐对象核对——目录存在、分支名、HEAD 尖端与报告一致；`merge-base --is-ancestor`：B1–B12 全部退出 0，A1 退出 1（未合并，符合甲档前提）；A1 工作区 `dirty=0`、远端无同名 ref；W2 会话 `97b44bbc` 仍存在（dsh 无删除能力，未动）。
- **B8 逐件 blob 复核（19 件）**：18 件与 `dev-notes/governance/20261114-092523/evidence/<同路径>` 的 master blob **hash 完全相等**；第 19 件 `suites.log` 的 master 树内无对应路径（`master=NONE`），仅 master 盘上存在同名未跟踪副本（`hash-object` = `8e081569b7…`，与本地件同值）→ 不满足「可由 git 还原」。
- **B9 逐件 blob 复核（4 件）**：`.openspec.yaml` / `design.md` / `proposal.md` 三件与 `openspec/changes/archive/2026-11-13-fix-contract-test-ns-leak/` 同路径 blob 相等；`tasks.md` 本地 hash 不在 master blob 集（仅勾选态 + BOM 差异）→ 条件不满足。
- **A1 取代证据复核**：`git diff --name-status master...A1` = 28 文件（14 修改 + 4 新增 openspec 文档 + 测试件 + 双份镜像）；`git cat-file -e master:skills/_shared/tests/test_session_archive_handoff.py` 失败（master 无该件），但覆盖点已由 master 的 `test_check_lifecycle_object_list.py` / `test_dsh_sessions.py` 承担。
- **执行顺序**：先本地工作树（B1/B2/B3/A1）→ 再本地分支（B4–B7：`--unset-upstream` 摘过期误拒 → `-d`；A1：甲档授权 `-D`）；远端无 ref，未触发远端删除环节。
- **禁止项遵守**：除 A1 分支（经甲档授权的未合并对象）外，全程未使用 `-D` / `--force` / `worktree remove --force`；未触碰 B8/B9 任何未跟踪件；未触碰目标机与集群（无集群写动作）。
- **与 F-38 的关系**：B8/B9 与目标机 22 棵的保留原因与台账 F-38（已合并工作树的未跟踪文件使 `worktree remove` 被拒、admit 无合法清理通道）同源，未重复登记；B3 空壳为 Windows 句柄占用的一次性失败，不构成机制缺陷。

**最后更新**：2026-11-15
**版本**：0.2
