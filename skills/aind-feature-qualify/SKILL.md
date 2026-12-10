---
name: aind-feature-qualify
version: 0.5.7
description: "feature 侧开发后准出（执行入口=当前会话 worktree，单 skill，AI 自主执行）：在非 master 的当前 worktree 内，把一轮开发收口为【可合并分支】——固化为提交、合入 master（同步主干）、解决冲突（机械自动 / 语义交人）、经标准部署入口部署到目标测试环境验证、分层测试、产出测试证据、推送分支。当开发者完成一轮开发、需要把工作收口为可准入分支时使用。反触发：master 侧准入收口/合并/归档（走 aind-feature-admit）、环境看管与其他/无会话游离态固化（走 aind-env-tidy）、普通 git 操作。"
metadata:
  requires:
    bins: [git, python, openspec]
---

# aind-feature-qualify 准出（执行入口=当前会话 worktree · 终态：可合并分支 + 测试证据）

本 skill 是 feature 侧开发后**准出**的唯一入口：把一轮开发收口为**一个可合并的分支**——其内容 = 最新 master + 本轮改动，已在目标测试环境验证，携带分层测试证据（判据 `./norms/flow/AGENTS-test-flow.md` §1.2）；供 `aind-feature-admit` 的准入门禁消费。

**执行入口 vs 操作对象**：执行入口 = 当前会话所在 **worktree（非 master；`feature/<change>` 或游离态）**；操作对象 = **当前 worktree**。

**标准权威源**：`references/verify-standards.md`（skill 内部唯一权威，随 skill 分发）。
**共享引擎**：`./skills/_shared/worktree_ops_gate.py`、`./skills/_shared/worktree_branch_changes.py`、`./skills/_shared/worktree_merge_check.py`。

## 目标（终态，AI 判定）

存在一个**已推送**的 `feature/<change>` 分支：其内容 = 最新 master + 本轮改动；已在目标测试环境验证；携带迭代目录 `dev-notes/feature/<YYYY.MM.DD>-<feat_dir>/`（三件套 + 迭代内分层证据 + 一致性核对报告）；本轮改动已入 git 提交。

## 执行入口

当前会话所在的 worktree，且**非 master**（`feature/<change>` 或游离态）。

**模式**（`profile` / `action` 选择）：

| mode | 类型 | 线 | 路径 | 终态 | 门 | 契约 |
|------|------|----|------|------|----|------|
| `qualify` | 流程 | 交付 | execute→gate | 可合并分支 | 入口/三件套/证据 | evidence, verification |

- 执行入口判定权威表：`./skills/_shared/references/safety-redlines.md` §一（锚点域 `object`）；本 skill 只保留下列入口细节，[禁止] 复述表内判据。
- [必须] 报告落 `entry_fingerprint`（`branch` / `worktree` / `host` / `session`；缺映射能力记 `N/A（宿主不支持会话映射）`，判据 `./base-definition.md` §七）。

## 入参

加载面零参数：调用方点名经本表参数传递；缺参数时 [必须] 显式声明作用范围（全量 / 点名）。

| 参数 | 必填 | 默认 | 类型 | 引擎绑定 | 缺席行为 |
|------|------|------|------|----------|----------|
| `profile` | 可选 | `delivery` | 枚举(见标准驱动) | skills/_shared/worktree_merge_check.py --profile | 取声明默认 |
| `layers` | 可选 | 按 standards §三 优先级链装配（显式输入 > 计划表态 > skill 默认；义务判据 `./norms/core/AGENTS-test.md` §一） | 枚举(见标准驱动) | 不适用（无引擎消费面） | 取声明默认 |

- `profile`：验收档：`delivery` / `smoke`
- `layers`：要跑的测试层

- 当前机器取机器声明面（判据 `./norms/flow/AGENTS-deploy.md` §九）`<声明面根>/machines/active`；部署环境另取（项目 `deploy/envs/`；机器与环境是不同输入）；其余参数默认来源：**本次输入 > skill 默认**。
- `smoke` 只放宽「证据强度」（档位差异见 `references/verify-standards.md`），[禁止] 放宽安全红线。


## 安全红线（永久 · 不随档位放宽）

- 执行入口为**非 master** 的当前会话 worktree；[禁止] 写 master。
- 只写**当前 worktree**；其他 / 无会话游离态固化归 `aind-env-tidy`。
- 共享安全地板（目标机写操作分属 / 不可逆动作 / 删除判据）见 `./skills/_shared/references/safety-redlines.md`（正文唯一权威，本文件不复述）；运行时基础定义见 `./skills/_shared/references/base-definition.md`。

## 需要做的事（义务）

- **[对象资格]** 入口资格判定（引擎 `eligibility`，判据 `./skills/_shared/references/gate-rubric.md` §一）：`evidence-refresh` -> 轻路径（同树重取证，不重走全层）；`no-closeout-object` -> 停在原地并交接承载对象（[禁止] 自行删除）；台账写产物经 feature 分支承载 -> 冲突即停。
- **[门禁]** 门禁三件套（执行入口 / 改动门槛 / 迭代↔change 双向一致 / 三件套齐备与对齐）按 `./skills/_shared/references/closeout-orchestration.md` §一 执行；本 skill 的入口值见「执行入口」章，改动门槛含文档 / 配置（非仅代码），未达门槛即停、不空跑。
- **[义务]** 当前 worktree 携带的 change 的完成度已判（口径：命名 ∪ diff ∪ **工作树未提交 / 未跟踪**，由 `_shared/worktree_branch_changes.py` 取；三态 `complete` / `incomplete` / `undecidable` 由 `_shared/worktree_merge_check.py --completeness-only` 判；`incomplete` 与 `undecidable` 均列出并交人判、留痕）。
- **[门禁]** 迭代 ↔ change 双向一致按 `./skills/_shared/references/closeout-orchestration.md` §一 第 3 项执行（一条分支可承载多个 change，无基数限制）；携带 change 集的取数口径见上一条。
- **[门禁]** 三件套未齐备 → 停下补齐后重跑，不空跑；机械判定字段与本 skill 的 `recommended_disposition` 处置见 `./skills/_shared/references/closeout-orchestration.md` §一，报告落点见 `references/verify-standards.md` §九。
- **[义务]** **change 工件机器名硬编码自查**（advisory，非阻断）：前置门禁环读取 `_shared/worktree_merge_check.py` 判定输出的 `machine_pinning` 字段——命中条目提示改写为机制表述（判据与三态口径唯一权威 `./norms/flow/AGENTS-deploy.md` §九，[禁止] 复述）；`dated` 条目（历史事实形态）与 `exempted_changes`（指针主题）不提示；自查结论与当轮 `machines/active` 环境快照留痕验证报告（供 admit 复判）。命中 [禁止] 阻断闭环。
- **[条件性义务]** 游离态 → 落 `feature/<change>`；有改动 → 提交。
- **[义务]** 创建 / 更新本轮 C 实例表 `dev-notes/feature/<迭代>/lifecycle.json`：对象行随本轮**实际发生**的动作更新（`object_type` / `last_action` / `next_action` 引用 A / B 表、`state` ∈ §4.2 闭集；[禁止] 写未发生动作的行）；契约指针 `./skills/_shared/references/lifecycle-object-contract.md` §四，本文件不复述 schema。
- **[条件性义务]** **验证前本地镜像同步**（本轮改动触及 `skills/` 时）：运行 `python skills/_shared/local_copy_sync.py` 同步本 worktree 运行期副本再进入验证，使测试的 skill = 本轮改的 skill（适用判定与留痕见 standards §二）。
- **[义务]** 合入 master（同步主干）；冲突：机械自动解 / 语义停下交人（见 standards）。
- **[条件性义务]** **change↔代码一致性核对**（见 standards §三）：入参 = 前置门禁**口径**的 change 列表（本步**重取**，不复用前置门禁时刻快照；宿主逐个喂入，不交互选择）；按 finding 的**证据强度**判定——仅**带 `<file>:<lines>` 证据的 CRITICAL** 停下，其余 finding 记账继续；列表为空 → 判「不适用（无关联 change）」并继续；核对报告落迭代目录 `dev-notes/feature/<迭代>/test-reports/`，[禁止] 作为 `aind-feature-admit` 门禁输入。
- **[条件性义务]** 经标准入口部署到目标测试环境：先 **ensure-ready**（探就绪读面 `check --json`，含凭据 reason；未就绪驱动入口初始化），再**供给**（skill 直驱目标机 git：确保 base clone → `git worktree add <迭代分支 worktree>` → `cd <worktree>/deploy`）并驱动入口（入口暴露 `warm` 时先驱动预热）`build` / `up`；未就绪处置见 `./norms/flow/AGENTS-deploy.md` §七（② 未就绪 → 提示 + 环境层证据记 `not_executed`，不阻断闭环）。
- **[义务]** 按 `layers` 分层测试：执行顺序与前置闭包按 `./skills/_shared/references/verification-pipeline.md`；三个测试步（unit / systest / e2e）一律经**入口动词 `test --layer`** 执行（unit 先于构建，失败即停；不在 skill 内自跑任何层）；证据落迭代内 `dev-notes/feature/<迭代>/test-reports/latest/<层>/`（`summary.json` + `report.md`）；入口未命中迭代目录时**拒跑**并报「缺迭代目录」（两条合法路径：建迭代目录 / 显式 `EV_ROOT` 沙箱，判据见 `./norms/flow/AGENTS-test-flow.md` §1.2）。
- **[义务]** 长动作（`build` / `up` / `warm` / 分钟级 `test`）按 `./skills/_shared/references/closeout-orchestration.md` §二 的三件顺序（取句柄 → 轮询 → 收证）执行；本 skill 的分层驱动顺序见 `references/verify-standards.md`。
- **[义务]** 内容面审计路由按 `./skills/_shared/references/closeout-orchestration.md` §三 执行；结论（findings / 判定板摘要 + 报告路径）写入验证报告「内容面审计」小节，[禁止] 调而不记。
- **[义务]** 取证与内容面审计后、推送前 [必须] 调 `aind-feature-assess`（`--dir <当前 worktree> --ref HEAD --profile <profile>`），读取 `findings + recommended_disposition`；block / needs_human → 停下交人，allow → 继续；本 skill 自行计算 allowed 并留痕（评估器不做 gate）。
- **[义务]** 验证产物随分支提交。
- **[义务]** 推送分支。

> 义务 [禁止] 被「不适用」或「失败」中断整个闭环——停在报告，不空停（见停止纪律）。

## 停止（目标塌）

入口不符 / 无改动 / 未完成经人判为 apply 未完成 / 语义冲突交人 / **一致性核对报出带 `<file>:<lines>` 证据的 CRITICAL** / 推送或 git 写失败。其余失败记账 + 继续。

## 标准驱动

- 引用基准：AINDops 仓库根（`norms/...` 按仓库根解析）。

- 本 skill 专属（执行入口、验证闭环、档位差异、冲突判定、change↔代码一致性核对、部署驱动、报告体例）[必须] 运行时引用 `references/verify-standards.md`（skill 内部唯一权威）。
- 文档层分工（编排 / 专属标准 / 跨 skill 契约 / 规范 / 引擎）见 `./skills/_shared/references/closeout-orchestration.md` §四。
- 分层测试与报告落点遵循 `./norms/core/AGENTS-test.md` §一 / §三。
- 生命周期契约 [必须] 运行时引用 `./skills/_shared/references/lifecycle-object-contract.md`（A/B/C 唯一权威）：本 skill 执行 `qualify` 阶段动作（`commit` / `compile` / `build` / `test` / `ensure-ready` / `supply-worktree` / `up` / `collect` / `push` / `report`），并 [必须] 创建 / 更新本轮 C 实例表 `dev-notes/feature/<iteration>/lifecycle.json`（对象行随动作更新）；[禁止] 回收动作。

## 反触发

- master 侧准入收口 / 合并 / 归档 → `aind-feature-admit`，不在本 skill 范围。
- 在途迭代主动放弃 / 撤销承接 → `aind-feature-abandon`，不在本 skill 范围（本 skill [禁止] 回收）。
- 环境看管 / **其他与无会话**游离态固化 / 会话回收 → `aind-env-tidy`，不在本 skill 范围。
- 普通 git 操作（改文件、rebase 等）不涉及准出 → 不触发本 skill。

## 与共享模块的协作边界

- 与共享模块的分工矩阵见 `./skills/_shared/references/closeout-orchestration.md` §五；本 skill 专属引擎 = `./skills/_shared/worktree_ops_gate.py`（入口门禁，只读）、`./skills/_shared/worktree_branch_changes.py`（携带集口径）、`./skills/_shared/worktree_merge_check.py`（机械判定，只读）。
- 本 skill 负责编排、冲突判定、部署驱动、报告生成与推送。
