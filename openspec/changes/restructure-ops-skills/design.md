# Design

## Context

See `proposal.md` - Why for motivation；迭代需求（权威）见 `dev-notes/requirements/restructure-ops-skills/README.md`。Current state（已在 `andops` 仓库核对）：

- 单 skill `skills/and-worktree-governance/` 的行为标准 `references/governance-standards.md` 同时定义了「固化」「feature→master 合并」「环境清理回收」三类规则，全部以 master worktree 为执行入口。
- 共享引擎 `skills/_shared/`（inventory / gate / classify / merge_check）被治理 skill 调用，完成四类对象（change / worktree / feature 分支 / 会话）的盘点与判定。
- 测试规范 `norms/AGENTS-test.md` §三 已定义测试计划与测试报告的落点（`dev-notes/test-plans|test-reports/<feature>/`）；治理合并门禁 G3 已在 `governance-standards.md` §7.3 定义「计划承诺 → 报告兑现」判据。
- `openspec/specs/and-worktree-governance/` 采用「采用声明 + 指针」体例（不复述行为正文）。
- 工作流脚本 `/opsx-propose` 的 Step 0 已用 `skills/_shared/worktree_ops_gate.py` 强制「change 生成/实施须在 feature worktree 执行」，证实执行上下文门禁是可落地的。
- 共享引擎已有两个镜像门禁：`worktree_ops_gate.py`（feature 侧，master 拒绝）与 `worktree_gate.py` G1（master 侧，非 master 拒绝）；`and-local-governance` 已消费后者，`and-integrate` 的 master 入口判定应同源消费后者而非前者。

**两个需对齐的概念（grounded in `worktree_classify.py` / inventory）**：

- **游离 worktree**：`git_worktrees[].detached == true`（HEAD 游离、无 checkout 分支）。来源是 opencode 新建 worktree 的初始态（先建 HEAD 型 worktree，`feature/<change>` 分支是后落的分支）或残留；**两者靠会话归属区分**——当前会话所在的游离归 `and-verify`（固化时落分支），其他/无会话的游离归 `and-local-governance` 兜底。特征：无分支绑定，不能直接走合并门禁。
- **feature worktree**：`detached == false` 且 `branch` 属 `feature/*`（绑定 change、有开发会话、有代码修改）。
- **and-verify 的执行现场**：当前会话所在 worktree（非 master）——feature 分支或游离态均可。
- 命名警示：代码里的「**活跃**」指**会话活跃**（`time_updated` 距今 < `session_idle_days`），是会话维度信号；与 worktree「有无代码修改」不是同一维度。本文档统一用「**游离态 / feature 态**」指 worktree 状态，避免「活跃」撞车。

## Goals / Non-Goals

**Goals:**
- 把三类职责拆成三个执行上下文明确、职责单一的 skill。
- 补齐「开发后验证」空白：让测试证据的生产（`and-verify`）与消费（`and-integrate` 门禁）形成闭环。
- 保持共享引擎 `_shared/` 单一来源，避免判定逻辑跨 skill 漂移。

**Non-Goals:**
- 不改 `and-*` 审计类 skill（design-system / implementation / norm / openspec-upstream audit / validate-article）的行为。
- 不引入新的外部依赖或服务。
- 不改变治理的处置语义（双信号模型、change 门控、git 拒绝即停），只重新归属。

## Decisions

### D1: 按执行入口拆分（feature 侧 vs master 侧），而非按对象类型

拆分边界取「当前会话所在 worktree」：feature 侧生产证据、master 侧收口与看管。理由：现有 skill 的痛点是「三类职责挤在 master 侧执行」，按上下文拆能直接消除上下文错位；按对象类型拆（worktree / 分支 / change）反而会让同一 master 会话要切换多个 skill。
Alternatives: 按对象类型拆（worktree-skill / branch-skill / change-skill）——被否，同一执行入口下多个 skill 切换成本高。

### D2: 命名——`and-verify` / `and-integrate` / `and-local-governance`

`integrate`（CI 术语）涵盖「门禁 + 并入主线」，无 merge 的方向歧义；环境 skill 命名为 `and-local-governance`——`worktree` 偏窄（它还管分支/会话/change 门控），`local` 指开发机本地环境（区别于「部署环境 101/115」，避开 `env` 撞车），`governance` 保留「看管既有对象、纠偏收敛」语义。
Alternatives: `and-worktree-governance`（`worktree` 偏窄）；`and-env-governance`（`env` 与部署环境撞车）；`and-local-gov`（缩写不符命名规范）。

**改名并进本 change（不另开 change）**：`and-worktree-governance` 是**已存在能力**，OpenSpec 无原生能力改名；若另开 change，两个未归档 change 同时改同一能力同一批需求会互相撞（归档先后必有一失败）。故在本 change 内以 `REMOVED`(旧能力) + `ADDED`(新能力 `and-local-governance`) 落地，趁 delta 未合并一次做干净。

### D3: 执行入口 与 操作对象 是两个正交维度

「执行入口」= 当前会话所在 worktree 的分支（决定 skill 能否启动）；「操作对象」= `git -C <目录>` 定向的目标（决定 skill 作用于谁）。两者分离——`and-local-governance` **在 master 执行**，但**操作对象含游离 worktree**（`git -C <游离目录>` 固化/清理），执行入口不变。
理由：把「在哪执行」误当「对谁操作」会导致 skill 边界错乱；显式区分后，三个 skill 的执行上下文才可精确描述。
Alternatives: 把操作对象并入执行入口（会导致「在游离目录执行治理」的错误理解）。

### D4: 固化归属按「分支状态 × 会话归属」分（能力不唯一）

固化（把未提交工作 / 游离未入主干提交入库）按**对象**分属三个 skill，而非唯一归属。判据变量是**是否当前会话所在的 worktree**（可直接观测），不是「是否游离」——游离只是 opencode 新建 worktree 的初始态，可能正被当前会话开发，不等于无人认领。唯一权威决策表见 `dev-notes/requirements/restructure-ops-skills/README.md` R7，本设计不复述。

要点：
- **当前会话所在 worktree（非 master）** → `and-verify`：`feature/<change>` 直接提交；**游离态则固化第一步落 `feature/<change>` 分支**再提交（落分支是 and-verify 固化的一部分，不再推给治理）。
- **其他会话 / 无会话的游离态** → `and-local-governance`：残留兜底落分支保工作。
- **master 工作区脏** → `and-integrate`：M 链收口提交。

Alternatives: 按「是否游离」一刀切（原方案）——被否，会把「当前会话正在开发的游离初始态」误判为无人认领的残留，导致开发者收尾无归属（实测踩坑：在游离 worktree 跑 and-verify 被门禁拒收）。固化唯一归某 skill——被否，与「能力可不唯一」冲突。

### D5: 执行上下文门禁镜像

`and-verify` 拒绝 master worktree；`and-integrate` / `and-local-governance` 拒绝非 master worktree。两侧各接一个**语义相反**的镜像门禁，[禁止] 互串：

| 侧 | skill | 门禁模块 | 语义 |
|----|-------|---------|------|
| feature 侧 | `and-verify` | `skills/_shared/worktree_ops_gate.py` | 放行 feature / 游离，拒绝 master（change 生成/实施门禁） |
| master 侧 | `and-integrate` / `and-local-governance` | `skills/_shared/worktree_gate.py` G1 | 放行 master，拒绝非 master / 游离（执行入口门禁） |

master 侧 G1 需 inventory + 会话 ID，随盘点管线执行（`inventory → gate → classify`，见 `_shared/references/gate-contract.md`），不是独立 `--dir` 快检查；`and-local-governance` 已按此消费。
理由：三个 skill 的动作在错误上下文执行会产生「污染 master 的验证」或「在 feature 里做收口」两类错误；两个门禁语义相反，按侧接线不得对调。

三 skill 执行上下文对照：

| skill | 执行入口 | 操作对象 |
|-------|---------|---------|
| `and-verify` | 当前会话 worktree（非 master；feature 或游离） | 当前 worktree（游离态先落分支） |
| `and-integrate` | master worktree | feature 分支（合并）、master（M 链）、change（归档） |
| `and-local-governance` | master worktree | 全量 worktree/分支/会话（含游离，`git -C` 定向） |

### D6: 冲突解决以业务逻辑判定，尽可能 AI-native

`and-verify` 同步主干产生冲突时：机械冲突（无业务冲突）尝试自动解决；语义冲突（业务冲突）停下、给建议、交人工。判定锚定**业务逻辑**而非纯文本。
Alternatives: 全部交人工（不够 AI-native）；全部自动解决（语义冲突误合风险）——取分层折中。

### D7: 先合并 master、再验证

`and-verify` 流程为「固化 → 同步主干 → 冲突 → 部署 → 测试 → 报告 → 推送」。理由：master 是绝对验证过的可信基线，先合入让冲突尽早暴露在验证之前，保证「测试通过的内容 = 最终要合并的内容」。
Alternatives: 先验证后同步（会导致测过的分支与推送的分支不一致）。

### D8: 合并门禁、M 链与归档归 `and-integrate`

`worktree_merge_check.py`（含 G3 测试完整性判定）、feature→master 合并、master 工作区收口提交（M 链）、change 归档归 master 侧 `and-integrate`；`and-verify` 只生产报告。
理由：门禁是「收口决策」、M 链是「写主干」、归档是「生命周期闭环」，三者必须与合并动作在同一上下文（master），且 `and-integrate` 是唯一写主干的 skill。

### D9: 每个 skill 产出自己的报告

- `and-verify` → 测试报告（`dev-notes/test-reports/<feature>/`，按分层）。
- `and-integrate` → 合并/归档结果记录（`dev-notes/governance/`）。
- `and-local-governance` → 环境治理报告（`dev-notes/governance/`）。
理由：报告随执行上下文归属，避免一个 skill 遥写另一个 skill 的报告。

### D10: 能力可不唯一（skill 是场景化编排）

skill 允许共享底层能力（提交 / 合并 / 部署 / 盘点），不追求「每个能力唯一归属」。共享判定逻辑集中在 `_shared/`，各 skill 按场景编排。固化即典型例（D4）。

### D11: 报告体例对齐消费方

`and-verify` 产出的测试报告按 `norms/AGENTS-test.md` §3.2 分层落点产出（`unit-report.md` / `integration-report.md` / `e2e-report.md`），直接作为 `and-integrate` 门禁输入。

### D12: 归档资格在合并后重算，不沿用合并前快照

`and-integrate` 的归档判定 SHALL 在 feature→master 合并后重新求值（complete + 关联分支「当前」已合并 master，含本轮刚合并），SHALL NOT 直接复用合并前 `classify.archives` 的 `archive_ready`。理由：`classify` 是合并前快照，未合并分支的 `archive_ready` 必为 false，沿用会导致本轮刚合并的 change 当轮不归档、需二次运行才闭环。

### D13: 验证产物随分支入库

`and-verify` 的验证产物（冲突解决结果 + 分层测试报告）SHALL 在推送前提交进 feature 分支，使 `dev-notes/test-reports/<feature>/` 成为分支的一部分（证据留存 + 远端可消费）。理由：报告在固化提交之后生成，不补提交则 push 不带、沙箱回收即失；`dev-notes/` 既有产物（governance/requirements）本身入库，报告应一致。

### D14: 游离态归属由引擎输出，不靠散文判定

`_shared/worktree_classify.py` SHALL 对 worktree 对象显式输出「是否当前会话所在」（依据 `gate.current_session`），使 R7「游离态按会话切分」在共享引擎内可机械判定；各 skill SHALL 据此过滤。理由：R10 要求公共判定集中 `_shared`；当前 `classify` 对所有 detached 一律出 `solidify`，切分只存在于 SKILL 文字，易漂移。

### D15: 执行入口门禁按侧单一权威

master 侧两个 skill 的执行入口门禁 SHALL 统一消费 `worktree_gate.py` G1（`inventory → gate`），SHALL NOT 各自实现入口判断（如手写 `symbolic-ref`）。理由：D5 已定「master 侧统一 G1」；双实现会漂移。

## Risks / Trade-offs

- **[`governance-standards.md` 拆分漂移]** → 拆分后三份 `references/` 若各自维护，双信号模型等公共规则可能漂移。Mitigation: 公共判定（盘点/门禁/处置）留在 `_shared/` 契约；各 skill 的 `references/` 只收本域行为，公共规则指针引用 `_shared/references/`。
- **[固化按对象分，规则分散在三 skill]** → 同一「固化」动作出现在三处，可能有行为不一致风险。Mitigation: 固化底层动作（提交 / 落分支 / 同步 / 推送）的公共约定收在 `_shared/` 或统一引用；三 skill 只在「对哪个对象、什么时机」上不同。
- **[游离态固化从「停下报告」改为「兜底固化」]** → `and-local-governance` 会碰游离 worktree 的内容（落分支）。Mitigation: 仅限 `detached` 无分支归属的游离态；feature 态脏对象仍不碰（归 `and-verify`）。
- **[跨 skill 依赖（且合并门禁读 feature 侧产物）]** → `and-integrate` 依赖 `and-verify` 已推送的分支与报告。Mitigation: 门禁在数据缺失时判「未过」，不阻塞其他对象；报告缺失记「未合并原因」。
- **[spec 采用声明的迁移]** → `and-local-governance` spec 的「合并能力采用声明」需移除并迁到 `and-integrate`。Mitigation: 在 change 内以 MODIFIED + REMOVED delta 显式迁移，归档时自动合并。
- **[执行入口门禁按侧接线对调]** → 两个门禁语义相反（`worktree_ops_gate.py` 拒绝 master、`worktree_gate.py` G1 拒绝非 master），接线时易把 master 侧错接 ops_gate，导致门禁反相（master 误停 / feature 误放行）。Mitigation: D5 以「按侧接线」映射固定；master 侧统一 `worktree_gate.py` G1 单一权威。
- **[组 8-9 收敛残留]** → 游离态口径在 SKILL/references/停止纪律间未完全对齐、master 侧入口双实现、归档快照时序、报告未入库、`_shared` 注释滞后、`andops-cli` 旧名残留。Mitigation: 组 11 逐项修复，并以 D12-D15 固化判定避免再漂移。

## Migration Plan

本 change 产出规划 artifact（proposal / specs / design / tasks），实现走后续 `/opsx-apply`。实现顺序（see `tasks.md`）：

1. 按域拆分 `governance-standards.md`（环境看管 + 游离态固化留在 `and-local-governance`，合并门禁 + M 链 + 归档移入 `and-integrate`，公共判定指针 `_shared`）。
2. 新建 `skills/and-verify/`（SKILL.md + references）。
3. 新建 `skills/and-integrate/`（SKILL.md + references），迁移 `worktree_merge_check.py` 调用与 M 链；执行入口门禁接 `worktree_gate.py` G1（见 D5）。
4. 收窄并改名 `skills/and-local-governance/`（原 `and-worktree-governance`）：去掉 feature 态固化/合并，保留游离态固化，遇 feature 态脏保留报告；同步改目录名、SKILL.md name 字段与内外引用。
5. 同步规范引用（`AGENTS.md`、`AGENTS-docs.md` §1.8、`AGENTS-openspec.md` 归档钩子、`agents-defaults.yaml`）。
6. CLI 派生验证（`and update` 生成新 command）。
7. 手动验证（需 `myagent` + 101 环境）：跑 `and-verify → and-integrate → and-local-governance`。

Rollback: 复原 `skills/` 三个目录与 `references/` 布局、回滚规范引用与 spec；无数据迁移。

## Open Questions

- `governance-standards.md` 拆分后公共判定（双信号模型）的落点：留在 `_shared/references/` 还是抽一份共享 `references/`——实施时定。
- `and-verify` 的部署步骤如何在「引导实现」与「驱动项目既有入口」之间取默认——实施时结合 `myagent` 实践定默认。
