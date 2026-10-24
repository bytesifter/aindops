# and-feature-discard Specification

## Purpose
环境收敛的**受控废弃**能力：以 `and-env-tidy` 治理报告为候选清单，归纳每个对象的主要内容与删除代价，交人逐项挑选，复验实时状态后删除**未合并**的迭代对象（本地工作树 / 本地分支 / 远端分支 / 会话 / seed 派生对象）。

## Requirements

### Requirement: 行为标准权威指针

本项目采用 `and-feature-discard` skill（环境收敛的受控废弃能力）。其行为标准唯一权威为 skill 内部文件 `references/`（随 skill 分发）：以 `and-env-tidy` 治理报告为候选清单、逐个归纳交人挑选、删除前逐对象复验、破坏性动作逐对象人工授权；删除对象为**未合并迭代对象**（本地工作树 / 本地分支 / 远端分支 / 会话）与**已合并对象的派生残留**（ns / 镜像 tag，经治理报告稳定小节「派生残留（无主）」入候选，仅经入口 `recycle --ns --branch` 执行，丢失清单必须列明 PVC / helm release / pod 等数据载体；已合并对象的 git 载体仍 SHALL NOT 触碰）。本 spec 仅保留采用声明与指针，不复述行为规则正文；行为标准变更 SHALL 同步维护 `references/`，本 spec 本体 SHALL NOT 复述行为规则正文。

#### Scenario: spec 作为采用声明

- **WHEN** 查看本项目是否采用受控废弃能力
- **THEN** 本 spec 存在且声明采用 `and-feature-discard` skill，行为标准正文指向 skill 内部 `references/`

#### Scenario: 行为标准变更不同步 spec

- **WHEN** skill 行为标准（`references/`）变更
- **THEN** 本 spec 本体 SHALL 保持指针声明不变，行为规则变更只维护在 skill 内部文件，不产生 spec delta

#### Scenario: 职责范围

- **WHEN** 查看本能力与三件套的职责关系
- **THEN** 本 spec SHALL 声明本能力废弃**未合并**的迭代对象，以及已合并对象的**派生残留**（ns / 镜像 tag，仅经入口回收）；已合并对象的 git 载体（分支 / worktree）删除归 `and-env-tidy` / `and-feature-admit`，本能力 SHALL NOT 触碰；本能力 SHALL NOT 自主发现并删除

#### Scenario: 以 and-env-tidy 报告为候选来源

- **WHEN** 判定本轮可废弃的候选对象
- **THEN** 候选 SHALL 来自 `and-env-tidy` 治理报告（含「候选对象（未合并）」与「派生残留（无主）」稳定小节），本能力 SHALL 在 `and-env-tidy` 之后执行，SHALL NOT 自行重扫并直接删除

#### Scenario: 派生残留入受控废弃

- **WHEN** 治理报告「派生残留（无主）」小节列出已合并分支的残留 ns，人逐对象授权
- **THEN** discard 复验实时状态后经入口 `recycle --env <活跃环境> --ns <ns> --branch <分支>` 回收，丢失清单先行展示（PVC / helm release / pod）；git 载体（分支 / worktree）不被触碰；未授权对象保留
