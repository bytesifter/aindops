# worktree 环境治理报告 20261111-213115

- 时间：2026-11-11 21:31:29
- 应用：3381949a6a784e6d7ad92b28025c45963eec03d0
- 执行入口：M（`D:/code/andops`，master 分支）
- 受众面：人读面 = 要点/总览/残区/图例；交接面 = 候选对象（未合并）+ 派生残留（无主）；机器读面 = 无
- 操作档（profile）：apply
- 环境看管规范版本：references/governance-standards.md v2.2
- 会话闲置阈值：2 天（`.dsh/andops.yaml` 的 `skills.and-env-tidy.idle_days`）

## 要点（先看这里）

- 需要你处理：3 项 — ① 本地工作树删除在 dsh 宿主无 OpenCode `DELETE /api/worktree` 等价受控入口，W1 / W2 只能保留；② 集群侧 21 个派生残留 ns 待 `and-feature-discard` 经入口回收；③ 目标机 12 个历史工作树带未跟踪测试证据，git 拒绝移除（无 `--force`），需人工确认后按废弃 / 入口流程处置。
- 本轮动作：清理分支 7（含 2 条上游误拒序列）；清理目标机工作树 1（add-dsh-target）；回收 0（会话面 N/A）；应用制品 / 缓存占用画像未提供，未分析。
- 未完成 / 异常：会话面与 OpenCode 盘面不可得（dsh 宿主 N/A）· `recycle` 未执行（ns 残留交 discard）· master 工作区 12 个文件仅 CRLF 行尾差异（非实质改动）。

## 总览（一行一会话）

> 会话面不可得（`opencode` 命令不可用，`session_source=api+cli-failed`），本表按 worktree 立目；「会话」列统一记「（无会话）」。

| 会话 | worktree | branch | changes | 状态 | 处置 |
|------|----------|--------|---------|------|------|
| （无会话） | M | master | [add-dsh-state-reader:in-progress / closeout-chain-gaps:in-progress] | -（自保护） | 保留（执行入口；工作区仅 CRLF 差异） |
| （无会话） | W1 | feature/add-dsh-target | [add-dsh-target:complete] | - | 清理（已合并 + 干净；worktree 删除 N/A，分支待 worktree 释放） |
| （无会话） | W2 | feature/record-known-issues | [record-known-issues:complete / backfill-known-issues:complete / migrate-self-host-face-to-dsh:complete] | - | 清理（已合并 + 干净；worktree 删除 N/A，分支待 worktree 释放） |

## 残区（无会话对象）

| 对象类型 | 对象 | worktree | branch | 说明 |
|----------|------|----------|--------|------|
| branch | add-dsh-target | - | add-dsh-target | 无会话残留；已合并 master，可删 |
| branch | dsh-607331c0-7fd4 | - | dsh-607331c0-7fd4 | 无会话残留；已合并 master，可删 |
| branch | dsh-6f504e5d-f87b | - | dsh-6f504e5d-f87b | 无会话残留；已合并 master，可删 |
| branch | dsh-e21f8817-82b4 | - | dsh-e21f8817-82b4 | 无会话残留；已合并 master，可删 |
| branch | dsh-7ece9a84-46de | - | dsh-7ece9a84-46de | 无会话残留；已合并 master，可删（worktree 已 checkout 另一分支） |
| branch | feature/add-host-clean-skill | - | feature/add-host-clean-skill | 无会话残留；已合并 master，可删（带 upstream，需先去误因） |
| branch | feature/extract-verification-pipeline-contract | - | feature/extract-verification-pipeline-contract | 无会话残留；已合并 master，可删（带 upstream，需先去误因） |

## 候选对象（未合并）

> **契约小节**（`and-feature-discard` 候选来源）：所有**未合并 master** 的对象。[禁止] 随人读层重排改名或改列语义。

| 对象 | 类型 | change | 未合并原因 |
|------|------|--------|-----------|
| feature/hidden-harbor-rescue | branch | define-audience-faces-converge-templates（孤儿，已归档旧副本） | 待合并门禁判定；实为已归档 change 的历史副本，建议按废弃流程回收 |

## 派生残留（无主）

> **契约小节**（`and-feature-discard` 第二候选来源）：集群侧对账发现的、归属分支**已合并或消亡**的派生对象（ns / 镜像 tag）。[禁止] 随人读层重排改名或改列语义。与「应用制品 / 缓存占用」节分工：本节由 **ns 归属标注 × 分支台账**驱动（判归属），后者由 **registry 占用画像**驱动（析容量）。

| 对象 | 归属分支 | 判定依据 | 丢失清单摘要 |
|------|----------|----------|--------------|
| ns `andops-contract-iterd-1794141062` | contract-iterd-1794141062 | 分支消亡（本地 / 远端台账均无） | 待 `and-feature-discard` 逐对象授权时展示 |
| ns `andops-contract-iterd-1794147640` | contract-iterd-1794147640 | 分支消亡 | 待展示 |
| ns `andops-contract-iterd-1794149640` | contract-iterd-1794149640 | 分支消亡 | 待展示 |
| ns `andops-contract-iterd-1794215056` | contract-iterd-1794215056 | 分支消亡 | 待展示 |
| ns `andops-contract-iterd-1794215315` | contract-iterd-1794215315 | 分支消亡 | 待展示 |
| ns `andops-contract-iterd-1794294796` | contract-iterd-1794294796 | 分支消亡 | 待展示 |
| ns `andops-contract-iterd-1794303826` | contract-iterd-1794303826 | 分支消亡 | 待展示 |
| ns `andops-contract-iterd-1794353553` | contract-iterd-1794353553 | 分支消亡 | 待展示 |
| ns `andops-contract-iterd-1794354167` | contract-iterd-1794354167 | 分支消亡 | 待展示 |
| ns `andops-contract-iterm-1794141078` | contract-iterm-1794141078 | 分支消亡 | 待展示 |
| ns `andops-contract-iterm-1794147649` | contract-iterm-1794147649 | 分支消亡 | 待展示 |
| ns `andops-contract-iterm-1794149655` | contract-iterm-1794149655 | 分支消亡 | 待展示 |
| ns `andops-contract-iterm-1794215217` | contract-iterm-1794215217 | 分支消亡 | 待展示 |
| ns `andops-contract-iterm-1794215472` | contract-iterm-1794215472 | 分支消亡 | 待展示 |
| ns `andops-contract-iterm-1794294810` | contract-iterm-1794294810 | 分支消亡 | 待展示 |
| ns `andops-contract-iterm-1794303835` | contract-iterm-1794303835 | 分支消亡 | 待展示 |
| ns `andops-contract-iterm-1794353565` | contract-iterm-1794353565 | 分支消亡 | 待展示 |
| ns `andops-contract-iterm-1794354184` | contract-iterm-1794354184 | 分支消亡 | 待展示 |
| ns `andops-feature-add-dsh-target` | feature/add-dsh-target | 已合并（本轮台账 merged=true） | 待展示 |
| ns `andops-feature-fill-concept-doc-norm-gaps` | feature/fill-concept-doc-norm-gaps | 分支消亡 | 待展示 |
| ns `andops-feature-record-known-issues` | feature/record-known-issues | 已合并（2026-11-11 准入轮；当轮 `recycle` 全停） | 待展示 |

- 有主保留：`andops-master`（归属 master，当前集成验证执行面，保留）。
- 未归类：无（扫描面仅 `andops*` / `contract*`；其它前缀未动）。

## 动作结果（证据）

### 游离态固化（无条件）

| 目录 | 分支 | 提交 hash | 合并 master 同步 | 推送 |
|------|------|-----------|------------------|------|
| — | — | — | — | — |

- 本轮无游离态（detached）对象；W1 / W2 均为 feature 态，固化不归本 skill。

### 清理（代码终端态：已合并+干净+非 in-progress）

| 对象类型 | 标识 | 结果 |
|----------|------|------|
| branch | add-dsh-target | 已删除（`-d` 通过；无 upstream） |
| branch | dsh-607331c0-7fd4 | 已删除 |
| branch | dsh-6f504e5d-f87b | 已删除 |
| branch | dsh-e21f8817-82b4 | 已删除 |
| branch | dsh-7ece9a84-46de | 已删除 |
| branch | feature/add-host-clean-skill | 已删除（先 `--unset-upstream` 去误拒，`-d` 把关通过） |
| branch | feature/extract-verification-pipeline-contract | 已删除（同上） |
| worktree | W1（feature/add-dsh-target） | 删除被拒（dsh 宿主无 OpenCode `DELETE /api/worktree` 等价受控入口，N/A；工作区干净、已合并） |
| worktree | W2（feature/record-known-issues） | 删除被拒（同上；工作区干净、已合并） |
| session | — | 会话面不可得（`opencode` 命令不可用），N/A |

### 环境回收（目标机分支派生对象）

| 对象 | 分支 | 目标机工作树 | ns | 镜像 tag |
|------|-----------|-------------|----|---------|
| W1 | feature/add-dsh-target | 已移除（`worktree remove` rc=0，无 `--force`） | 未回收（残留，交 discard） | 未观测（registry 画像未提供） |
| W2 | feature/record-known-issues | 已移除（2026-11-11 准入轮 `git worktree remove` rc=0；本轮审计已不在列） | 未回收（准入轮 `recycle` 全停，残留交 discard） | 未观测 |

- 目标机 12 个历史工作树（add-capability-unit-selection / add-concept-docs-norm / add-g3-reverify-guidance / add-prose-style-norm / add-runner-go-image / audit-qualify-admit-materials / converge-dev-notes-strata / define-audience-faces-converge-templates / enforce-branch-change-binding / fix-test-contract-audit-findings / rebind-andops-machine-101-temp / restore-executor-quota-and-dash-idle-semantics）带未跟踪 / 已修改的测试证据，`worktree remove` 被 git 拒绝，按红线 [禁止] `--force`，保留并交人工确认处置。
- `andops-master` 为集成验证执行面，保留。

### 应用制品 / 缓存占用（建议清理 · 人工确认）

| 命名空间 / 仓库 | tag 数 | 占用 | 活跃分支引用 | 建议 |
|-----------------|-------|------|-------------|------|
| — | — | — | — | 未提供 registry 占用画像（机器岗线下），本轮未分析 |

- 依据：机器岗提供的 registry 占用画像（线下）+ 本 skill 自身分支台账。
- [必须] 本 skill **不自动删**；人工从本报告确认后，经入口 `prune` 执行。本仓入口当前未暴露 `prune` 动词（`deploy.sh --help` 仅 build / up / check / test / smoke / recycle / wait），记原因。

### 回收（会话闲置, recycle：回收沙箱会话, 保留分支）

| 对象 | 沙箱 | 会话 | 分支(保留) |
|------|------|------|-----------|
| — | — | — | 会话面不可得（N/A） |

### 纯会话回收（master/游离会话, 仅删会话）

| 类别 | 会话 | 闲置 | 结果 |
|------|------|------|------|
| — | — | — | 会话面不可得（N/A） |

### 会话明细（master 会话展开）

| 会话 | 状态 | 闲置 | 处置 |
|------|------|------|------|
| — | — | — | 会话面不可得（`session_source=api+cli-failed`，N/A） |

### 保留

| 对象 | 原因 |
|------|------|
| M（master） | 执行入口自保护；工作区仅 CRLF 行尾差异（`git diff --ignore-cr-at-eol` 为空，非实质改动） |
| W1 / W2 | 代码已合并 + 干净，但本地工作树删除无受控入口（N/A） |
| feature/hidden-harbor-rescue | 未合并，待合并门禁判定（候选交 discard） |
| feature/add-dsh-target / feature/record-known-issues | 分支被工作树 checkout，删除前提不成立 |
| change iteration-as-declared-unit / add-dsh-target | complete 且分支已合并，**归档就绪**（归 and-feature-admit，本 skill 不归档） |
| change closeout-chain-gaps / add-dsh-state-reader | in-progress，关联分支不清理 |

### 卡死

| 对象 | 原因 | 建议 |
|------|------|------|
| 目标机 12 个历史工作树 | 带未跟踪 / 已修改测试证据，`worktree remove` 被拒（未用 `--force`） | 人工确认后经废弃 / 入口流程处置；或由 `and-feature-discard` 逐对象授权 |

### 异常

| 停止点 | 原因 |
|--------|------|
| 盘点（会话 / 工作树面） | `opencode` 命令不可用：`session_source=api+cli-failed`、`worktree_source=db-failed`；dsh 宿主无 OpenCode 等价盘面，记 N/A |
| 清理（本地工作树） | dsh 宿主无 `DELETE /api/worktree` 受控入口，W1 / W2 保留（`git worktree remove` 为红线禁止原语） |
| 环境回收（ns） | 未执行 `recycle`（准入轮已报「引用快照采集失败，全停」；残留交 `and-feature-discard` 经入口回收） |
| 应用制品 | registry 占用画像未提供；入口未暴露 `prune`，未执行 |
| 工作区 | master 12 个文件仅有 CRLF 行尾差异（非本轮产物），未提交 |

## 图例

- 短把手：M = `D:/code/andops`（master worktree，本轮执行入口）；W1 = `D:/code/andops/.agents/worktrees/add-dsh-target`；W2 = `D:/code/andops/.agents/worktrees/dsh-7ece9a84-46de`。
