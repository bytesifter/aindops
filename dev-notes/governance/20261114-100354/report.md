# 受控废弃报告 20261114-100354

- 时间：2026-11-14 10:03:54
- 应用：andops
- 执行入口：D:\code\andops（master worktree，tip `78579b61`）
- 受众面：人读面 = 要点 / 候选归纳 / 保留与停；交接面 = 稳定小节 `候选对象（未合并）` / `已合并载体残留（无主）` / `派生残留（无主）`；机器读面 = 无
- 操作档（profile）：apply
- 废弃标准版本：discard-standards.md 1.5
- 候选来源：`dev-notes/governance/20261114-095911/report.md`（and-env-tidy，`78579b61`）+ 盘点报告 `dev-notes/analysis/20261114-worktree-audit-pre-tidy/report.md`（`fab637bd`）
- status：complete
- subject：andops 受控废弃轮次 20261114-100354

## 要点（候选概览）

- 甲档（未合并）：2 个对象（retire 现场 + 其远端 ref），为在飞迭代，人授权**保留**。
- 乙档（已合并载体残留）：人授权本地 5 个干净工作树 + 7 个本地分支、远端 2 个分支；目标机 6 棵「仅已跟踪证据被改写」工作树亦获授权但被 git 拒绝（实含未跟踪证据），记「不应删」；W2 / W6 未授权，保留。
- 丙档（已合并派生残留）：2 个空载无主 ns，人授权并经入口回收完成。
- 结果合计：已回收 16 个对象（5 工作树 + 7 本地分支 + 2 远端分支 + 2 ns）；不应删 10 个（2 个本地工作树 + 其 2 个本地分支 + 6 棵目标机工作树）；保留 13 棵未授权目标机工作树与在飞 retire 现场。

## 候选对象（未合并）

> **契约小节**（来自盘点报告 / 治理报告同名节）：所有**未合并 master** 的对象。[禁止] 随人读层重排改名或改列语义。

| 对象 | 类型 | change | 未合并原因 |
|------|------|--------|-----------|
| W8 / feature/retire-fallback-evidence-face | worktree + branch | retire-fallback-evidence-face（1/18） | 待合并；迭代在飞 |
| origin/feature/retire-fallback-evidence-face | remote-branch | retire-fallback-evidence-face（1/18） | 待合并；远端为本地旧尖端（61526aa4） |

## 已合并载体残留（无主）

> **契约小节**（乙档候选来源）：已合并、主回收后仍残留的 git 载体。逐条带尖端 SHA。

| 对象 | 类型 | 尖端 SHA | 未收敛项 |
|------|------|----------|----------|
| W1 | local-worktree | 71b8e82a42c13c423fba815b1fa00c6d58e0d26e | 注册 / 目录 / 分支均在；干净 |
| W2 | local-worktree | f0a24373fdb32b96b190d583db98f097ae4682b0 | 注册 / 目录 / 分支均在；含未跟踪副本（过期副本，L2.5 定谳） |
| W3 | local-worktree | 34f9061c6aca9c4df7217ba3fa53c6b598ddc9f5 | 注册 / 目录 / 分支均在；干净 |
| W4 | local-worktree | ce82e525c481c3319a9a0f84cfa0e7e8edc6ee0d | 注册 / 目录 / 分支均在；干净 |
| W5 | local-worktree | 230dc6e03e0bd3828c9ce0902a548e32a808a039 | 注册 / 目录 / 分支均在；干净 |
| W6 | local-worktree | 34f9061c6aca9c4df7217ba3fa53c6b598ddc9f5 | 注册 / 目录 / 分支均在；含未跟踪副本（过期副本，L2.5 定谳） |
| W7 | local-worktree | 52061ead8a60d33051c080b3a5749fc88c5308c1 | 注册 / 目录 / 分支均在；干净 |
| dsh-050fd9e7-eeda | local-branch | 7041f41796120a16917943c9e8e494d63cce7ac8 | 分支在（无工作树） |
| dsh-34f12d95-eb37 | local-branch | 71b8e82a42c13c423fba815b1fa00c6d58e0d26e | 分支在；工作树 W1 |
| dsh-712307ae-1487 | local-branch | 230dc6e03e0bd3828c9ce0902a548e32a808a039 | 分支在（无工作树） |
| dsh-7c6d851b-6c28 | local-branch | 34f9061c6aca9c4df7217ba3fa53c6b598ddc9f5 | 分支在；工作树 W3 |
| dsh-b59908da-36d8 | local-branch | ce82e525c481c3319a9a0f84cfa0e7e8edc6ee0d | 分支在；工作树 W4 |
| dsh-b9b2645b-2568 | local-branch | 230dc6e03e0bd3828c9ce0902a548e32a808a039 | 分支在；工作树 W5 |
| dsh-bf4c3105-6c56 | local-branch | 34f9061c6aca9c4df7217ba3fa53c6b598ddc9f5 | 分支在；工作树 W6 |
| feature/fix-ev-root-clobber-in-verb-test | local-branch | 52061ead8a60d33051c080b3a5749fc88c5308c1 | 分支在；工作树 W7 |
| feature/machine-pinning-guard | local-branch | f0a24373fdb32b96b190d583db98f097ae4682b0 | 分支在；工作树 W2 |
| origin/feature/fix-integration-evidence-integrity | remote-branch | 752923c7620b1d538322c4f178ea4d564de44300 | 远端 ref 在 |
| origin/update-vision-add-article | remote-branch | 8f542a3e0928c42e1db8b3a5755e283c5a7828b7 | 远端 ref 在 |
| `/root/.andops/worktrees/andops/feature/add-capability-unit-selection` | target-worktree | 5259e655e4de9afbd26fc140467b1b6027eee864 | 目标机注册 / 目录在；未跟踪证据 |
| `/root/.andops/worktrees/andops/feature/add-concept-docs-norm` | target-worktree | 983bad991bf5ddcb528db712cf3ec1b9981d05f4 | 同上 |
| `/root/.andops/worktrees/andops/feature/add-g3-reverify-guidance` | target-worktree | 2702ed0f7d8d688b086aad4782c8d7efc170c85e | 同上 |
| `/root/.andops/worktrees/andops/feature/add-prose-style-norm` | target-worktree | 1998bd02c721fa1758ef22fe64e8c6e0f16b0d89 | 同上 |
| `/root/.andops/worktrees/andops/feature/add-runner-go-image` | target-worktree | 9fcff4817c699d8c381ff456e8b8fa0aa680ad70 | 目标机注册 / 目录在；仅已跟踪证据被改写 |
| `/root/.andops/worktrees/andops/feature/audit-qualify-admit-materials` | target-worktree | 0e9ccffd05fb95e4268c07124ff5914743563ada | 目标机注册 / 目录在；未跟踪证据 |
| `/root/.andops/worktrees/andops/feature/converge-dev-notes-strata` | target-worktree | a9b2952b78efa5b627f8f757320dc80b41b21052 | 同上（游离 HEAD） |
| `/root/.andops/worktrees/andops/feature/define-andops-2x` | target-worktree | 8c90e024138fafb99ba425cb5a65d0d9835187a5 | 同上 |
| `/root/.andops/worktrees/andops/feature/define-audience-faces-converge-templates` | target-worktree | a07af17a3e7dae366de741ffb1ea02da1d981978 | 同上 |
| `/root/.andops/worktrees/andops/feature/enforce-branch-change-binding` | target-worktree | 279b7cf2083dbc5aa7ee2b798f9c403ecfb4d419 | 同上 |
| `/root/.andops/worktrees/andops/feature/fix-ev-root-clobber-in-verb-test` | target-worktree | 6965ddae7c467a66747861fbb6c285147fef42d9 | 仅已跟踪证据被改写 |
| `/root/.andops/worktrees/andops/feature/fix-integration-evidence-integrity` | target-worktree | b510faf8f013ef054925350110128ff87d83f81f | 未跟踪证据 |
| `/root/.andops/worktrees/andops/feature/fix-residue-and-merge-form` | target-worktree | ab3b79e45fc4659e39125b096f34e7927d2452d2 | 未跟踪证据 |
| `/root/.andops/worktrees/andops/feature/fix-test-contract-audit-findings` | target-worktree | dc254a9bb3fbae10fd864806890665c52cb3e655 | 仅已跟踪证据被改写 |
| `/root/.andops/worktrees/andops/feature/issue-ledger-redesign` | target-worktree | 97e6f5921bae9bd643e61acb2ef929370bf7127e | 仅已跟踪证据被改写 |
| `/root/.andops/worktrees/andops/feature/machine-pinning-guard` | target-worktree | 44918771e526e921cda07ef30cfd7b433bf19698 | 仅已跟踪证据被改写 |
| `/root/.andops/worktrees/andops/feature/rebind-andops-machine-101-temp` | target-worktree | d51a36cf741fbcaf1fdb673af4480983e6a99a04 | 仅已跟踪证据被改写 |
| `/root/.andops/worktrees/andops/feature/restore-executor-quota-and-dash-idle-semantics` | target-worktree | 9d5b60729d201bf3894bb5c268dfb1e075974f41 | 未跟踪证据 |
| `/root/.andops/worktrees/andops/issue-ledger-redesign` | target-worktree | 2cea432577da4af3c8a17262ae477b1116b600a5 | 未跟踪证据 |

## 派生残留（无主）

> **契约小节**（丙档候选来源）：ns 归属分支已合并或消亡的派生对象。回收只经标准入口 `recycle --ns --branch`。

| 对象 | 归属分支 | 判定依据 | 丢失清单摘要 |
|------|----------|----------|--------------|
| `andops-contract-guard-1794584246` | contract-guard-1794584246（无对应 git 分支） | `andops-ns-owner` 标注分支不存在 → 分支消亡 | 空载：无 pod / pvc / deployment / service / job；仅默认 `kube-root-ca.crt` |
| `andops-contract-guard-1794585707` | contract-guard-1794585707（无对应 git 分支） | 同上 | 空载：同上 |

## 废弃候选（逐个归纳 + 丢失清单）

### 甲档：A1 retire 现场（未合并）

- 主要内容：分支 `feature/retire-fallback-evidence-face`；change `retire-fallback-evidence-face` 1/18（in-progress）；HEAD `49594804`（2 条主干同步合并提交 + 3 条 `docs(openspec)` 提交）；工作区 1 处未提交修改 `deploy/tests/entry-contract.test.sh`（19 增 15 删）；远端旧尖端 `61526aa4`（本地领先 20）。
- 丢失清单：5 条未入 master 的提交；1 处未提交修改；本地分支；远端 ref；该分支的目标机工作树（无）；会话（N/A）。
- 是否已被 master 取代：否，未被取代且为在飞迭代。
- 建议：**保留**，收口归 and-feature-qualify。

### 甲档：A2 远端 ref（未合并）

- 主要内容：`origin/feature/retire-fallback-evidence-face` @ `61526aa4`，落后本地 20 个提交。
- 丢失清单：远端 ref（SHA 已留痕，可由本地重推恢复）。
- 建议：**保留**，随 A1 收口后再推。

### 乙档：B1 本地工作树（7）

- 主要内容：W1 / W3 / W4 / W5 / W7 已并入且干净（ahead=0）；W2 / W6 已并入但含未跟踪副本（L2.5 定谳「过期副本」，字节与 master 既有件相等）。
- 丢失清单：无未入 master 提交；W2 未跟踪 18 件 = master `dev-notes/governance/20261114-092523/evidence/` 副本；W6 未跟踪 4 件 = 归档 `2026-11-13-fix-contract-test-ns-leak` 副本（`tasks.md` 仅勾选态差异）；工作树目录本身可重建。
- 建议：W1 / W3 / W4 / W5 / W7 **可回收**（无损）；W2 / W6 **保留**（未跟踪件不满足「可由 git 还原」判据，且乙档 [禁止] `--force`）。

### 乙档：B2 本地分支（9）

- 主要内容：9 个已并入 master 的本地分支（7 个 `dsh-*` + 2 个 `feature/*`），尖端见上表。
- 丢失清单：仅分支 ref（提交已全部在 master，SHA 已留痕）。
- 建议：随 B1 工作树移除后按 `-d` **可回收**；W2 / W6 所在分支因工作树保留而不可删。

### 乙档：B3 远端分支（2）

- 主要内容：`origin/feature/fix-integration-evidence-integrity` @ `752923c7`（落后 61）、`origin/update-vision-add-article` @ `8f542a3e`（落后 1104，2026-09-27 已并入）。
- 丢失清单：远端 ref（不可回滚；SHA 已留痕）。
- 建议：**可回收**，但 [必须] 本地删除完成后单独确认。

### 乙档：B4 目标机工作树（19）

- 主要内容：`/root/.andops/worktrees/andops/` 下 19 棵按分支派生的目标机工作树，尖端均为主干可达；6 棵仅已跟踪测试证据被改写，13 棵含未跟踪测试证据。
- 丢失清单：目标机工作树目录；13 棵的未跟踪测试证据；6 棵的已跟踪证据改写（可由 git 还原）。
- 建议：6 棵仅已跟踪改写的**可回收**（先 `git restore` 再移除）；13 棵含未跟踪证据的**默认保留**（不满足「可由 git 还原」，乙档 [禁止] `--force`）。

### 丙档：C1 无主 ns（2）

- 主要内容：`andops-contract-guard-1794584246` / `…-1794585707`，归属标注指向不存在的分支，空载。
- 丢失清单：ns 及其默认 configmap（无数据载体）。
- 建议：**可回收**，经入口 `recycle --env test --ns <ns> --branch <归属分支>`。

## 授权与丢弃结果

### 授权记录（人挑选）

| 档 | 授权范围 | 授权形态 |
|----|----------|----------|
| 乙档 | 5 个干净本地工作树 + 7 个本地分支 | 批量清单 + 一次授权 |
| 乙档 | 6 棵「仅已跟踪证据被改写」的目标机工作树 | 批量清单 + 一次授权 |
| 乙档 | 2 个已并入远端分支 | 本地删除完成后单独确认 |
| 丙档 | 2 个空载无主 ns | 显式指认 |
| 甲档 | retire 现场 + 其远端 ref | 人选择「保留」 |

### 四态账（逐对象结果）

| 对象 | 档 | 结果 | 说明 |
|------|----|------|------|
| W1 / dsh-34f12d95-eb37 | 乙档 | 已回收 | `git worktree remove` rc=0；注册与目录均已消失 |
| W3 / dsh-7c6d851b-6c28 | 乙档 | 已回收 | 同上 |
| W4 / dsh-b59908da-36d8 | 乙档 | 已回收 | 同上 |
| W5 / dsh-b9b2645b-2568 | 乙档 | 已回收 | 同上 |
| W7 / fix-integration-evidence-integrity | 乙档 | 已回收 | 同上 |
| dsh-34f12d95-eb37（分支） | 乙档 | 已回收 | `git branch -d`，尖端 `71b8e82a` |
| dsh-7c6d851b-6c28（分支） | 乙档 | 已回收 | `git branch -d`，尖端 `34f9061c` |
| dsh-b59908da-36d8（分支） | 乙档 | 已回收 | `git branch -d`，尖端 `ce82e525` |
| dsh-b9b2645b-2568（分支） | 乙档 | 已回收 | `git branch -d`，尖端 `230dc6e0` |
| feature/fix-ev-root-clobber-in-verb-test | 乙档 | 已回收 | 先 `branch --unset-upstream`（upstream 已 gone）再 `-d`，尖端 `52061ead` |
| dsh-050fd9e7-eeda | 乙档 | 已回收 | 无工作树，`git branch -d`，尖端 `7041f417` |
| dsh-712307ae-1487（分支） | 乙档 | 已回收 | 无工作树，`git branch -d`，尖端 `230dc6e0` |
| origin/feature/fix-integration-evidence-integrity | 乙档 | 已回收 | `push --delete` rc=0；`ls-remote` 复核消失 |
| origin/update-vision-add-article | 乙档 | 已回收 | 同上 |
| `andops-contract-guard-1794584246` | 丙档 | 已回收 | 入口 `recycle --ns … --branch contract-guard-1794584246`：已回收=1，复核 ns 消失 |
| `andops-contract-guard-1794585707` | 丙档 | 已回收 | 同上；复核后无 `andops` 前缀 ns |
| W2 / dsh-712307ae-1487 | 乙档 | 不应删（附因） | 未跟踪副本目录（L2.5 过期副本）未获清理授权，不满足「无未跟踪文件」判据；乙档禁用 `--force` |
| W6 / dsh-bf4c3105-6c56 | 乙档 | 不应删（附因） | 同上（未跟踪归档 change 副本） |
| feature/machine-pinning-guard（分支） | 乙档 | 不应删（附因） | 仍由 W2 检出，工作树保留即分支不可删 |
| dsh-bf4c3105-6c56（分支） | 乙档 | 不应删（附因） | 仍由 W6 检出 |
| 6 棵目标机工作树（add-runner-go-image / fix-ev-root-clobber-in-verb-test / fix-test-contract-audit-findings / issue-ledger-redesign / machine-pinning-guard / rebind-andops-machine-101-temp） | 乙档 | 不应删（附因） | 已跟踪证据先按 `git restore` 回归提交态；`git worktree remove` 返回 128「contains modified or untracked files」——实含未跟踪 `runs/` 证据，不满足「可由 git 还原」判据，乙档 [禁止] `--force` |

### 删除序列证据

- 本地先行、远端后置：本地工作树与本地分支全部删除完成后，才就远端分支单独确认（第二轮问答）并执行 `push --delete`。
- 每条删除前复验：`merge-base --is-ancestor <尖端> master` 成立、尖端与报告一致、工作区脏否与报告一致；W2 / W6 与 13 棵目标机工作树的未跟踪证据与报告一致，故不删。
- 终态复核：本地 `git worktree list` 剩 M、W2、W6、W8 共 4 项；本地分支剩 `dsh-bf4c3105-6c56` / `feature/machine-pinning-guard` / `feature/retire-fallback-evidence-face` / `master`；远端 `ls-remote --heads` 剩 `feature/retire-fallback-evidence-face` 与 `master`；目标机 worktree 计数 21（bare + master + 19 棵派生，未减少）。

## 保留 / 停

| 对象 | 类别 | 原因 |
|------|------|------|
| W8 / feature/retire-fallback-evidence-face（含远端 ref） | 甲档保留 | 未合并、change 1/18 在飞，人授权保留；收口归 and-feature-qualify |
| W2、W6 及其分支 | 乙档不应删 | 未跟踪副本不满足「可由 git 还原」判据，乙档禁用强制删除 |
| 6 棵已授权目标机工作树 | 乙档不应删 | git 拒绝（未跟踪证据），按标准停并记账 |
| 13 棵未授权目标机工作树 | 乙档未授权 | 未获授权，一律保留 |
| M / master | 执行入口 | 自保护，不属废弃候选 |

### 停 / 异常

| 停止点 | 原因 | 处置 |
|--------|------|------|
| 6 棵目标机工作树移除 | `git worktree remove` 因未跟踪证据拒绝（rc=128） | 该组对象停、记账；后续需另经授权清理未跟踪测试证据（或留档）后再驱动 |
| 乙档 `--force` | 标准 [禁止] 强制删除已合并载体残留 | 未使用；以上拒绝即停 |

### 缺陷登记（台账对账）

- 目标机派生工作树因未跟踪证据无法回收：与既有台账 F-38（P0，F-24 复发）同现象，本轮为复发证据，无需新增条目。
- 契约测试 ns 泄漏：既有台账 F-33 已登记；本轮经入口回收 2 个存量空载 ns（`contract-guard-1794584246` / `…-5707`），台账可据本报告补证据。

## 图例

- M = D:\code\andops；W1 = D:\code\andops\.agents\worktrees\dsh-34f12d95-eb37；W2 = …\dsh-712307ae-1487；W3 = …\dsh-7c6d851b-6c28；W4 = …\dsh-b59908da-36d8；W5 = …\dsh-b9b2645b-2568；W6 = …\dsh-bf4c3105-6c56；W7 = …\fix-integration-evidence-integrity；W8 = …\retire-fallback-evidence-face
- 会话：N/A（dsh 不支持 命令面）
