---
name: aind-feature-discard
version: 0.4.3
description: "环境收敛的受控废弃（执行入口=master worktree，硬顺序在 aind-env-tidy 之后）：以最近一份 aind-env-tidy 治理报告为候选清单（稳定小节「候选对象（未合并）」+「派生残留（无主）」），逐个归纳主要内容与删除代价，交人挑选，逐对象复验实时状态后受控删除【未合并】的迭代对象（本地 worktree / 本地分支 / 远端分支 / 会话 / 目标机 分支派生）与回收【已合并对象的派生残留】（ns / 镜像 tag，仅经标准入口 recycle --ns --branch，git 对象不碰）。当需要废弃一个已判无价值且未合并的迭代、清理其分支与远端、回收无主派生残留时使用。反触发：已合并对象的 git 对象删除（走 aind-env-tidy / aind-feature-admit）、迭代退出主干（走 aind-feature-qualify / aind-feature-admit）、扫描盘点与环境看管（走 aind-env-tidy）、普通 git 操作。"
metadata:
  requires:
    bins: [git, python, opencode, openspec]
---

# aind-feature-discard 受控废弃（执行入口=master · 硬顺序于 aind-env-tidy 之后）

本 skill 是**受控废弃的实删唯一入口**：把「已判无价值且未合并」的迭代对象受控删除——候选 [必须] 来自**环境盘点报告**（`aind-worktree-audit`，in-flight + 残留 + ns/镜像）或 `aind-env-tidy` 报告 / 分支台账（C 类孤儿为主，带尖端 SHA） → 逐个归纳 → 人挑选 → 逐对象复验 → 受控删除 → 报告。`aind-env-tidy` 只归档与出候选批清单、**显式交接本 skill**，不执行实删（交接与闲置门判据见 `./norms/flow/governance-standards.md` §五 与本 skill 标准 §四）。候选报告带 `inventory_scope`（收窄口径）时 [必须] 沿用其遗漏口径，[禁止] 把收窄候选冒充全量结论。它是 `aind-env-tidy` 的**破坏性半边**：同 master 入口、共享对象与机械，但自带一条**独立红线**（逐对象人工授权）。

**执行入口 vs 操作对象**：执行入口 = **master worktree**；操作对象 = 候选清单中经人挑选的**未合并**对象（本地 worktree / 本地分支 / 远端分支 / 会话 / 目标机 分支派生（形态判据 `./norms/flow/AGENTS-deploy.md` §四），`git -C <目录>` 定向）与**已合并派生残留**（ns / 镜像 tag，仅经标准入口 `recycle --ns --branch` 回收，`git -C` 不适用）。

**标准权威源**：`references/discard-standards.md`（skill 内部唯一权威，随 skill 分发）。
**共享引擎**：`./skills/_shared/`（inventory / gate / classify，均只读判定）。

## 目标（终态，AI 判定）

候选清单中**经人授权**的未合并对象已受控删除（本地 + 远端 + 分支派生的按归属处置，归属判据 `./norms/flow/AGENTS-deploy.md` §四/§八）；**已合并派生残留**中经人授权的 ns / 镜像 tag 已受控回收（仅经入口）；已合并对象的 **git 对象**未被动过；产出废弃报告。

## 执行入口

**master worktree**；且 [必须] 存在本轮输入之一：分支台账（C 类孤儿，必带尖端 SHA）或 `aind-env-tidy` 治理报告（硬顺序，见 `references/discard-standards.md` §二）。

**模式**（`profile` / `action` 选择）：

| mode | 类型 | 线 | 路径 | 终态 | 门 | 契约 |
|------|------|----|------|------|----|------|
| `apply` | 流程 | 环境 | gate→destroy | 授权对象已删 | 人工/复验 | reclaim, safety |

- 执行入口判定权威表：`./skills/_shared/references/safety-redlines.md` §一（锚点域 `governance`）；本 skill 只保留下列入口细节，[禁止] 复述表内判据。
- **Step 0（入口自查）**：确认执行入口 = master worktree（`git branch --show-current` 输出 `master`，PWD 与 `git rev-parse --show-toplevel` 一致）；不符即停。
- [必须] 报告落 `entry_fingerprint`（`branch` / `worktree` / `host` / `session`；缺映射能力记 `N/A（宿主不支持会话映射）`，判据 `./base-definition.md` §七）。

## 入参

加载面零参数：调用方点名经本表参数传递；缺参数时 [必须] 显式声明作用范围（全量 / 点名）。

| 参数 | 必填 | 默认 | 类型 | 引擎绑定 | 缺席行为 |
|------|------|------|------|----------|----------|
| `报告` | 可选 | 自动定位（见 `references/discard-standards.md` §二） | 路径 | 不适用（无引擎消费面） | 取声明默认 |

- `报告`：候选来源（分支台账 C 类孤儿为主 + `aind-env-tidy` 报告作现场补充；均应带尖端 SHA）

- `apply` = 候选 → 归纳 → 人挑选 → 复验 → 删除；人未挑选的对象一律保留。


## 安全红线（永久 · 不随档位放宽）

- 执行入口为 **master worktree**；[禁止] 自主发现并删除——候选 [必须] 来自治理报告或分支台账（三源见下）。
- **已合并迭代载体 [禁止] 逐对象废弃**（甲档）；已归档会话按 §三「乙档形态」（批清单 + 一次授权）；迭代载体 / 残留二分与三档授权见 `references/discard-standards.md` §五。
- [必须] **人工授权**（对象 + 理由）：未合并对象逐对象授权；已归档会话（前置已归档 + 代码工作已入 git）批清单 + 一次授权；删除前展示**丢失清单**。
- [必须] **远端**删除单独确认（本地先行、远端后置）。
- 强制删除（`-D` / `--force` / `push --delete`）[必须] 仅用于**经授权的未合并对象**；[禁止] 删除**当前会话**所在的 worktree。
- 共享安全地板（不可逆动作 / 删除判据 / 破坏性红线）见 `./skills/_shared/references/safety-redlines.md`（正文唯一权威，本文件不复述）；运行时基础定义见 `./skills/_shared/references/base-definition.md`。

## 需要做的事（义务）

- **[门禁]** 执行入口按 `./skills/_shared/references/closeout-orchestration.md` §一 执行；本 skill 另有输入门槛：[必须] 存在本轮输入之一——`aind-env-tidy` 治理报告 / `aind-feature-admit` 收口报告的未收敛项 / 分支台账（三者皆无 → 停、提示先跑 `aind-env-tidy` 或出分支台账）。
- **[义务]** 读报告候选（六稳定小节的取法与优先级以 `references/discard-standards.md` §二 / §三 为唯一权威；报告 = 菜单，非通行证）。
- **[义务]** 逐个归纳：**主要内容** + **删除会丢什么**（丢失清单）+ 是否已被 master 取代。
- **[义务]** 交人**逐对象挑选**（授权对象 + 理由）。
- **[义务]** 删前**逐对象复验实时状态**；与报告不符 → 停、重报。
- **[义务]** 受控删除：乙档的已合并迭代载体 [必须] 按 `./skills/_shared/references/safety-redlines.md` §三 判通道——**通道 1** 已干净直删、**通道 2** 逐件取证（`path | blob | proof`）后白名单 `git clean -fd --` / `git restore --` 再删、**通道 3** 含不可还原件方进甲档逐对象授权；[禁止] 以「有未跟踪件」为由一律判「不应删」（该旧口径已在 change `closeout-reclaim-channel` 废止）。步骤与归属见 `references/discard-standards.md` §四 / §五。
- **[义务]** 报告落盘（总览先落、结果补落）。
- **[义务]** 运行末提交并推送本轮废弃报告（见 `references/discard-standards.md` §六）。

## 停止（目标塌）

非 master / 无 `aind-env-tidy` 报告 / 单个对象复验不一致 / git 写失败 / 调用者中断。其余记账 + 继续。

## 标准驱动

- 引用基准：AINDops 仓库根（`norms/...` 按仓库根解析）。

- 本 skill 专属（候选来源与报告定位、报告=菜单口径、逐对象复验规则、对象清单与删除序列、远端单独确认、当前会话排除、报告要求）[必须] 运行时引用 `references/discard-standards.md`（skill 内部唯一权威）。
- 文档层分工见 `./skills/_shared/references/closeout-orchestration.md` §四。
- 生命周期契约 [必须] 运行时引用 `./skills/_shared/references/lifecycle-object-contract.md`（A/B/C 唯一权威）：本 skill 只承担 `discard` 阶段 `delete` 动作——经人授权的孤儿 / 未合并 `ephemeral` 对象；[禁止] 碰 `durable` / `released`；只读 C 实例表。

## 反触发

- 已合并对象的 **git 对象**删除（分支 / worktree）/ 环境看管 / 扫描盘点 / 会话闲置回收 → `aind-env-tidy`（合并后的分支删除归 `aind-feature-admit`），不在本 skill 范围。
- 迭代退出主干（做完并入）→ `aind-feature-qualify` / `aind-feature-admit`，不在本 skill 范围。
- 在途迭代主动放弃（人指名、未合并且在途）→ `aind-feature-abandon`；本 skill 只接候选驱动的孤儿 / 残留，[禁止] 接点名单。
- 普通 git 操作（改文件、rebase 等）不涉及废弃 → 不触发本 skill。
- 非当前项目（其他 projectID）的对象 → 不处理。

## 与共享模块的协作边界

- 与共享模块的分工矩阵见 `./skills/_shared/references/closeout-orchestration.md` §五；盘点经 `./skills/_shared/`（只读），本 skill 负责编排、归纳、人交互、写操作执行与报告。
- 契约文档：`./skills/_shared/references/`（inventory / gate / classify）。
