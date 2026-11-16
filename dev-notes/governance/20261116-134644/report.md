# worktree 受控废弃报告 20261116-134644

- 时间：2026-11-16 13:46:44（候选快照；删除与结果见「授权与丢弃结果」）
- 应用：未解析出 40 位 projectID（`project_id_source=dsh`）
- 执行入口：`D:/code/andops`（master worktree）
- 数据面：dsh（`session_source=dsh` / `worktree_source=git` / `idle_source=file-mtime`）+ 目标机 101 只读复核
- 候选来源：`and-env-tidy` 治理报告 [`dev-notes/governance/20261116-134119/report.md`](../20261116-134119/report.md) 的三个稳定小节（`## 候选对象（未合并）` / `## 已合并载体残留（无主）` / `## 派生残留（无主）`）
- 受众面：人读面 = 要点 / 候选归纳 / 授权结果 / 保留；交接面 = 稳定小节（候选对象 / 派生残留 / 已合并载体残留）；机器读面 = 无
- 操作档（profile）：apply
- 废弃标准版本：1.6（`skills/and-feature-discard/references/discard-standards.md`）

## 要点（先看这里）

- 候选：甲档**空集**｜乙档 **28 对象**（本地 3 棵工作树 + 3 条分支 + 目标机 22 棵）｜丙档**空集**
- 预判：**可回收 2**（B1 工作树 + B2 分支）｜**不应删 26**（附因：未跟踪件不可由 git 还原，`worktree remove` 必被拒且乙档 [禁止] `--force`）
- 本轮新增证据：目标机 22 棵逐件 blob 复核 —— **14 棵全部未跟踪件可由 git 还原**（内容已在 master 历史可达）、8 棵含 1–12 件不可还原件（清单见下）；但两者均因 `worktree remove` 拒绝而未进入可删面
- 授权与结果：B1 + B2 **一次批量授权** → **已回收 2**（工作树 + 本地分支）｜不应删 26（未授权 / 附因）｜失败 0
- 需你处理：其余 26 个对象（2 棵本地工作树 + 2 条本地分支 + 22 棵目标机工作树）的清理通道缺口归台账 **F-38**；下一轮 tidy / discard 复验后可再议

## 废弃候选（逐个归纳 + 丢失清单）

### 候选对象（未合并）· 甲档

> **契约小节**：甲档 = 未合并 master 对象，[必须] 逐对象确认。

| 编号 | 对象 | 类型 | 尖端 SHA |
|------|------|------|----------|
| 无（空集） | - | - | 治理报告 `## 候选对象（未合并）` 记「本地 4 条非 master 分支、目标机 22 个工作树尖端均已并入 master」 |

### 已合并载体残留（无主）· 乙档

> **契约小节**：乙档 = 已合并 git 载体，**无损档**（提交已在 master，SHA 是索引）——批量清单 + **一次**授权；执行前逐条复验 `merge-base --is-ancestor`，漂移即摘出该条、不中止整批。

| 编号 | 对象 | 类型 | 尖端 SHA | 未跟踪（可由 git 还原 / 总） | 预判 |
|------|------|------|----------|------------------------------|------|
| B1 | W2 `.agents/worktrees/dsh-7d6abda0-796d` | local-worktree | `7f94ff98133ee447ca2d1841ac76b64460149d63` | 0 / 0 | **可回收**（干净、已并入） |
| B2 | `dsh-7d6abda0-796d` | local-branch | `7f94ff98133ee447ca2d1841ac76b64460149d63` | - | **可回收**（B1 移除后；无 upstream） |
| B3 | W1 `.agents/worktrees/dsh-712307ae-1487` | local-worktree | `f0a24373fdb32b96b190d583db98f097ae4682b0` | 18 / 19 | **不应删**：`suites.log` 不在任何 ref 可达对象内 |
| B4 | `feature/machine-pinning-guard` | local-branch | `f0a24373fdb32b96b190d583db98f097ae4682b0` | - | **不应删**：仍被 B3 checkout；另配过期 upstream |
| B5 | W3 `.agents/worktrees/dsh-bf4c3105-6c56` | local-worktree | `34f9061c6aca9c4df7217ba3fa53c6b598ddc9f5` | 3 / 4 | **不应删**：`tasks.md` 的 blob 不在 ref 可达集 |
| B6 | `dsh-bf4c3105-6c56` | local-branch | `34f9061c6aca9c4df7217ba3fa53c6b598ddc9f5` | - | **不应删**：仍被 B5 checkout |
| B7 | 目标机 `feature/add-capability-unit-selection` | target-worktree | `5259e655e4de9afbd26fc140467b1b6027eee864` | 13 / 13 | 不应删（`worktree remove` 拒，且 [禁止] `--force`） |
| B8 | 目标机 `feature/add-concept-docs-norm` | target-worktree | `983bad991bf5ddcb528db712cf3ec1b9981d05f4` | 13 / 13 | 同上 |
| B9 | 目标机 `feature/add-g3-reverify-guidance` | target-worktree | `2702ed0f7d8d688b086aad4782c8d7efc170c85e` | 13 / 13 | 同上 |
| B10 | 目标机 `feature/add-prose-style-norm` | target-worktree | `1998bd02c721fa1758ef22fe64e8c6e0f16b0d89` | 13 / 13 | 同上 |
| B11 | 目标机 `feature/add-runner-go-image` | target-worktree | `9fcff4817c699d8c381ff456e8b8fa0aa680ad70` | 7 / 8 | 不应删（另 1 件 run 证据不可达） |
| B12 | 目标机 `feature/audit-qualify-admit-materials` | target-worktree | `0e9ccffd05fb95e4268c07124ff5914743563ada` | 2 / 3 | 同上（1 件） |
| B13 | 目标机 `feature/converge-dev-notes-strata`（detached） | target-worktree | `a9b2952b78efa5b627f8f757320dc80b41b21052` | 31 / 31 | 不应删（游离纯残留，但未跟踪件致 git 拒） |
| B14 | 目标机 `feature/define-andops-2x` | target-worktree | `8c90e024138fafb99ba425cb5a65d0d9835187a5` | 15 / 15 | 不应删（同上） |
| B15 | 目标机 `feature/define-audience-faces-converge-templates` | target-worktree | `a07af17a3e7dae366de741ffb1ea02da1d981978` | 19 / 19 | 不应删（同上） |
| B16 | 目标机 `feature/enforce-branch-change-binding` | target-worktree | `279b7cf2083dbc5aa7ee2b798f9c403ecfb4d419` | 13 / 13 | 不应删（同上） |
| B17 | 目标机 `feature/fix-ev-root-clobber-in-verb-test` | target-worktree | `6965ddae7c467a66747861fbb6c285147fef42d9` | 4 / 6 | 不应删（另 2 件不可达） |
| B18 | 目标机 `feature/fix-integration-evidence-integrity` | target-worktree | `b510faf8f013ef054925350110128ff87d83f81f` | 27 / 29 | 不应删（另 2 件） |
| B19 | 目标机 `feature/fix-residue-and-merge-form` | target-worktree | `ab3b79e45fc4659e39125b096f34e7927d2452d2` | 19 / 19 | 不应删（git 拒） |
| B20 | 目标机 `feature/fix-test-contract-audit-findings` | target-worktree | `dc254a9bb3fbae10fd864806890665c52cb3e655` | 8 / 11 | 不应删（另 3 件） |
| B21 | 目标机 `feature/issue-ledger-redesign` | target-worktree | `97e6f5921bae9bd643e61acb2ef929370bf7127e` | 8 / 8 | 不应删（git 拒） |
| B22 | 目标机 `feature/machine-pinning-guard` | target-worktree | `44918771e526e921cda07ef30cfd7b433bf19698` | 19 / 31 | 不应删（另 12 件） |
| B23 | 目标机 `feature/rebind-andops-machine-101-temp` | target-worktree | `d51a36cf741fbcaf1fdb673af4480983e6a99a04` | 28 / 32 | 不应删（另 4 件） |
| B24 | 目标机 `feature/restore-executor-quota-and-dash-idle-semantics` | target-worktree | `9d5b60729d201bf3894bb5c268dfb1e075974f41` | 10 / 13 | 不应删（另 3 件） |
| B25 | 目标机 `feature/retire-fallback-evidence-face` | target-worktree | `6e8043c6db1dc177c05b7ff925b336f91b9c925b` | 24 / 24 | 不应删（git 拒） |
| B26 | 目标机 `issue-ledger-redesign` | target-worktree | `2cea432577da4af3c8a17262ae477b1116b600a5` | 13 / 13 | 不应删（git 拒） |
| B27 | 目标机 `master-t2-20261115-001218`（detached） | target-worktree | `0f1d60b43b5a5e1201e308a515007ae412023793` | 22 / 22 | 不应删（git 拒） |
| B28 | 目标机 `master-t2-20261115-103758`（detached） | target-worktree | `6305e1937c8a548f9f812ba396e6f04d1bd654c6` | 22 / 22 | 不应删（git 拒） |

**B1 归纳（W2，唯一干净且可回收的本地现场）**

- **主要内容**：分支 `dsh-7d6abda0-796d`，尖端 `7f94ff98`（2026-11-15，`docs(backlog): 登记 D-07 会话归档义务定位与工作树回收解耦`）；领先 master 0 / 落后 14；工作区干净、无未跟踪；关联会话（目录名内嵌 `7d6abda0`）在 `~/.dsh/sessions/--D-code-andops--/` 与 `archivedSessionIds` 中均不存在（会话记录已无，非 F-52 折叠失真）。
- **是否已被 master 取代**：**是** —— 尖端 `merge-base --is-ancestor` 成立，全部提交已在 master；该现场无在飞 change。
- **丢失清单**：未入 master 的提交 **0**；未跟踪文件 **0**；仅本地存在 = 工作树注册与目录 + 分支名 `dsh-7d6abda0-796d`；远端 ref **无**；分支派生 **无**（目标机无同名工作树、无 ns / 镜像 tag）。

**B3 / B5 归纳（W1 / W3，含不可还原未跟踪件）**

- **B3 主要内容**：分支 `feature/machine-pinning-guard`，尖端 `f0a24373`（2026-11-14，`docs(qualify): 合并 master 后重验证据与报告更新`）；领先 0 / 落后 84；未跟踪 19 件集中在写坏的目录名 `D<U+F03A>codeandopsdev-notesgovernance20261114-092523 2/`（一次治理跑批的证据副本）。
  - **丢失清单**：未入 master 提交 0；未跟踪 19 件中 **18 件**与 master `dev-notes/governance/20261114-092523/evidence/` 同内容 blob 同值（可由 git 还原）；**1 件不可还原** = `runs/20261114-093112-3c1fbfe/systest/andops/suites.log`（`8e081569b7…`，被 `*.log` 忽略、不在任何 ref 可达对象内）；远端 ref 无；分支派生 = 目标机 `feature/machine-pinning-guard` 工作树（B22，尖端不同 `44918771`）。
- **B5 主要内容**：分支 `dsh-bf4c3105-6c56`，尖端 `34f9061c`（2026-11-12，`docs(openspec): 立项 wire-priority-contract-consumers`）；领先 0 / 落后 212；未跟踪 4 件 = `openspec/changes/fix-contract-test-ns-leak/` 的 `.openspec.yaml` / `design.md` / `proposal.md` / `tasks.md`。
  - **丢失清单**：未入 master 提交 0；未跟踪 4 件中 **3 件**与 master 归档 `openspec/changes/archive/2026-11-13-fix-contract-test-ns-leak/` 同内容 blob 同值；**1 件不可还原** = `tasks.md`（勾选态 / BOM 差异）；远端 ref 无；分支派生 = 无。
- **判据结论**：两条均**不满足** `../../skills/_shared/references/safety-redlines.md` §三 三条判据（① 无未跟踪文件）→ 保留 + 记原因；乙档 [禁止] `--force`。

**B7–B28 归纳（目标机 22 棵，整体）**

- **主要内容**：19 条 `feature/*`（其中 `converge-dev-notes-strata` 为 detached）+ `issue-ledger-redesign` + 2 个 `master-t2-*`（detached，admit 集成验证一次性工作树）；尖端提交日期 2026-11-02 – 2026-11-15，主题见 `.dsh` 侧迭代记录（例：`feature/define-andops-2x` 尖端 `docs(iteration): 迭代页脚分支与 R 互引`；`master-t2-*` 尖端为 admit 报告骨架）。
- **是否已被 master 取代**：**是** —— 22 个尖端逐个 `merge-base --is-ancestor <尖端> master` 成立（本轮实读复核）。
- **丢失清单**：未入 master 提交 **0**；远端 ref **无**（`git ls-remote --heads origin` 仅 `refs/heads/master`）；ns / 镜像 tag **空集**（丙档）；未跟踪件共 371 件，其中 **359 件可由 git 还原**（blob 在任一 ref 可达对象内），**12 件不可还原**，逐棵分布：
  - B11 `add-runner-go-image`（1）：`dev-notes/test-reports/add-runner-go-image/runs/20261106-093436-bb7f7a4/checks/shell-syntax/shell-syntax.json`
  - B12 `audit-qualify-admit-materials`（1）：`dev-notes/test-reports/audit-qualify-admit-materials/runs/20261106-090658-4ea2e90/checks/shell-syntax/shell-syntax.json`
  - B17 `fix-ev-root-clobber-in-verb-test`（2）：`runs/20261113-230708-d82b8a5/systest/andops/suites.rc`、`runs/20261113-230709-d82b8a5/checks/shell-syntax/shell-syntax.json`
  - B18 `fix-integration-evidence-integrity`（2）：`runs/20261113-215317-dc0536f/checks/shell-syntax/shell-syntax.json`、`runs/20261113-224543-dc0536f/systest/andops/suites.rc`
  - B20 `fix-test-contract-audit-findings`（3）：`runs/20261102-204200-87a2d5b/unit/andops/junit.xml`、`runs/20261102-204216-87a2d5b/unit/cli/junit.xml`、`runs/20261102-204324-87a2d5b/systest/andops/junit.xml`
  - B22 `machine-pinning-guard`（12）：`runs/20261113-212958…` / `213705…` / `213708…` / `213728…` / `213859…` / `20261114-091225…` / `091613…` / `091756…` / `091805…` / `091813…` / `091940…` 下的 `junit.xml` / `summary.json` / `suites.rc` / `shell-syntax.json`
  - B23 `rebind-andops-machine-101-temp`（4）：`runs/20261108-204512-26227f9/unit/{andops,cli}/junit.xml` 与 `summary.json`
  - B24 `restore-executor-quota-and-dash-idle-semantics`（3）：`runs/20261108-021925-a91d851/unit/{andops,cli}/junit.xml`、`runs/20261108-022200-a91d851/checks/shell-syntax/shell-syntax.json`
- **判据结论**：22 棵**全部**含未跟踪件 → `git worktree remove` 必被拒，乙档 [禁止] `--force`、目标机非 git 文件 [禁止] skill 操作 → **不应删（附因）**；即使 14 棵（B7/B8/B9/B10/B13/B14/B15/B16/B19/B21/B25/B26/B27/B28）内容全部可还原，也无合法删除通道 —— 与台账 **F-38** 同源。

### 派生残留（无主）· 丙档

> **契约小节**：丙档 = 已合并对象的派生残留（ns / 镜像 tag），仅经标准入口 `recycle --ns --branch` 回收。

| 对象 | 归属分支 | 判定依据 | 丢失清单摘要 |
|------|----------|----------|--------------|
| 空集 | - | 治理报告 `## 派生残留（无主）` 记「已观测、空集」：8 个 ns 中无 `andops` 前缀、无 `*-ns-owner` 归属标注；`mynewapi-master` 属他项目 | - |

- 丙档候选为**空集** → 无需授权、无需入口调用（不阻断甲 / 乙档流程）。

## 授权与丢弃结果

### 授权记录

| 档 | 对象 | 授权方式 | 理由 |
|----|------|----------|------|
| 乙档 | B1 + B2 | **一次批量授权**（批量清单 + 全量尖端 SHA） | 无损档：尖端已并入 master、工作区干净、无远端 ref |
| — | B3–B28（26 对象） | **未授权** | 预判「不应删」，未进入候选选择 |

### 丢弃结果（四态账）

| 对象 | 类型 | 尖端 SHA | 结果 | 说明 |
|------|------|----------|------|------|
| B1 W2 `.agents/worktrees/dsh-7d6abda0-796d` | local-worktree | `7f94ff98133ee447ca2d1841ac76b64460149d63` | **已回收** | `git worktree remove` 退出 0；目录已不存在 |
| B2 `dsh-7d6abda0-796d` | local-branch | `7f94ff98133ee447ca2d1841ac76b64460149d63` | **已回收** | 无 upstream（无需 `--unset-upstream`）→ `git branch -d` 退出 0（`Deleted branch dsh-7d6abda0-796d (was 7f94ff98)`） |
| B3 W1 + B4 分支 | local-worktree / local-branch | `f0a24373fdb32b96b190d583db98f097ae4682b0` | 不应删（附因） | 19 件未跟踪中 `suites.log` 不在 ref 可达对象内 → 不满足「可由 git 还原」；`worktree remove` 必拒，乙档 [禁止] `--force` |
| B5 W3 + B6 分支 | local-worktree / local-branch | `34f9061c6aca9c4df7217ba3fa53c6b598ddc9f5` | 不应删（附因） | `tasks.md` 的 blob 不在 ref 可达集 → 同上 |
| B7–B28 目标机 22 棵 | target-worktree | 见候选表逐条 SHA | 不应删（附因） | 全部含未跟踪件（371 件中 12 件不可还原）；`worktree remove` 必拒、目标机非 git 文件 skill 不得操作 → 根因 F-38 |
| 丙档 ns / 镜像 tag | - | - | not_applicable | 候选空集（无 `andops` 前缀 ns、无归属标注、无应用镜像） |

- **计数**：已回收 **2**（1 worktree + 1 branch）｜不应删 **26**（2 worktree + 2 branch + 22 target-worktree）｜失败 **0**｜not_applicable **1 类**（丙档空集）。
- **远端删除**：**无**（本轮候选均无远端 ref；`git ls-remote --heads origin` 仅 `refs/heads/master`）→ 未触发「远端单独确认」环节。

### 删除终态核查（四项）

| 对象 | git 注册 | 目录内容 | 目录节点 | 宿主记录 | 终态 |
|------|---------|----------|----------|----------|------|
| B1 工作树 | 已移除（`git worktree list` 无该项；`git worktree prune --dry-run` 输出为空） | 已清除 | 已不存在（`Test-Path=False`） | N/A（dsh 无注册表） | **已收敛** |
| B2 分支 | ref 已移除（`git branch --list` 计数 0） | - | - | N/A | **已收敛** |

### 复验记录（删前实时读，2026-11-16 14:09）

| 对象 | 复验项 | 实测 | 与报告一致 |
|------|--------|------|------------|
| B1 | 目录存在 / 分支名 / HEAD 尖端 / 工作区 | `True` / `dsh-7d6abda0-796d` / `7f94ff98…` / 脏 0、忽略件 0 | 是 |
| B1 | `merge-base --is-ancestor 7f94ff98 master` | 退出 0 | 是 |
| B2 | 分支存在 / 尖端 / upstream | 存在（`+` 被 checkout）/ `7f94ff98…` / 空 | 是 |

## 保留 / 停

| 对象 | 原因 | 去向 |
|------|------|------|
| B3 / B4（W1 + `feature/machine-pinning-guard`） | 未跟踪件不满足「可由 git 还原」三条判据（`suites.log` 不可达） | 保留；根因 F-38；下一轮复验 |
| B5 / B6（W3 + `dsh-bf4c3105-6c56`） | 同上（`tasks.md` 不可达） | 保留；F-38 |
| B7–B28（目标机 22 棵） | 全部含未跟踪件 → `worktree remove` 必拒；乙档 [禁止] `--force`、目标机非 git 文件 skill 不得操作 | 保留；F-38（入口侧清理通道） |
| W4 `feature/closeout-refactor` | 不在本轮候选（在飞迭代 + 17 处未提交新工作） | 归 `and-feature-qualify` 固化 |
| 目标机 `master` worktree、bare 仓 | 部署基准 | 不处置 |
| 目标机 ns `mynewapi-master` | 他项目对象、无本项目归属标注 | 保守保留 |

## 异常

| 停止点 | 原因 |
|--------|------|
| 无 | 授权对象两个均一次成功；未触发停止纪律（无复验不一致、无 git 拒绝、无远端环节） |

## 口径与记因

- **门禁**：执行入口 = `D:/code/andops` 且 `git branch --show-current` = `master`；候选来源存在（治理报告 20261116-134119）→ 通过。
- **候选取用**：严格按三个稳定小节取候选（甲档空集 / 乙档 28 / 丙档空集），[禁止] 按散文节名取；报告 = 菜单非通行证。
- **乙档预判依据（逐件 blob 复核，本轮新增）**：对目标机 22 棵的 371 件未跟踪文件在目标机侧 `git hash-object` 取 blob、与本仓 `git rev-list --objects --all` 的可达对象集比对 —— 359 件命中（内容可由 git 还原）、12 件未命中（逐件清单见上）。
- **本地未跟踪复核**：B3 19 件（18 命中 master 证据同路径 blob、`suites.log` 未命中）；B5 4 件（3 命中 master 归档同路径 blob、`tasks.md` 未命中）。
- **分支台账**：本地 4 条非 master 分支（`dsh-7d6abda0-796d` / `dsh-bf4c3105-6c56` / `feature/closeout-refactor` / `feature/machine-pinning-guard`）`merge-base --is-ancestor` 全部成立；`feature/machine-pinning-guard` 的 `%(upstream)` 指向已消失的 `refs/remotes/origin/feature/machine-pinning-guard`（删除时需先 `--unset-upstream`）。
- **远端**：`git ls-remote --heads origin` 仅 `refs/heads/master` → 远端删除候选空集，不触发「远端单独确认」环节。
- **当前会话排除**：当前会话落点 = `D:/code/andops`（会话 `0166fc5e`），不在任何候选内。
- **只读边界（授权前）**：本总览节落盘前对候选对象**零写操作**；目标机仅只读（`git worktree list` / `git ls-files` / `git hash-object`）。
- **执行顺序（授权后）**：本地工作树 B1 → 逐对象复验（目录 / 分支名 / 尖端 / 脏否 / 并入判定）→ `git worktree remove`（退出 0）→ 本地分支 B2（无 upstream，`git branch -d` 退出 0）→ 终态四项核查。远端无 ref，未触发远端环节。
- **禁止项遵守**：全程未使用 `-D` / `--force` / `worktree remove --force`；未触碰 B3–B28 的任何未跟踪件；未对目标机 / 集群发起任何写动作。
- **与 F-38 的关系**：B3–B28 的保留原因（已合并工作树含未跟踪件使 `worktree remove` 被拒、目标机侧无合法清理通道）与台账 F-38 同源，未重复登记；本轮补充的「14 棵内容全可还原 / 8 棵含不可还原件」逐棵证据可作为 F-38 收敛的输入。
- **产物提交记账**：本报告以显式路径提交并推送（[禁止] `git add -A`）；master 上 `norms/business/.andops-norms.json`（F-49 生成物）不属本轮产物、不纳入提交。

**最后更新**：2026-11-16
**版本**：0.1
