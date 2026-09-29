# Spec Delta

## ADDED Requirements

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

## MODIFIED Requirements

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
