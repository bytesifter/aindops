# worktree-governance Specification

## Purpose

项目级 worktree 治理 skill 的行为契约（双信号模型）：以项目为锚点盘点关联 change/worktree/分支/会话，总览先行（看清）再快速处理；代码对象（分支/worktree）由 git 状态驱动（已合并+干净=终端态），会话对象由会话闲置时间驱动（对话内容 git 不可见，闲置>15 天=无新内容代理）；固化无条件、合并 feature→master 划出、git 拒绝即停、报告落盘。

## Requirements

### Requirement: 项目治理锚点与范围

治理 skill SHALL 以项目（当前会话 projectID）为治理锚点，一次盘点关联四类对象——openspec change、feature 分支、worktree、会话。skill SHALL 只处理当前项目内对象，SHALL NOT 处理其他 projectID 的会话、worktree 或分支。

#### Scenario: 项目级盘点

- **WHEN** 治理流程开始
- **THEN** skill SHALL 自动盘点当前项目 change/分支/worktree/会话，无需调用者提供清单

#### Scenario: 不处理其他项目

- **WHEN** 盘点对象
- **THEN** 仅纳入当前 projectID 下对象，其他项目对象 SHALL NOT 被列出或处置

### Requirement: master worktree 执行入口

治理 skill SHALL 仅当当前会话 checkout 在 master 分支时执行；非 master 会话 SHALL 拒绝并说明。清理类操作在 master worktree 执行，固化类操作经 `git -C <目标目录>` 定向。master worktree 工作区默认 SHALL NOT 被修改，唯一例外是「master 工作区提交」需求定义的提交链（先落盘报告 → add -A → commit → push），该例外 SHALL 仅在 master 工作区脏且满足提交条件时触发。master worktree 目录自身始终自保护，SHALL NOT 被清理。

#### Scenario: 在 master worktree 中执行

- **WHEN** 当前会话 checkout 在 master 分支
- **THEN** 门禁通过，SHALL 执行完整治理流程

#### Scenario: 非 master 会话被拒

- **WHEN** 当前会话不在 master 分支（feature 或游离态）
- **THEN** skill SHALL 拒绝执行并说明原因

#### Scenario: master 工作区提交为唯一修改例外

- **WHEN** master 工作区脏且满足「master 工作区提交」需求的条件
- **THEN** skill SHALL 通过提交链修改 master 工作区（提交代码），master worktree 目录自身仍自保护不被清理

### Requirement: 项目全量盘点与对象关联

治理 skill SHALL 盘点四类对象并建立关联：openspec change（`openspec list --json`，含状态）、feature 分支（含 merged_to_master）、worktree（含 dirty/detached/in_merge）、会话（**含 time_updated 最后活动时间**）。SHALL 建立 change↔分支（命名 feature/<change>）、分支↔worktree（checkout）、worktree↔会话（location）映射与孤儿区。

#### Scenario: 关联 change 与分支

- **WHEN** 项目存在 openspec change 与同名 feature 分支
- **THEN** skill SHALL 将二者关联，change 状态作为「做完没」判据

#### Scenario: 会话含最后活动时间

- **WHEN** 盘点会话
- **THEN** 会话清单 SHALL 携带 `time_updated`，供会话闲置判定使用

### Requirement: 项目总览先行（看清）

治理 skill SHALL 在处置前先产出只读项目总览：每 change/对象一行（状态摘要 + 建议动作），覆盖四类对象并附孤儿区；状态摘要 SHALL 含 change 状态、分支合并状态、沙箱状态、**会话闲置状态**。总览 SHALL 不修改任何对象。

#### Scenario: 输出项目总览

- **WHEN** 治理进入总览阶段
- **THEN** skill SHALL 输出每 change/对象的状态摘要（change/合并/沙箱/会话闲置）与建议动作

#### Scenario: 总览含孤儿区与会话状态

- **WHEN** 存在孤儿对象或会话闲置超阈值
- **THEN** skill SHALL 在总览标注孤儿与「会话闲置」状态

### Requirement: 双信号驱动模型

治理 skill SHALL 以双信号驱动处置：**代码对象**（分支/worktree）由 git 状态驱动（已合并 master + 工作区干净 = 代码终端态），**会话对象**由会话闲置时间驱动（`time_updated` 距今超过 `session_idle_days` = 会话过期）。会话对话内容对 git 不可见，闲置时间是其「无新内容」的代理信号；git 状态不足以证明会话无新内容。

#### Scenario: git 状态驱动代码对象

- **WHEN** 分支已合并 master 且工作区干净且 change 非 in-progress
- **THEN** 代码对象按终端态处理（删分支+worktree），SHALL NOT 等待会话闲置

#### Scenario: 闲置时间驱动会话对象

- **WHEN** 会话 `time_updated` 距今超过 `session_idle_days`
- **THEN** 会话视为过期，进入回收判定；活跃会话（阈值内）SHALL 保留

### Requirement: change 状态门控处置

治理 skill SHALL 以 change 状态门控**分支**处置：change in-progress → 其关联分支 SHALL NOT 清理（迭代在飞）；complete/archived → 分支可进入终端态/待合并判定。孤儿对象（无 change）按代码状态判定（已合并=完成可清理，未合并=待合并保留）。

#### Scenario: in-progress 分支保留

- **WHEN** 某 change in-progress，即使其分支已合并 master
- **THEN** 该分支 SHALL 保留，报告「迭代在飞」

#### Scenario: 孤儿已合并分支可清理

- **WHEN** 孤儿分支已合并 master 且干净
- **THEN** 代码对象按终端态清理（删分支+worktree），会话仍按闲置判定

### Requirement: 固化逻辑（无条件）

治理 skill SHALL 对「游离态或 feature 分支 + 有未提交工作（或游离态有未入主干提交）」的对象执行固化链：提交 → 游离态落分支（`git -C <目录> switch -c feature/<候选名>`）→ 合并 master→feature 同步 → 推送。固化 SHALL **无条件执行**（有可固化内容即固化，每次治理都做），SHALL NOT 等待会话过期或 change 状态；游离态视为 feature 前置状态，落分支是核心动作。

#### Scenario: 孤儿工作无条件固化

- **WHEN** 某游离 worktree 有未提交工作（即使会话活跃）
- **THEN** skill SHALL 无条件执行固化链（提交/落分支/同步/推送），不等过期

#### Scenario: 已有分支固化

- **WHEN** 某 feature worktree 有未提交工作
- **THEN** skill SHALL 跳过落分支，直接提交 → 合并 master 同步 → 推送

### Requirement: 代码对象终端态清理

治理 skill SHALL 对「分支已合并 master + 工作区干净 + change 非 in-progress（或孤儿已合并）」的代码对象执行清理：删 worktree（如有）+ `git branch -d <分支>`。git 状态足以判定代码终端态，SHALL NOT 因会话未闲置而推迟代码对象清理；工作区不干净时先固化（先固化后清理）。

#### Scenario: 终端态代码对象直接清理

- **WHEN** 分支已合并 master、干净、change 非 in-progress
- **THEN** skill SHALL 删 worktree + 删分支（git 终端态，不等会话闲置）

#### Scenario: 脏代码对象先固化

- **WHEN** 分支已合并 master 但有未提交工作
- **THEN** skill SHALL 先固化（提交保工作），再按终端态判定

### Requirement: 会话闲置回收

治理 skill SHALL 对会话 `time_updated` 距今超过 `session_idle_days`（默认 15，可配置）的过期会话执行回收：其关联代码工作已固化后，SHALL 删除会话；活跃会话（阈值内）SHALL 保留（可能产生 git 不可见的新内容）。会话删除不可逆，删除前 SHALL 保证代码工作已入 git。「先固化后回收」前提仅适用于回收会删除代码载体（worktree/分支）的场景；纯会话回收（仅删除会话记录，不删除任何 worktree/分支）无代码损失，SHALL 豁免该前提，直接按闲置时间回收。

#### Scenario: 过期会话回收

- **WHEN** 会话闲置超阈值，且其代码工作已固化（或为纯会话回收，无代码载体被删除）
- **THEN** skill SHALL 删除该会话，报告「会话过期回收」

#### Scenario: 活跃会话保留

- **WHEN** 会话 `time_updated` 在阈值内
- **THEN** skill SHALL 保留会话与其沙箱，报告「会话活跃，可能产生新内容」

### Requirement: 未合并对象处置

治理 skill SHALL 对未合并 master 的分支：分支 SHALL 保留（change in-progress → 迭代在飞；否则待合并 pending_merge，交审核），其沙箱与会话按会话闲置判定回收（`recycle`：回收沙箱+会话，保留分支）。feature→master 合并不在本治理范围，SHALL NOT 自动执行。

#### Scenario: 未合并分支待合并

- **WHEN** 分支有提交未合并 master 且干净
- **THEN** 分支 SHALL 保留并标注「待合并（建议交审核）」，沙箱/会话按闲置回收

#### Scenario: 沙箱会话回收保留分支

- **WHEN** 未合并分支的会话闲置超阈值
- **THEN** skill SHALL 回收沙箱与过期会话，保留分支

### Requirement: 合并边界（feature→master 是审核能力）

治理 skill SHALL NOT 执行 feature→master 合并（审核能力，人守出口）。治理将「待合并」分支作为建议动作列入总览与报告，交审核流程。固化链内「合并 master→feature 同步主干」是治理动作，在范围内。

#### Scenario: 待合并不自动执行

- **WHEN** 分支有提交未合并 master
- **THEN** skill SHALL 标注「待合并（建议交审核）」，SHALL NOT 执行 feature→master 合并

#### Scenario: 同步主干属治理动作

- **WHEN** 固化链执行到合并步骤
- **THEN** skill SHALL 执行合并 master→feature 同步，SHALL NOT 合并 feature→master

### Requirement: 无异常连续执行

治理流程 SHALL 在无异常时连续执行至完成，SHALL NOT 逐操作等待确认。仅在下述情形停下：git 命令失败、合并冲突、治理规范未覆盖、调用者显式中断。

#### Scenario: 全量治理连续执行

- **WHEN** 调用者要求治理且过程中无异常
- **THEN** skill SHALL 连续完成总览、固化与回收，不停顿等待确认，最后产出报告

#### Scenario: 显式中断停下

- **WHEN** 调用者要求停止
- **THEN** skill SHALL 停下并报告已完成部分与剩余对象

### Requirement: git 拒绝即停与冲突处理

治理 skill SHALL 将 git 拒绝与失败作为停止信号：任一 git 命令失败（删脏 worktree 被拒、删 checkout 中分支被拒、合并冲突、其他报错）SHALL 停下报告，SHALL NOT 使用 `-D` / `--force`，SHALL NOT 静默忽略。合并冲突 SHALL 停下报告冲突文件清单并给出解决指引，经用户确认后按其方案解决并重新合并，SHALL NOT 自动决定冲突解法。

#### Scenario: 删脏 worktree 被拒即停

- **WHEN** 清理目标含未提交改动，`git worktree remove` 拒绝
- **THEN** skill SHALL 停下报告「卡死」，指引人工介入，SHALL NOT 使用 `--force`

#### Scenario: 合并冲突停下解决

- **WHEN** 固化链合并 master→feature 产生冲突
- **THEN** skill SHALL 停下报告冲突文件清单，给出解决方案，经确认后按其方案解决并重新合并

### Requirement: 治理报告落盘

治理 skill SHALL 每次治理产出报告并落盘至项目根 `dev-notes/governance/`：项目总览（每 change 状态摘要含会话闲置）+ 动作结果（固化 / 清理 / 回收 / 保留 / 卡死 / 异常 / 待合并清单）。报告 SHALL 作为证据留存，不随会话删除而丢失。

#### Scenario: 治理后产出报告

- **WHEN** 一次治理结束（完成或异常停止）
- **THEN** skill SHALL 将总览与动作结果写入 `dev-notes/governance/<YYYYmmdd-HHMMSS>.md` 并告知位置

#### Scenario: 报告独立于被删会话

- **WHEN** 治理回收了会话且报告已落盘
- **THEN** 报告 SHALL 独立于被删会话存在，可事后查阅

### Requirement: master 工作区提交

治理 skill SHALL 对 master worktree 工作区执行提交逻辑：当 master 工作区存在未提交改动——包括「change 归档执行」产生的 change 目录移动与 spec 合并——若满足全部条件（项目级无 in-progress change；存在可关联的终结 change 锚点，含刚归档的 change），SHALL 执行提交链：先落盘治理报告，再 `git -C <master worktree> add -A` 提交 master 分支，随后 push origin master。commit message SHALL 基于关联的终结 change 主题生成。任一条件不满足时 SHALL NOT 提交：有 in-progress change 视为迭代在飞不收口；无可关联 change 锚点视为无业务上下文，治理 SHALL NOT 臆断提交 master。master worktree 目录本身仍保持自保护（执行入口，永不清理）。

#### Scenario: master 脏且无进行中 change 且有锚点

- **WHEN** master 工作区有未提交改动（含归档产物），且项目级无 in-progress change，且存在 complete/archived 的 change
- **THEN** skill SHALL 先落盘治理报告，再 `git add -A` + commit 到 master（message 引用关联 change 主题），随后 push origin master

#### Scenario: 有 in-progress change 不收口

- **WHEN** master 工作区脏但项目存在任一 in-progress change
- **THEN** skill SHALL 保留 master 工作区不提交，报告「迭代在飞，master 不收口」

#### Scenario: 无可关联 change 锚点不提交

- **WHEN** master 工作区脏且无 in-progress change，但不存在 complete/archived 的 change
- **THEN** skill SHALL NOT 提交，报告「无 change 锚点，不臆断提交 master」

#### Scenario: 治理报告随提交入库

- **WHEN** master 提交链执行且治理报告已先落盘
- **THEN** 治理报告 SHALL 随本次提交进入版本库，作为版本化治理证据留存

#### Scenario: 归档产物随 master 提交收口

- **WHEN** 治理执行了 change 归档且 master 工作区无 in-progress change、存在 complete change 锚点
- **THEN** 归档产生的 change 目录移动与 spec 合并 SHALL 随 master 提交链一并提交并推送，作为归档落库证据

### Requirement: master 工作区提交的推送边界

治理 skill SHALL 对 master 工作区提交执行 push origin master（与固化链推送逻辑一致）。master 分支推送失败（远端拒绝/网络错误）SHALL 停下报告，进入停止纪律处理，SHALL NOT 静默忽略或强制推送。

#### Scenario: 推送失败即停

- **WHEN** master 提交后 `git push origin master` 失败
- **THEN** skill SHALL 停下报告推送失败，进入异常处理，SHALL NOT 使用 `--force` 重推

### Requirement: change 归档执行

治理 skill SHALL 在 master worktree 执行 openspec 归档流程：对盘点到的 complete 状态 change（inventory.changes 中 status=complete），若其关联分支已合并 master（经 correlations.change_to_branch + 分支合并判定）或无关联分支，SHALL 执行 openspec 归档（`openspec archive <change>`），并先通过 `AGENTS-openspec.md` §二 归档阶段全部 5 项前置钩子检查（三类任务完成 / 文档差异验证 / config.yaml 目录结构一致 / config.yaml 协议技术栈一致 / 当前 worktree 处于 master 分支）。归档产生的工作区改动（change 目录移入 archive/、spec delta 合并进主 spec）SHALL 纳入「master 工作区提交」提交链收口。归档失败（前置检查未过 / openspec 归档报错）SHALL 停下报告，进入停止纪律处理。

#### Scenario: complete change 归档

- **WHEN** 项目存在 complete 状态 change 且其关联分支已合并 master（或无关联分支），且 5 项前置检查通过
- **THEN** skill SHALL 执行 `openspec archive <change>`，归档产物（change 移入 archive + spec 合并）纳入 master 提交链收口

#### Scenario: 分支未合并不归档

- **WHEN** change 状态 complete 但关联分支未合并 master
- **THEN** skill SHALL NOT 归档，标注「待合并（建议交审核）」，与 pending_merge 语义一致

#### Scenario: 归档前置检查未过即停

- **WHEN** 归档前 5 项钩子检查任一未通过
- **THEN** skill SHALL 停下报告未通过项，进入异常处理，SHALL NOT 跳过检查强行归档

### Requirement: 纯会话治理范畴

治理 skill SHALL 将无独立 worktree/分支处置归属的会话作为一等治理对象纳入会话闲置驱动判定。master worktree 上的非当前会话（`location.directory` 指向 master worktree 且非执行入口会话）与游离会话（`location.directory` 为空，或不属于任何 git worktree）SHALL 按会话闲置时间处置：闲置超 `session_idle_days` 回收（仅删除会话记录，不删除任何 worktree/分支），活跃保留。master worktree 对象 SHALL 保持自保护（执行入口，永不删除），但其上的非当前会话 SHALL NOT 因该对象保护被连带豁免。执行治理的当前会话 SHALL 无条件保留（会话 id 级保护），即使闲置超阈值 SHALL NOT 删除。

#### Scenario: master 非当前会话纳入治理

- **WHEN** 项目存在指向 master worktree 的历史会话（非当前会话）且闲置超阈值
- **THEN** skill SHALL 回收该会话（仅删除会话记录，不删除 master worktree 或任何分支），报告「master 会话过期回收」

#### Scenario: 游离会话纳入治理

- **WHEN** 项目存在 directory 为空或不属于任何 git worktree 的会话且闲置超阈值
- **THEN** skill SHALL 回收该会话，报告「游离会话过期回收」

#### Scenario: 当前会话无条件保留

- **WHEN** 执行治理的当前会话闲置超阈值
- **THEN** skill SHALL 无条件保留该会话（会话 id 级保护），报告「执行入口会话，保留」

#### Scenario: master 非当前活跃会话保留

- **WHEN** 指向 master worktree 的非当前会话在闲置阈值内
- **THEN** skill SHALL 保留该会话，报告「会话活跃，可能产生新内容」
