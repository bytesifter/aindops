# Proposal

## Why

2026-10-22 myagent 两分支 admit 合并后 recycle 被跳过、移交 `and-env-tidy` 兜底时暴露结构性缺口：已合并分支的派生 ns（`myagent-align-ingress-addressing`、`myagent-build-test-image`）在现行体系下无人可收——三条门各放行一次：

- 入口 `recycle --branch` 按新规则派生不命中 → 幂等空转、静默成功（10-24 归档 change `add-derivation-migration-duty` 已补显式指认形态与存量迁移义务，但迁移本身仍可能再被跳过，缺独立兜底）；
- 机器域孤儿门 `act cluster:delete-ns --intent orphan` 的谓词把「ns 存在」当「有主」（`fl_live_ns` 生产取全量 `kubectl get ns`，`floor.lib.sh` L139-166）→ 「无主」分支逻辑不可达，测试桩掩盖（`floor.test.sh` L104）；
- `and-env-tidy` 无集群侧枚举义务（`governance-standards.md` §四 只按已知分支核对 ns）→ 盲跑一轮与干净一轮在报告上不可区分。

根因是「谁拥有这个 ns」这一谓词没有宿主：入口只能断言归属、不能观测归属；机器域不应判主（判主是项目域知识）；tidy 没被要求去看集群。规范侧 `norms/AGENTS-deploy.md` §二.2 / §八 本身已正确（ns 写权归入口、机器域对环境层只读），漂移发生在 skill 内部标准与义务缺位，故本次只修 skill 侧、不动规范正文。

## What Changes

- `and-env-tidy`：新增**集群侧派生残留对账**义务——只读枚举目标机 `kubectl get ns`（annotation `<项目>-ns-owner` 优先、ns 前缀兜底）× 分支台账判主（活着未合并 = 有主保留；已合并或分支消亡 = 派生残留入菜单；无法判主 = 未归类保留并标注）；对账引入**「未观测」三态**（未声明 / 未就绪 / 无运行时 → 记「未观测」+ 进报告「要点·需要你处理」，[禁止] 记「不适用」）。
- 治理报告模板（`_shared/templates/governance-report.md`）：新增稳定契约小节 `## 派生残留（无主）`（对象 / 归属分支 / 判定依据 / 丢失清单摘要），作为 `and-feature-discard` 第二候选来源；原 `## 候选对象（未合并）` 一字不动。
- `and-feature-discard`：红线**收窄出精确例外**——已合并对象的 **git 载体**（分支 / worktree）仍然 [禁止] 触碰；其**派生残留**（ns / 镜像 tag）经新稳定小节入候选，仅经入口 `recycle --env <活跃环境> --ns <ns> --branch <分支>` 执行；逐对象授权 + 丢失清单（PVC / helm release / pod 必须示人）与远端同类确认纪律不变；引入无运行时三态。
- `and-machine-manage`：**BREAKING** 收掉 `act cluster:delete-ns`（机制闭集移除该 op）；`fl_owner_ns` 收敛为「ns 非机器域 → 拒」；`intents.md` 删「无主 ns」孤儿回收行；floor / invariants 测试期望同步。机器生命周期动作（`reset` / `decommission` / 基线供给与监控栈）**不动**——非选择性清空不需判主，与「选择性删除」禁令正交。
- 文档同步：`docs/roadmap.md`（环境生命周期行扩入集群侧残留对账）、`docs/ops-skills-manual.md`（tidy 义务段）。

## Capabilities

### New Capabilities

（无——派生残留对账与受控回收是既有「环境看管」「受控废弃」能力的扩边，不另立新能力。）

### Modified Capabilities

- `and-machine-manage`：「孤儿回收口径为『无主』」修改——无主 ns 移出机器域孤儿回收口径；机器域对项目 ns 的选择性删除 SHALL 一律拒绝（集群 reset / 机器退役的非选择性清空除外）。
- `and-env-tidy`：采用声明职责范围扩入「集群侧派生残留对账（只读）+ 未观测三态」。
- `and-feature-discard`：采用声明扩入「派生残留（无主）」候选来源与已合并派生残留的受控废弃口径。

## Impact

- 改动面：`skills/and-env-tidy/`（SKILL.md + references/governance-standards.md）、`skills/_shared/templates/governance-report.md`、`skills/and-feature-discard/`（SKILL.md + references/discard-standards.md）、`skills/and-machine-manage/`（references/machine-standards.md + references/intents.md + scripts/act/act.sh + scripts/lib/floor.lib.sh + tests/）、`docs/roadmap.md`、`docs/ops-skills-manual.md`；部署副本 `.opencode/skills/**` 同步（`check_skill_copy_sync.py` 验证）。
- 下游项目零改动：不改入口契约（`recycle --ns --branch` 已在 `AGENTS-deploy.md` §三）；判主事实源用项目既有标注（如 myagent `myagent-ns-owner`），无标注项目按前缀兜底。
- 不涉及 `norms/`：无规范正文变更（见 Why 末段），无修宪程序。
- 范围外（显式声明）：项目下线（仓在退役 / 仓删两形态均不在本 change；机器 `decommission` 语义为机器退役，非项目下线，形态 B 残留为已知有界的现状）；入口只读面 `ns list --json`（未来增强，最小形态直接只读 kubectl）；`recycle` 后置断言条款（集群侧对账循环即兜底，降级不入本次）。
