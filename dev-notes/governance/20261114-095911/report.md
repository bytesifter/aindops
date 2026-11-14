# 环境治理报告 20261114-095911

- 时间：2026-11-14 09:59:11
- 应用：andops（projectID 不可解析：dsh 宿主无 opencode 命令面）
- 执行入口：D:\code\andops（master worktree）
- 受众面：人读面 = 要点 / 项目总览 / 残区 / 图例；交接面 = 候选对象（未合并）+ 派生残留（无主）+ 已合并载体残留（无主）；机器读面 = 无
- 操作档（profile）：apply
- 环境看管规范版本：governance-standards.md 2.2
- 会话闲置阈值：2 天（`.dsh/andops.yaml` 的 `skills.and-env-tidy.idle_days` 声明）
- status：complete
- subject：andops 环境治理轮次 20261114-095911

## 要点（先看这里）

- 需要你处理：2 项 — ① 已合并载体残留（乙档）：7 个本地工作树 / 9 个本地分支 / 2 个远端分支 / 19 个目标机工作树，交 `and-feature-discard` 批量授权回收；② 派生残留（丙档）：2 个无主 ns，经入口 `recycle --ns <ns> --branch <归属分支>` 回收。
- 本轮动作：固化 0 / 清理 0 / 回收 0（含纯会话 0）——本 skill [禁止] 执行代码对象删除，清理只做只读审计并出清单。
- 未完成 / 异常：无阻断；会话面 N/A（dsh 不支持 命令面），会话闲置回收不适用。
- 盘点来源：`and-worktree-audit` 本轮盘点报告（见文末「附：盘点来源」）。

## 项目总览（一行一会话）

> 会话面不可得（dsh 宿主无 opencode 命令面），无可归因会话；master worktree 自保护，不挂会话。

| 会话 | worktree | branch | changes | 状态 | 处置 |
|------|----------|--------|---------|------|------|
| N/A（dsh 不支持 命令面） | M | master | [add-dsh-state-reader:in-progress 0/26] | - | 保留（执行入口自保护） |

## 残区（无会话对象）

> 不属于任何会话的 worktree / 分支 / 残留目录（会话面不可得，全部现场均落此区）。

| 对象类型 | 对象 | worktree | branch | 说明 |
|----------|------|----------|--------|------|
| worktree | W1 | W1 | dsh-34f12d95-eb37 | 已并入且干净（交乙档） |
| worktree | W2 | W2 | feature/machine-pinning-guard | 已并入、含未跟踪测试证据（交乙档） |
| worktree | W3 | W3 | dsh-7c6d851b-6c28 | 已并入且干净（交乙档） |
| worktree | W4 | W4 | dsh-b59908da-36d8 | 已并入且干净（交乙档） |
| worktree | W5 | W5 | dsh-b9b2645b-2568 | 已并入且干净（交乙档） |
| worktree | W6 | W6 | dsh-bf4c3105-6c56 | 已并入、含未跟踪已归档 change 副本（交乙档） |
| worktree | W7 | W7 | feature/fix-ev-root-clobber-in-verb-test | 已并入且干净（交乙档） |
| worktree | W8 | W8 | feature/retire-fallback-evidence-face | 未合并、在飞（并发会话活跃，交 and-feature-qualify 收口） |
| branch | dsh-050fd9e7-eeda | -> | dsh-050fd9e7-eeda | 无工作树、已并入（交乙档） |
| branch | dsh-712307ae-1487 | -> | dsh-712307ae-1487 | 无工作树、已并入（交乙档） |
| 残目录 | `.agents/worktrees/feature/wire-priority-contract-consumers` | -> | -> | 空目录，非 git 注册 worktree（落点违规） |
| 残目录 | W2 内 `D<私用区字符>codeandopsdev-notesgovernance20261114-092523 2` | -> | -> | 目录名路径拼写异常的测试证据（落点违规） |
| 残目录 | 目标机 `/root/work`（约 1.7G 临时脚本与日志） | -> | -> | 落点违规，owner = 人 |
| 残目录 | 目标机 `/root/save101.sh` + `/root/toolhive.tar`（31M） | -> | -> | 落点违规，owner = 人 / 其他项目 |
| 残目录 | 目标机 `/root/.andops/tmp`（约 4.5M，含 2026-11-05 旧证据与备份目录） | -> | -> | 声明落点内的运行产物，建议入口 / 人清理 |

## 候选对象（未合并）

> **契约小节**（`and-feature-discard` 候选来源）：所有**未合并 master** 的对象。[禁止] 随人读层重排改名或改列语义。

| 对象 | 类型 | change | 未合并原因 |
|------|------|--------|-----------|
| W8 / feature/retire-fallback-evidence-face | worktree + branch | retire-fallback-evidence-face（1/18） | 待合并；迭代在飞，交 and-feature-qualify 收口 |
| origin/feature/retire-fallback-evidence-face | remote-branch | retire-fallback-evidence-face（1/18） | 待合并；远端为本地旧尖端（61526aa4），随本地收口后再推 |

## 已合并载体残留（无主）

> **契约小节**（`and-feature-discard` **乙档**候选来源）：主回收之后仍残留的**已合并 git 载体**。本 skill 只读枚举，[禁止] 自动删；逐条带**尖端 SHA**。

| 对象 | 类型 | 尖端 SHA | 未收敛项（附「可由 git 还原」判据结论） |
|------|------|----------|------------------------------------------|
| W1 | local-worktree | 71b8e82a42c13c423fba815b1fa00c6d58e0d26e | git 注册在、目录在、分支在；主回收未执行；工作区干净，可由 git 还原 |
| W2 | local-worktree | f0a24373fdb32b96b190d583db98f097ae4682b0 | git 注册在、目录在、分支在；主回收未执行；含未跟踪目录（目录名异常，18 件为 master `dev-notes/governance/20261114-092523/evidence/` 的字节级副本，L2.5 定谳「过期副本」）；机械判据「无未跟踪文件」不满足 |
| W3 | local-worktree | 34f9061c6aca9c4df7217ba3fa53c6b598ddc9f5 | git 注册在、目录在、分支在；主回收未执行；工作区干净，可由 git 还原 |
| W4 | local-worktree | ce82e525c481c3319a9a0f84cfa0e7e8edc6ee0d | git 注册在、目录在、分支在；主回收未执行；工作区干净，可由 git 还原 |
| W5 | local-worktree | 230dc6e03e0bd3828c9ce0902a548e32a808a039 | git 注册在、目录在、分支在；主回收未执行；工作区干净，可由 git 还原 |
| W6 | local-worktree | 34f9061c6aca9c4df7217ba3fa53c6b598ddc9f5 | git 注册在、目录在、分支在；主回收未执行；含未跟踪 `openspec/changes/fix-contract-test-ns-leak/`（4 件，3 件与 master 归档同路径 blob 相等、`tasks.md` 仅勾选态差异，L2.5 定谳「过期副本」）；机械判据「无未跟踪文件」不满足 |
| W7 | local-worktree | 52061ead8a60d33051c080b3a5749fc88c5308c1 | git 注册在、目录在、分支在；主回收未执行；工作区干净，可由 git 还原 |
| dsh-050fd9e7-eeda | local-branch | 7041f41796120a16917943c9e8e494d63cce7ac8 | 分支仍在（无工作树）；主回收未执行 |
| dsh-34f12d95-eb37 | local-branch | 71b8e82a42c13c423fba815b1fa00c6d58e0d26e | 分支仍在；工作树检出于 W1；主回收未执行 |
| dsh-712307ae-1487 | local-branch | 230dc6e03e0bd3828c9ce0902a548e32a808a039 | 分支仍在（无工作树）；主回收未执行 |
| dsh-7c6d851b-6c28 | local-branch | 34f9061c6aca9c4df7217ba3fa53c6b598ddc9f5 | 分支仍在；工作树检出于 W3；主回收未执行 |
| dsh-b59908da-36d8 | local-branch | ce82e525c481c3319a9a0f84cfa0e7e8edc6ee0d | 分支仍在；工作树检出于 W4；主回收未执行 |
| dsh-b9b2645b-2568 | local-branch | 230dc6e03e0bd3828c9ce0902a548e32a808a039 | 分支仍在；工作树检出于 W5；主回收未执行 |
| dsh-bf4c3105-6c56 | local-branch | 34f9061c6aca9c4df7217ba3fa53c6b598ddc9f5 | 分支仍在；工作树检出于 W6；主回收未执行 |
| feature/fix-ev-root-clobber-in-verb-test | local-branch | 52061ead8a60d33051c080b3a5749fc88c5308c1 | 分支仍在；工作树检出于 W7；远端同名 ref 已由 admit 删除 |
| feature/machine-pinning-guard | local-branch | f0a24373fdb32b96b190d583db98f097ae4682b0 | 分支仍在；工作树检出于 W2；远端同名 ref 已由 admit 删除 |
| origin/feature/fix-integration-evidence-integrity | remote-branch | 752923c7620b1d538322c4f178ea4d564de44300 | 远端 ref 仍在；主回收未执行（admit 未删远端） |
| origin/update-vision-add-article | remote-branch | 8f542a3e0928c42e1db8b3a5755e283c5a7828b7 | 远端 ref 仍在（2026-09-27 已并入）；主回收未执行 |
| `/root/.andops/worktrees/andops/feature/add-capability-unit-selection` | target-worktree | 5259e655e4de9afbd26fc140467b1b6027eee864 | 目标机 worktree 注册与目录均在；含未跟踪测试证据，**不可完全由 git 还原** |
| `/root/.andops/worktrees/andops/feature/add-concept-docs-norm` | target-worktree | 983bad991bf5ddcb528db712cf3ec1b9981d05f4 | 同上（未跟踪测试证据） |
| `/root/.andops/worktrees/andops/feature/add-g3-reverify-guidance` | target-worktree | 2702ed0f7d8d688b086aad4782c8d7efc170c85e | 同上（未跟踪测试证据） |
| `/root/.andops/worktrees/andops/feature/add-prose-style-norm` | target-worktree | 1998bd02c721fa1758ef22fe64e8c6e0f16b0d89 | 同上（未跟踪测试证据） |
| `/root/.andops/worktrees/andops/feature/add-runner-go-image` | target-worktree | 9fcff4817c699d8c381ff456e8b8fa0aa680ad70 | 目标机 worktree 注册与目录均在；仅已跟踪证据被改写，可由 git 还原 |
| `/root/.andops/worktrees/andops/feature/audit-qualify-admit-materials` | target-worktree | 0e9ccffd05fb95e4268c07124ff5914743563ada | 同上（未跟踪测试证据） |
| `/root/.andops/worktrees/andops/feature/converge-dev-notes-strata` | target-worktree | a9b2952b78efa5b627f8f757320dc80b41b21052 | 游离 HEAD 目标机 worktree；含未跟踪测试证据，**不可完全由 git 还原** |
| `/root/.andops/worktrees/andops/feature/define-andops-2x` | target-worktree | 8c90e024138fafb99ba425cb5a65d0d9835187a5 | 同上（未跟踪测试证据） |
| `/root/.andops/worktrees/andops/feature/define-audience-faces-converge-templates` | target-worktree | a07af17a3e7dae366de741ffb1ea02da1d981978 | 同上（未跟踪测试证据） |
| `/root/.andops/worktrees/andops/feature/enforce-branch-change-binding` | target-worktree | 279b7cf2083dbc5aa7ee2b798f9c403ecfb4d419 | 同上（未跟踪测试证据） |
| `/root/.andops/worktrees/andops/feature/fix-ev-root-clobber-in-verb-test` | target-worktree | 6965ddae7c467a66747861fbb6c285147fef42d9 | 同上；仅已跟踪证据被改写，可由 git 还原 |
| `/root/.andops/worktrees/andops/feature/fix-integration-evidence-integrity` | target-worktree | b510faf8f013ef054925350110128ff87d83f81f | 同上（未跟踪测试证据） |
| `/root/.andops/worktrees/andops/feature/fix-residue-and-merge-form` | target-worktree | ab3b79e45fc4659e39125b096f34e7927d2452d2 | 同上（未跟踪测试证据） |
| `/root/.andops/worktrees/andops/feature/fix-test-contract-audit-findings` | target-worktree | dc254a9bb3fbae10fd864806890665c52cb3e655 | 同上；仅已跟踪证据被改写，可由 git 还原 |
| `/root/.andops/worktrees/andops/feature/issue-ledger-redesign` | target-worktree | 97e6f5921bae9bd643e61acb2ef929370bf7127e | 同上；仅已跟踪证据被改写，可由 git 还原 |
| `/root/.andops/worktrees/andops/feature/machine-pinning-guard` | target-worktree | 44918771e526e921cda07ef30cfd7b433bf19698 | 同上；仅已跟踪证据被改写，可由 git 还原 |
| `/root/.andops/worktrees/andops/feature/rebind-andops-machine-101-temp` | target-worktree | d51a36cf741fbcaf1fdb673af4480983e6a99a04 | 同上；仅已跟踪证据被改写，可由 git 还原 |
| `/root/.andops/worktrees/andops/feature/restore-executor-quota-and-dash-idle-semantics` | target-worktree | 9d5b60729d201bf3894bb5c268dfb1e075974f41 | 同上（未跟踪测试证据） |
| `/root/.andops/worktrees/andops/issue-ledger-redesign` | target-worktree | 2cea432577da4af3c8a17262ae477b1116b600a5 | 同上（未跟踪测试证据） |

## 派生残留（无主）

> **契约小节**（`and-feature-discard` **丙档**候选来源）：集群侧对账发现的、归属分支**已合并或消亡**的派生对象。本 skill 只读枚举，[禁止] 直连集群执行变更。

- 对账（只读）：目标机 192.168.56.101 经 ssh 只读 `kubectl get ns` 枚举成功，观测状态 = **可达**（非未观测）。

| 对象 | 归属分支 | 判定依据 | 丢失清单摘要 |
|------|----------|----------|--------------|
| `andops-contract-guard-1794584246` | contract-guard-1794584246（无对应 git 分支） | 归属标注 `andops-ns-owner=contract-guard-1794584246`；本地与目标机分支台账均无该分支 → 分支消亡 | 空载：无 pod / pvc / deployment / service / job；仅默认 configmap |
| `andops-contract-guard-1794585707` | contract-guard-1794585707（无对应 git 分支） | 归属标注 `andops-ns-owner=contract-guard-1794585707`；分支台账无该分支 → 分支消亡 | 空载：无 pod / pvc / deployment / service / job |

- 未归类保守保留：`mynewapi-master`（前缀不属于本项目 `andops`，属其他项目租户），未列入回收候选。

## 动作结果（证据）

### 游离态固化（无条件）

| 目录 | 分支 | 提交 hash | 合并 master 同步 | 推送 |
|------|------|-----------|------------------|------|
| 无游离态对象 | - | - | - | - |

- 本轮 9 个 worktree 全部检出在具名分支上，无 detached 游离态；因此无固化动作。

### 清理审计（只读）

- 审计四项：① 本地工作树注册 / 目录 ② 本地分支 ③ 目标机工作树 ④ OpenCode 记录（N/A，dsh 无命令面）。
- 结果：7 个本地工作树、9 个本地分支、2 个远端分支、19 个目标机工作树均为**已合并且未收敛**，已逐条入「已合并载体残留（无主）」。
- 本 skill [禁止] 执行任何代码对象删除，上述对象的删除交 `and-feature-discard` 乙档。

### 环境回收（目标机分支派生对象）

| 对象 | 分支 | 目标机工作树 | ns | 镜像 tag |
|------|------|-------------|----|---------|
| 本轮不执行 | - | 未执行（交 and-feature-discard 乙档） | 未执行（交 and-feature-discard 丙档） | 本仓无应用镜像 tag |

### 应用制品 / 缓存占用（建议清理 · 人工确认）

| 命名空间 / 仓库 | tag 数 | 占用 | 活跃分支引用 | 建议 |
|-----------------|-------|------|-------------|------|
| andops/runner-go | 1（1.27） | 未测得（registry 未提供尺寸接口） | 2 个被测单位的 shared-runner 载体 | 保留（测试载体依赖） |
| andops/runner-node | 1（26） | 未测得 | 同上 | 保留 |
| andops/runner-python | 1（3.14） | 未测得 | 同上 | 保留 |

- 依据：registry 只读目录（`/v2/_catalog` 与 `/v2/andops/runner-*/tags/list`）+ 本 skill 分支台账。本仓为零工作负载项目，无应用镜像 tag。
- 清理前提：本 skill [禁止] 自动删；入口 `deploy.sh` 未暴露 `prune` 动词（现行动词：build / up / check / test / smoke / recycle），故本轮不执行清理并记账。
- 基础镜像预热不在本 skill 范围（归 and-feature-qualify / and-feature-admit）。

### 回收（会话闲置，recycle：回收沙箱会话，保留分支）

| 对象 | 沙箱 | 会话 | 分支(保留) |
|------|------|------|-----------|
| N/A（dsh 不支持 命令面） | - | - | - |

### 纯会话回收（master/游离会话，仅删会话）

| 类别 | 会话 | 闲置 | 结果 |
|------|------|------|------|
| N/A（dsh 不支持 命令面） | - | - | - |

### 会话明细（master 会话展开）

| 会话 | 状态 | 闲置 | 处置 |
|------|------|------|------|
| N/A（dsh 不支持 命令面） | - | - | - |

### 保留

| 对象 | 原因 |
|------|------|
| M | 执行入口自保护 |
| W8 / feature/retire-fallback-evidence-face | 未合并、迭代在飞（1/18），并发会话活跃；收口归 and-feature-qualify |
| andops/runner-go / runner-node / runner-python | 测试载体 shared-runner 依赖，非应用制品 |
| 目标机 `/root/.andops/worktrees/andops/master`（8305d88） | 部署工作区（入口使用），非分支派生残留；其未跟踪 `dev-notes/governance/*/evidence/` 为部署证据 |
| `norms/business/.andops-norms.json` | CLI 生成物（归 andops-cli），不承载人工改动，不计入可删判据 |

### 卡死

| 对象 | 原因 | 建议 |
|------|------|------|
| 无 | - | - |

### 异常

| 停止点 | 原因 |
|--------|------|
| 会话面 | N/A（dsh 不支持 命令面）；projectID 不可解析（`opencode` 命令不存在），会话闲置回收不适用 |
| 应用制品清理 | 入口未暴露 `prune` 动词，本轮不执行（记原因，不阻断） |
| 目标机工作树含未跟踪证据 | 不可完全由 git 还原，交 and-feature-discard 逐条复验后处置 |

## 附：盘点来源

- `and-worktree-audit` 本轮盘点报告：`dev-notes/analysis/20261114-worktree-audit-pre-tidy/report.md`（master tip 指纹见该报告头部）。
- 本报告的环境侧取数（本地 git 台账、目标机只读 `git worktree list` / `kubectl get ns`、registry 只读目录）与盘点报告同口径；如有冲突以本报告「已合并载体残留」列的逐条 SHA 为准（该列由本轮只读复验产出）。
- 口径差异（记因）：该盘点报告 #15 记「集群侧派生残留未观测（HOST=192.168.31.101 不可达）」；本轮按声明面 `.dsh/machines/101.env` 的 `HOST=192.168.56.101` 只读探测**可达**并完成 ns 对账。以本轮实测为准，盘点报告的未观测结论不沿用。
- 本轮盘点报告继续提交于 `fab637bd`；本报告基线 master tip 为 `fab637bd`（本报告提交后 tip 前进）。

## 图例

- 短把手：M = D:\code\andops；W1 = D:\code\andops\.agents\worktrees\dsh-34f12d95-eb37；W2 = D:\code\andops\.agents\worktrees\dsh-712307ae-1487；W3 = D:\code\andops\.agents\worktrees\dsh-7c6d851b-6c28；W4 = D:\code\andops\.agents\worktrees\dsh-b59908da-36d8；W5 = D:\code\andops\.agents\worktrees\dsh-b9b2645b-2568；W6 = D:\code\andops\.agents\worktrees\dsh-bf4c3105-6c56；W7 = D:\code\andops\.agents\worktrees\fix-integration-evidence-integrity；W8 = D:\code\andops\.agents\worktrees\retire-fallback-evidence-face
- 会话：N/A（dsh 不支持 命令面）
