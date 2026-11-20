# 受控废弃报告 20261120-095250

- 时间：2026-11-20 09:52:50
- 应用：andops（DSH 装配面，`project_id_source=dsh`）
- 执行入口：M（= D:/code/andops，master worktree）
- 候选来源：`dev-notes/governance/20261120-092713/report.md`（and-env-tidy 报告：worktree 环境治理报告，2026-11-20 09:27，目录名为最新）
- 操作档（profile）：apply
- 废弃标准版本：1.8（`skills/and-feature-discard/references/discard-standards.md`）
- 授权形态：乙档（已合并且内容可还原，批量清单 + 一次授权）/ 甲档（含不可还原件 / 会话，逐对象授权）/ 丙档（派生残留，本轮空集）

## 要点（先看这里）

- 候选共 32 项：乙档 9 项（W1 载体 2 + W2 分支 1 + 3 棵目标机工作树 + 3 条目标机已合并孤儿分支）+ 甲档 23 项（W2 工作树 1（13 件不可还原）+ 已归档会话 22）；丙档（`## 派生残留（无主）`）为本轮空集；stash 空集。
- 授权状态：**已授权并执行**——用户 2026-11-20 10:46 授权全部 32 项（B-1…B-9 + A-1…A-23，理由「全部授权」）；10:53 追加单独确认目标机 3 条 bare ref（B-7…B-9）；结果见「授权与丢弃结果」。
- 结果：已回收 **32**（9 乙档 + 1 甲档工作树 + 22 条已归档会话）／失败 **0**／保留 **0**／未执行 **0**；W2 的 13 件按授权永久删除（丢失清单见 A-1）。
- 复验期间发现 **2 棵新在途** worktree（`align-release-version-line` @ `69eea509`、`exempt-archaeological-iteration-from-triad-gate` @ `84bebd7b`，均非候选面）→ 未处置，见「保留」与「异常」（快照时点差异：后者于 10:54 复验快照后出现）。

## 废弃候选（逐个归纳 + 丢失清单）

### 乙档批量：已合并且内容可还原（批量清单 + 一次授权）

> 全部对象 `merged_to_master=true`（本地 master `88aeb496` 实读 `merge-base --is-ancestor` 成立），无未入 master 提交；未跟踪件逐件取证（W1 4 件 `blob-reachable`；3 棵目标机树 75 件 `same-path-equal`，证词见附录 A/B）。

| ID | 对象 | 类型 | 尖端 SHA | 未跟踪 / 忽略件 | 丢失清单 |
|---|---|---|---|---|---|
| B-1 | D:/code/andops/.agents/worktrees/dsh-bf4c3105-6c56 | local-worktree | `34f9061c6aca9c4df7217ba3fa53c6b598ddc9f5` | 未跟踪 4（全 `blob-reachable`：`7c635f86` / `5c448c20` / `b1e1ddd7` / `fcb88cb7`）；无忽略件 | 无不可还原内容 |
| B-2 | `dsh-bf4c3105-6c56`（本地分支） | local-branch | `34f9061c6aca9c4df7217ba3fa53c6b598ddc9f5` | - | 无（已合并；删除仅丢 ref 名） |
| B-3 | `feature/closeout-refactor`（本地分支） | local-branch | `1e4e532817786f165f119bf3645c6c19a9e0d1e0` | - | 无（已合并；删除仅丢 ref 名） |
| B-4 | /root/.andops/worktrees/andops/feature/converge-dev-notes-strata | target-worktree | `a9b2952b78efa5b627f8f757320dc80b41b21052` | 未跟踪 31（全 `same-path-equal`）+ 忽略白名单目录 | 无不可还原内容 |
| B-5 | /root/.andops/worktrees/andops/master-t2-20261115-001218 | target-worktree | `0f1d60b43b5a5e1201e308a515007ae412023793` | 未跟踪 22（全 `same-path-equal`）+ 忽略白名单目录 | 无不可还原内容 |
| B-6 | /root/.andops/worktrees/andops/master-t2-20261115-103758 | target-worktree | `6305e1937c8a548f9f812ba396e6f04d1bd654c6` | 未跟踪 22（全 `same-path-equal`）+ 忽略白名单目录 | 无不可还原内容 |
| B-7 | `feature/recycle-chain-convergence`（目标机 bare 仓） | target-branch（orphan-merged） | `018d5690d88a4a7df7a2c984ed0c0e8e020f80b7` | - | 无（已合并；ref 删除仅丢 ref 名） |
| B-8 | `feature/retire-skill-type-doctrine`（目标机 bare 仓） | target-branch（orphan-merged） | `55d164fef750d133086f05ce95fcf4cca08c54a3` | - | 无（已合并） |
| B-9 | `feature/split-skills-single-mode`（目标机 bare 仓） | target-branch（orphan-merged） | `cbc8f0c9a44772d1e82a740e0391b822af116384` | - | 无（已合并；尖端为 ref 滞后值，祖先关系成立） |

- B-1 / B-4…B-6 执行通道：通道 2（逐件取证后白名单 `git clean -fd -- <取证路径>` / `git restore --` → `git worktree remove`，[禁止] `--force`）；B-1 的 4 件 `blob-reachable` 与 B-4…B-6 的 75 件 `same-path-equal` 均为判据① 证据（附录 A/B）。
- B-2 / B-3 执行：先探 upstream（两者均空）→ `git branch -d`；B-2 依赖 B-1 先移除工作树，B-3 依赖 A-1（W2 工作树）先移除。
- B-7…B-9 执行：目标机 bare 仓 `branch -d`；若因 bare `master` 落后（`39ca3af5`）假拒，按 F-87 先例在**远端单独确认**后改走 `update-ref -d`（前置：`merge-base --is-ancestor` 对 `origin/master` 复核通过，[禁止] 触碰 `master` ref）；删除后复核 ref 消失。

### 甲档逐对象：含不可还原件 / 会话（逐对象授权）

> 每个对象 [必须] 由人**逐条**授权（对象 + 理由）；W2 的「不可还原件」已实读 blob 不在 `rev-list --objects --all` 可达集，删除后内容永久丢失。

| ID | 对象 | 类型 | 尖端 SHA | 丢失清单（不可还原） |
|---|---|---|---|---|
| A-1 | D:/code/andops/.agents/worktrees/dsh-c51d59cd-9b35 | local-worktree | `1e4e532817786f165f119bf3645c6c19a9e0d1e0` | 13 件未跟踪（全 `unreachable`）：`dev-notes/analysis/20261115-requirements-harvest/report.md`；`openspec/changes/add-duplicate-implementation-audit/`（4 件）；`openspec/changes/align-assembly-face/`（4 件）；`openspec/changes/align-norm-tiers/`（4 件）。即 3 份未入库 change 定义 + 1 份需求采集分析报告 |
| A-2 | session-667c8d9b-355c-4b8e-9e38-6ec43a53a6e5（【数据恢复占位会话】） | session（已归档） | - | 会话记录 0.04 MB（代码不受影响） |
| A-3 | session-a38e5d8b-d165-4b9a-b916-0420f8bdea2b（【数据恢复占位会话】，目录属 W2） | session（已归档） | - | 会话记录 0.04 MB |
| A-4 | session-be63b007-f1e7-4f9c-9fa4-f71493c7d59d（路线图第七行高优问题） | session（已归档） | - | 会话记录 0.03 MB |
| A-5 | session-aff36d82-2484-49ee-8308-fde3149e0f9f（会话归档与删除功能开发） | session（已归档） | - | 会话记录 1.19 MB |
| A-6 | session-fb7e90d5-ce5f-488e-bc3d-8d4b62faad5a（Spec中不应指定测试机器） | session（已归档） | - | 会话记录 0.26 MB |
| A-7 | session-5aeae647-5c8f-4338-ad07-ec6af8d4f842（Admit feature for session） | session（已归档） | - | 会话记录 0.68 MB |
| A-8 | session-56e9af07-9b27-4b91-8056-55c5b66afbba（构建迁移至K8s探讨） | session（已归档） | - | 会话记录 0.36 MB |
| A-9 | session-0166fc5e-9d80-41cb-a1be-a81559f4d4a5（And Env Tidy Command） | session（已归档） | - | 会话记录 3.12 MB |
| A-10 | session-7b1ee817-0aa8-4c10-a98f-ce9ed12ff3d5（/openspec-explore） | session（已归档） | - | 会话记录 0.42 MB |
| A-11 | session-d88f0b78-7d9e-41c5-9270-e3f0b3a6a626（Admit feature for session） | session（已归档） | - | 会话记录 1.35 MB |
| A-12 | session-eac85a76-c4f0-46da-b316-e989f1ab9685（数据恢复占位会话） | session（已归档） | - | 会话记录 0.48 MB |
| A-13 | session-722f2d98-6fe0-4a4e-8894-ee6d8de2b333（查看各 worktree 的在途变更） | session（已归档） | - | 会话记录 0.65 MB |
| A-14 | session-8c472fc4-8cc2-45f9-81f1-b325ae6413d9（规划下一轮并行迭代开发） | session（已归档） | - | 会话记录 0.28 MB |
| A-15 | session-31507064-f3ec-41c2-85fb-eddbcbcb085c（审计 worktree 与 skill 流程） | session（已归档） | - | 会话记录 0.82 MB |
| A-16 | session-96d49d41-40c1-45a5-8b8e-17219b90a26c（/openspec-explore） | session（已归档） | - | 会话记录 0.45 MB |
| A-17 | session-20d2293a-a482-4779-b360-43593a4c9656（审计AI-native主题与实现） | session（已归档） | - | 会话记录 0.51 MB |
| A-18 | session-0d7ddc25-e097-4436-82f4-1df99bcd230c（Feature admission command） | session（已归档） | - | 会话记录 0.79 MB |
| A-19 | session-f64d0d9f-3297-4739-9ef1-cca25544be39（需求/问题管理skill） | session（已归档） | - | 会话记录 1.56 MB |
| A-20 | session-c5c2007c-aa4f-4c5f-aabc-bf4921f79adc（新增 skill 合并后未生效原因 (1)） | session（已归档） | - | 会话记录 0.25 MB |
| A-21 | session-96dcd68e-fb83-4ea9-b46d-cd7d2ed6d20a（未完成功能与优先项梳理） | session（已归档） | - | 会话记录 1.99 MB |
| A-22 | session-8ea38c6d-9a33-48a0-a6ea-893dfb8d24a8（AI原生循环闭环理念与文档审核） | session（已归档） | - | 会话记录 0.51 MB |
| A-23 | session-e6d9dafe-7ad5-4e3b-a8f7-8d5f9f7b7f33（修正 qualify 门禁阻断逻辑） | session（已归档） | - | 会话记录 0.82 MB |

- A-1 执行通道：通道 3（`path=authorized`）——逐对象授权后按白名单 `git clean -fd -- <13 件路径>` → `git worktree remove`（[禁止] `--force`；若清理后仍被忽略件阻挡则经授权走通道 3 强制移除并注明）。
- A-2…A-23 为 DSH 会话：`delete_session` 前置已归档（`archivedSessionIds` 命中），先 `dry_run:true` 预览计划再显式 `dry_run:false` 执行；[禁止] 直接删 `~/.dsh/sessions` 文件；宿主拒绝（`session-live`）记 `blocked-host` 保留。

### 丙档：派生残留（无主）

| 对象 | 归属分支 | 判定依据 | 丢失清单摘要 |
|---|---|---|---|
| （空集） | - | 治理报告「派生残留（无主）」为空；复核目标机 `kubectl get ns` 无 `andops-*` / 无 `andops-ns-owner` 标注（`myagent-*` / `mynewapi-*` 属他项目） | - |

## 保留（本轮不处置）

| 对象 | 原因 |
|---|---|
| /root/.andops/worktrees/andops/master | 部署基准工作树（§五「[禁止] 触碰部署基准 master」）→ 不处置 |
| /root/.andops/worktrees/andops/feature、/root/.andops/worktrees/andops/dev-notes | 父目录下非 git 工作树目录，未在候选清单 → 不处置 |
| D:/code/andops/.agents/worktrees/align-release-version-line（`feature/align-release-version-line` @ `69eea509`） | **复验期间新出现**的在途 worktree（非本次候选面，tidy 报告时点不存在）→ 保留、未处置；归其会话 / `and-feature-qualify` |
| D:/code/andops/.agents/worktrees/exempt-archaeological-iteration-from-triad-gate（`feature/exempt-archaeological-iteration-from-triad-gate` @ `84bebd7b`） | **复验快照后出现**的在途 worktree（非候选面）→ 保留、未处置；归其会话 / `and-feature-qualify` |
| M master 工作区 | 干净，无提交动作 |

## 授权与丢弃结果

### 授权记录

| 时间 | 授权范围 | 理由 | 留痕 |
|---|---|---|---|
| 2026-11-20 10:46 | 全部 32 项：B-1…B-9（乙档）+ A-1（W2 甲档）+ A-2…A-23（已归档会话） | 「全部授权（B + A-1 + A-2…A-23）」 | 本报告 + 逐对象删除输出 |
| 2026-11-20 10:53 | 目标机 bare 仓 3 条已合并孤儿分支 ref（B-7…B-9，远端侧单独确认） | 「授权删除全部 3 条 ref」 | 本报告 + `git branch` 复核 |

### 汇总（四态账）

| 对象组 | 数量 | 四态 | path 投影 | 证据 |
|---|---|---|---|---|
| W1 本地工作树（B-1，4 件 `blob-reachable`） | 1 | 已回收 | whitelist | 逐件复验 4/4 一致 → `git clean -fd -- openspec/changes/fix-contract-test-ns-leak` → `git worktree remove` rc=0；注册 0 + 目录消失 |
| 本地分支（B-2 `dsh-bf4c3105-6c56`、B-3 `feature/closeout-refactor`） | 2 | 已回收 | clean | upstream 均为空 → `git branch -d` rc=0（was 34f9061c / 1e4e5328），[禁止] `-D` |
| 目标机已合并工作树（B-4…B-6，75 件全 `same-path-equal`） | 3 | 已回收 | whitelist | 逐件复验 tip / 未跟踪计数一致 → 逐路径 `git clean -fd -- <75 件>` → `git worktree remove` rc=0 ×3；注册 0 + DIR_GONE ×3 |
| 目标机已合并孤儿分支 ref（B-7 / B-8） | 2 | 已回收 | clean | `git branch -d` rc=0（was 018d5690 / 55d164fe）；`branch` 复核消失 |
| 目标机已合并孤儿分支 ref（B-9 `split-skills-single-mode`） | 1 | 已回收 | authorized | bare `master` 落后（`39ca3af5`）致 `-d` 假拒（F-87）→ 单独确认后以 `update-ref -d`（前置：`cbc8f0c9` 对 `origin/master` 祖先复核 true），不碰 `master` ref；复核消失 |
| W2 本地工作树（A-1，13 件全 `unreachable`） | 1 | 已回收 | authorized | 逐件复验 13/13 一致 → 按取证路径 `git clean -fd -- <4 目录>`（13 件）→ `git worktree remove` rc=0；注册 0 + 目录消失；不可还原件按授权删除 |
| 已归档会话（A-2…A-23） | 22 | 已回收 | - | `delete_session` 逐条（`dry_run:true` 预览 → `dry_run:false` 执行）：22/22 `session-directory: removed`、`projection-cache: removed`、`archive-registration: unarchived`；无 `session-live` 拒绝 |

- 合计：已回收 **32**（1 + 2 + 3 + 2 + 1 + 1 + 22）／失败 **0**／保留 **0**／未执行 **0**。丙档（派生残留）为空集，未调用入口 `recycle`。

### 逐对象结果

| ID | 对象 | 尖端 SHA | 结果 |
|---|---|---|---|
| B-1 | D:/code/andops/.agents/worktrees/dsh-bf4c3105-6c56 | `34f9061c6aca9c4df7217ba3fa53c6b598ddc9f5` | 已回收（whitelist；4 件 `blob-reachable`） |
| B-2 | `dsh-bf4c3105-6c56`（本地分支） | `34f9061c6aca9c4df7217ba3fa53c6b598ddc9f5` | 已回收（clean；`branch -d`） |
| B-3 | `feature/closeout-refactor`（本地分支） | `1e4e532817786f165f119bf3645c6c19a9e0d1e0` | 已回收（clean；A-1 删除后 `branch -d`） |
| B-4 | converge-dev-notes-strata（目标机工作树） | `a9b2952b78efa5b627f8f757320dc80b41b21052` | 已回收（whitelist；31 件 `same-path-equal`） |
| B-5 | master-t2-20261115-001218（目标机工作树） | `0f1d60b43b5a5e1201e308a515007ae412023793` | 已回收（whitelist；22 件） |
| B-6 | master-t2-20261115-103758（目标机工作树） | `6305e1937c8a548f9f812ba396e6f04d1bd654c6` | 已回收（whitelist；22 件） |
| B-7 | `feature/recycle-chain-convergence`（目标机 bare ref） | `018d5690d88a4a7df7a2c984ed0c0e8e020f80b7` | 已回收（clean；`branch -d`） |
| B-8 | `feature/retire-skill-type-doctrine`（目标机 bare ref） | `55d164fef750d133086f05ce95fcf4cca08c54a3` | 已回收（clean；`branch -d`） |
| B-9 | `feature/split-skills-single-mode`（目标机 bare ref） | `cbc8f0c9a44772d1e82a740e0391b822af116384` | 已回收（authorized；F-87 `update-ref -d`） |
| A-1 | D:/code/andops/.agents/worktrees/dsh-c51d59cd-9b35 | `1e4e532817786f165f119bf3645c6c19a9e0d1e0` | 已回收（authorized；13 件不可还原已删） |
| A-2…A-23 | 22 条已归档会话（清单见上文） | - | 已回收（`delete_session` 22/22 完成） |

## 异常 / 发现

| 类型 | 说明 |
|---|---|
| 盘点覆盖缺口（F-85 在册） | 治理报告 `target_branches` 只覆盖分支承载的工作树；3 棵 detached 目标机树（B-4…B-6）由本轮 `git worktree list` 直接枚举后入候选，未依赖盘点字段 |
| 目标机 bare master 落后（F-87 在册） | bare `master` = `39ca3af5`（落后 origin/master），`feature/split-skills-single-mode` 的 `-d` 合并检查假拒；经远端单独确认后以 `update-ref -d` 删除（前置 `merge-base --is-ancestor cbc8f0c9 origin/master` = true；未触碰 `master` ref）；`branch` 复核仅剩 `master` |
| W2 内容不可还原（F-72 在册） | 13 件未跟踪 blob 全部 `unreachable`；本轮按甲档逐对象授权删除，丢失清单见 A-1；[禁止] 以「已合并」假定无损（本报告已列明 3 份 change 定义 + 1 份分析报告） |
| 复验期间新对象 | 执行前复验发现 `.agents/worktrees/align-release-version-line`（`69eea509`，`feature/align-release-version-line`）——tidy 盘点（09:27）时不存在，非候选面 → 保留并标注（§四「有变化 → 停、重报」仅针对已授权对象，本对象未授权） |
| 会话删除结果 | 22/22 `delete_session` 成功（`session-directory` / `projection-cache` removed、`archive-registration` unarchived），无 `session-live` 宿主拒绝；部分对象附带「检出未删除：<已不在磁盘>」提示，属宿主陈旧检出记录，无实际对象 |
| 通道分流证据 | 本轮覆盖通道 1（分支 ref `branch -d`）、通道 2（W1 / 3 棵目标机树逐件取证后白名单清理）、通道 3（W2 按授权删不可还原件）；三通道均有真实对象落地 |

## 附录

### A. W1 未跟踪件取证（`path | blob | proof`）

```
openspec/changes/fix-contract-test-ns-leak/.openspec.yaml | 7c635f86a59337c85c53e6d54382add2e26476b6 | blob-reachable
openspec/changes/fix-contract-test-ns-leak/design.md | 5c448c20aaef53972f4d77cb0a0450401a257ab9 | blob-reachable
openspec/changes/fix-contract-test-ns-leak/proposal.md | b1e1ddd77e3a4f39e876178971cca5ce4325b33f | blob-reachable
openspec/changes/fix-contract-test-ns-leak/tasks.md | fcb88cb758c074fc2260eefec5ba1be1523ca92d | blob-reachable
```

### B. 目标机 3 棵残留树取证（75 件全部 `same-path-equal`，摘要）

| 树 | 尖端 SHA | 未跟踪件数 | proof |
|---|---|---|---|
| converge-dev-notes-strata | `a9b2952b` | 31 | 31/31 `same-path-equal`（与 master 同路径 blob 逐件相等） |
| master-t2-20261115-001218 | `0f1d60b4` | 22 | 22/22 `same-path-equal` |
| master-t2-20261115-103758 | `6305e193` | 22 | 22/22 `same-path-equal` |

### C. W2 未跟踪件取证（`path | blob | proof`，13 件全不可还原）

```
dev-notes/analysis/20261115-requirements-harvest/report.md | 0b6d5500e73263812de653ad54d0e84efdaf005b | unreachable
openspec/changes/add-duplicate-implementation-audit/.openspec.yaml | 7ebe6cfc8d0c876ee8b556c3e8f3913d1bbc0a34 | unreachable
openspec/changes/add-duplicate-implementation-audit/design.md | f3573f016080c2fc73df195fb2b28f1c7341a257 | unreachable
openspec/changes/add-duplicate-implementation-audit/proposal.md | 1181f1d39e0b434f129aa2b57bf9d0da1c94592e | unreachable
openspec/changes/add-duplicate-implementation-audit/tasks.md | 12bf0c930a913a3b17434b1d2ad892564f568be0 | unreachable
openspec/changes/align-assembly-face/.openspec.yaml | 30a7f1218e57beaca967d14b7a567639022ad8fb | unreachable
openspec/changes/align-assembly-face/design.md | 36a2ef0bff901a207732f5e767515b6c2dd960d5 | unreachable
openspec/changes/align-assembly-face/proposal.md | ef20a86ab13db788cc01a73feb71b1ca01070daf | unreachable
openspec/changes/align-assembly-face/tasks.md | fbde41b4763f951b12fff9edb18ef323b49e3bd4 | unreachable
openspec/changes/align-norm-tiers/.openspec.yaml | 5537dc14bda0a795460c5e764207848d8b6426dc | unreachable
openspec/changes/align-norm-tiers/design.md | 4daaa3eeadc7387d78ff5159fb539e3c7f30f2d5 | unreachable
openspec/changes/align-norm-tiers/proposal.md | ce890e37276eb6e142c2a8ec4fa899314e5464f1 | unreachable
openspec/changes/align-norm-tiers/tasks.md | a2cc10317aa33edfe2307de09ed8edc23bd53c3c | unreachable
```

## 图例

- 短把手：M = D:/code/andops（master worktree；完整路径只在图例出现一次）；W1 = D:/code/andops/.agents/worktrees/dsh-bf4c3105-6c56；W2 = D:/code/andops/.agents/worktrees/dsh-c51d59cd-9b35。

**最后更新**：2026-11-20
**版本**：0.1
