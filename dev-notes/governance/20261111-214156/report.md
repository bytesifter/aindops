# 受控废弃报告 20261111-214156

- 时间：2026-11-11 21:41:56
- 应用：3381949a6a784e6d7ad92b28025c45963eec03d0
- 执行入口：M（`D:/code/andops`，master 分支）
- 受众面：人读面 = 要点 / 候选归纳 / 保留停 / 图例；交接面 = `## 候选对象（未合并）` + `## 派生残留（无主）`；机器读面 = 无
- 操作档（profile）：apply
- 废弃标准版本：references/discard-standards.md v1.5
- 候选来源：分支台账 C 类（A=115 / B=0 / C=2，`evidence/branch-ledger-C.json`）+ `and-env-tidy` 报告 `dev-notes/governance/20261111-213115/report.md`

## 要点（先看这里）

- 候选 22 个：未合并分支 1（`feature/hidden-harbor-rescue`，本地 + 远端各一条 ref）+ 已合并派生残留 ns 21 个。
- 已授权并完成：C1 本地分支与远端分支已删除（尖端 `25a328b0`）；21 个 ns 的入口回收 **21/21 未执行**（入口报「引用快照采集失败，全停」，rc=2），保留待下一轮。
- 需要你处理：入口 `recycle` 快照采集缺陷需修（否则派生残留无法回收）；其余无。

## 候选对象（未合并）

> **契约小节**（`and-feature-discard` 候选来源；取自 `and-env-tidy` 报告稳定小节）：所有**未合并 master** 的对象。[禁止] 随人读层重排改名或改列语义。

| 对象 | 类型 | change | 未合并原因 |
|------|------|--------|-----------|
| feature/hidden-harbor-rescue | branch（本地 + 远端） | define-audience-faces-converge-templates（已归档） | 待合并门禁判定；实为已归档 change 的历史副本 |

## 废弃候选（逐个归纳 + 丢失清单）

### C1：feature/hidden-harbor-rescue（本地分支 + 远端分支）

- **主要内容**：尖端 `25a328b0`；2 个提交（`125871a` 固化提交、`25a328b` 同步 master 的合并提交）。固化提交只新增 `openspec/changes/define-audience-faces-converge-templates/` 四件套（`.openspec.yaml` / `design.md` / `proposal.md` / `tasks.md`，191 行），来自 2026-11-09 一个**无会话**的游离 worktree（`and-env-tidy` 20261109-104227 轮固化）。无本地工作树现场；OpenCode 会话面不可得（N/A）。
- **是否已被 master 取代**：**是**。同名 change 已于 2026-11-09 归档进 master（`openspec/changes/archive/2026-11-09-define-audience-faces-converge-templates/`）；分支四文件中 3 个与归档版**逐字节相同**，唯一差异 `tasks.md` 是**实施前草稿**（全部 `[ ]`，归档版全 `[x]`）。
- **丢失清单**：
  - 未入 master 的提交：1 个（`125871a`；`25a328b` 为 master→branch 同步，无独立内容）；
  - 本地分支 ref：`feature/hidden-harbor-rescue` → `25a328b0`；
  - 远端分支 ref：`origin/feature/hidden-harbor-rescue` → `25a328b0`（删除不可回滚，SHA 为唯一还原线索）；
  - 未跟踪文件：无（无本地工作树）；
  - 分支派生：目标机工作树 **0**（`git worktree list` 无）、ns **0**（集群枚举无 hidden 相关）、镜像 tag **未观测**（registry 画像未提供）；
  - 会话：0（OpenCode 面 N/A）。

### 派生残留 ns（21 个，已合并对象的派生残留，仅经入口回收）

- **归属与判定**：均带归属标注（`andops-ns-owner`）；归属分支均已合并或消亡。`andops-master` 为现役执行面，不在候选。
- **族 1：contract 派生 ns（18 个，归属分支已消亡）**——`andops-contract-iterd-1794141062/1794147640/1794149640/1794215056/1794215315/1794294796/1794303826/1794353553/1794354167`、`andops-contract-iterm-1794141078/1794147649/1794149655/1794215217/1794215472/1794294810/1794303835/1794353565/1794354184`。数据载体（只读实测）：每 ns 1 个已完成 Job；其中 8 个 ns 各有 1 个 Completed pod、10 个 ns pod=0；**PVC 0 / helm release 0**；镜像 tag 未观测。
- **族 2：feature 派生 ns（3 个）**——`andops-feature-add-dsh-target`（owner `feature/add-dsh-target`，已合并；Job 1 / pod 1）、`andops-feature-fill-concept-doc-norm-gaps`（owner 分支消亡；Job 3 / pod 3）、`andops-feature-record-known-issues`（owner `feature/record-known-issues`，已合并；Job 12 / pod 12）。三者 **PVC 0 / helm release 0**；镜像 tag 未观测。
- **丢失清单（族级）**：ns 本身与其内 Job / Completed pod（测试执行残迹，无未完成 Job）、PVC 0、helm release 0；镜像 tag 未观测（registry 画像未提供）。回收路径仅经标准入口 `recycle --env test --ns <ns> --branch <归属分支>`（显式指认形态、幂等）。

## 派生残留（无主）

> **契约小节**（`and-feature-discard` 第二候选来源；取自 `and-env-tidy` 报告同节）。[禁止] 随人读层重排改名或改列语义。

| 对象 | 归属分支 | 判定依据 | 丢失清单摘要 |
|------|----------|----------|--------------|
| ns `andops-contract-iterd-1794141062` | contract-iterd-1794141062 | 分支消亡 | Job 1 / pod 0 / PVC 0 |
| ns `andops-contract-iterd-1794147640` | contract-iterd-1794147640 | 分支消亡 | Job 1 / pod 0 / PVC 0 |
| ns `andops-contract-iterd-1794149640` | contract-iterd-1794149640 | 分支消亡 | Job 1 / pod 0 / PVC 0 |
| ns `andops-contract-iterd-1794215056` | contract-iterd-1794215056 | 分支消亡 | Job 1 / pod 0 / PVC 0 |
| ns `andops-contract-iterd-1794215315` | contract-iterd-1794215315 | 分支消亡 | Job 1 / pod 0 / PVC 0 |
| ns `andops-contract-iterd-1794294796` | contract-iterd-1794294796 | 分支消亡 | Job 1 / pod 1 / PVC 0 |
| ns `andops-contract-iterd-1794303826` | contract-iterd-1794303826 | 分支消亡 | Job 1 / pod 1 / PVC 0 |
| ns `andops-contract-iterd-1794353553` | contract-iterd-1794353553 | 分支消亡 | Job 1 / pod 1 / PVC 0 |
| ns `andops-contract-iterd-1794354167` | contract-iterd-1794354167 | 分支消亡 | Job 1 / pod 1 / PVC 0 |
| ns `andops-contract-iterm-1794141078` | contract-iterm-1794141078 | 分支消亡 | Job 1 / pod 0 / PVC 0 |
| ns `andops-contract-iterm-1794147649` | contract-iterm-1794147649 | 分支消亡 | Job 1 / pod 0 / PVC 0 |
| ns `andops-contract-iterm-1794149655` | contract-iterm-1794149655 | 分支消亡 | Job 1 / pod 0 / PVC 0 |
| ns `andops-contract-iterm-1794215217` | contract-iterm-1794215217 | 分支消亡 | Job 1 / pod 0 / PVC 0 |
| ns `andops-contract-iterm-1794215472` | contract-iterm-1794215472 | 分支消亡 | Job 1 / pod 0 / PVC 0 |
| ns `andops-contract-iterm-1794294810` | contract-iterm-1794294810 | 分支消亡 | Job 1 / pod 1 / PVC 0 |
| ns `andops-contract-iterm-1794303835` | contract-iterm-1794303835 | 分支消亡 | Job 1 / pod 1 / PVC 0 |
| ns `andops-contract-iterm-1794353565` | contract-iterm-1794353565 | 分支消亡 | Job 1 / pod 1 / PVC 0 |
| ns `andops-contract-iterm-1794354184` | contract-iterm-1794354184 | 分支消亡 | Job 1 / pod 1 / PVC 0 |
| ns `andops-feature-add-dsh-target` | feature/add-dsh-target | 已合并 | Job 1 / pod 1 / PVC 0 |
| ns `andops-feature-fill-concept-doc-norm-gaps` | feature/fill-concept-doc-norm-gaps | 分支消亡 | Job 3 / pod 3 / PVC 0 |
| ns `andops-feature-record-known-issues` | feature/record-known-issues | 已合并 | Job 12 / pod 12 / PVC 0 |

## 授权与丢弃结果

### 授权

| 候选 | 授权 | 理由 |
|------|------|------|
| C1 `feature/hidden-harbor-rescue` | 是（本地 + 远端；远端单独确认后执行） | 「3 天前的 feature」历史游离副本，内容已被 master 归档版取代 |
| 派生残留 ns ×21（18 contract + 3 feature） | 是（全选） | 归属分支已合并 / 消亡的派生残留 |

### 丢弃结果

| 对象 | 动作 | 结果 |
|------|------|------|
| C1 本地分支 `feature/hidden-harbor-rescue` | `git branch -D`（已授权未合并对象） | 已删除（`25a328b0`） |
| C1 远端分支 `origin/feature/hidden-harbor-rescue` | `git push origin --delete`（单独确认后） | 已删除（`25a328b0`；远端现无该 ref） |
| C1 本地 / 目标机 worktree | — | 无（不适用） |
| C1 分支派生（ns / 镜像 tag） | — | ns 无；镜像 tag 未观测（registry 画像未提供） |
| ns ×21 | 入口 `recycle --env test --ns <ns> --branch <归属分支>` | **未执行（21/21）**——入口 rc=2「快照全停：引用快照采集失败（七类负载声明未取全，全停：一个对象都不删）」；未删除任何对象 |

### 复验记录（删前）

- C1：本地 / 远端 ref 均存在且 sha = `25a328b0`；`merged_to_master=false`；无 worktree checkout；远端 sha 未变 → 一致。
- ns ×21：全部仍存在；归属标注（`andops-ns-owner`）与报告归属分支逐条一致；归属分支均未复活为活迭代 → 一致。

## 保留 / 停

| 对象 | 状态 | 原因 / 下一步 |
|------|------|--------------|
| ns ×21（18 contract + 3 feature） | **已授权 · 保留** | 入口 `recycle` 快照采集失败（rc=2），未删除；留待下一轮 `and-feature-discard` 复验后经入口重驱 |
| `andops-master` | 保留 | 现役集成验证执行面，不属候选 |
| A 类 115 条远端已合并 `feature/*` 分支 | 不处置 | 已合并对象的 git 载体归 `and-env-tidy` / `and-feature-admit`，不在本 skill 范围（分支台账 C 类为 2，本 skill 只消费 C 类） |

## 异常

| 停止点 | 原因 |
|--------|------|
| 派生残留回收（ns） | 入口 `recycle` 对 21/21 对象返回 rc=2「快照全停：引用快照采集失败（七类负载声明未取全，全停：一个对象都不删）」；按「记账 + 继续」处理，未以直连集群替代 |

## 图例

- 短把手：M = `D:/code/andops`（master worktree，本轮执行入口）。
- 候选编号：C1 = `feature/hidden-harbor-rescue`；派生残留按族（contract / feature）与 ns 名逐条列于契约小节。
