---
name: and-feature-qualify
version: 0.5.3
description: "feature 侧开发后准出（执行入口=当前会话 worktree，单 skill，AI 自主执行）：在非 master 的当前 worktree 内，把一轮开发收口为【可合并分支】——固化为提交、合入 master（同步主干）、解决冲突（机械自动 / 语义交人）、经标准部署入口部署到目标测试环境验证、分层测试、产出测试证据、推送分支。当开发者完成一轮开发、需要把工作收口为可准入分支时使用。反触发：master 侧准入收口/合并/归档（走 and-feature-admit）、环境看管与其他/无会话游离态固化（走 and-env-tidy）、普通 git 操作。"
metadata:
  requires:
    bins: [git, python, openspec]
---

# and-feature-qualify 准出（执行入口=当前会话 worktree · 终态：可合并分支 + 测试证据）

本 skill 是 feature 侧开发后**准出**的唯一入口：把一轮开发收口为**一个可合并的分支**——其内容 = 最新 master + 本轮改动，已在目标测试环境验证，携带分层测试证据（判据 `./norms/AGENTS-test.md` §3.2）；供 `and-feature-admit` 的准入门禁消费。

**执行入口 vs 操作对象**：执行入口 = 当前会话所在 **worktree（非 master；`feature/<change>` 或游离态）**；操作对象 = **当前 worktree**。

**标准权威源**：`references/verify-standards.md`（skill 内部唯一权威，随 skill 分发）。
**共享引擎**：`../_shared/worktree_ops_gate.py`、`../_shared/worktree_branch_changes.py`、`../_shared/worktree_merge_check.py`。

## 目标（终态，AI 判定）

存在一个**已推送**的 `feature/<change>` 分支：其内容 = 最新 master + 本轮改动；已在目标测试环境验证；携带迭代目录 `dev-notes/feature/<YYYY.MM.DD>-<feat_dir>/`（三件套 + 迭代内分层证据 + 一致性核对报告）；本轮改动已入 git 提交。

## 执行入口

当前会话所在的 worktree，且**非 master**（`feature/<change>` 或游离态）。

**模式**（`profile` / `action` 选择；类型属于 mode，不属于 skill）：

| mode | 类型 | 线 | 路径 | 终态 | 门 | 契约 |
|------|------|----|------|------|----|------|
| `qualify` | 流程 | 交付 | execute→gate | 可合并分支 | 入口/三件套/证据 | evidence, verification |


## 入参

| 参数 | 含义 | 默认 |
|------|------|------|
| `profile` | 验收档：`delivery` / `smoke` | `delivery` |
| `layers` | 要跑的测试层 | 按 standards §三 优先级链装配（显式输入 > 计划表态 > skill 默认；义务判据 `./norms/AGENTS-test.md` §一） |

- 当前机器取机器声明面（判据 `./norms/AGENTS-deploy.md` §九）`<声明面根>/machines/active`；部署环境另取（项目 `deploy/envs/`；机器与环境是不同输入）；其余参数默认来源：**本次输入 > skill 默认**。
- `smoke` 只放宽「证据强度」（档位差异见 `references/verify-standards.md`），[禁止] 放宽安全红线。

## 安全红线（永久 · 不随档位放宽）

- 执行入口为**非 master** 的当前会话 worktree；[禁止] 写 master。
- 目标机写入按操作类型分属：**git 归 skill**（base clone / fetch / worktree 建删）、**runtime 归入口 `deploy/deploy.sh`**（`build` / `up` / `check` / `test` / `smoke` / `recycle` / 可选 `warm`，见 `./norms/AGENTS-deploy.md`）；[禁止] 直连 `kubectl` / `helm` / 集群 API；[禁止] skill 操作目标机**非 git 文件 / 容器**。
- 不可逆动作失败即停；[禁止] `--force`。
- 只写**当前 worktree**；其他 / 无会话游离态固化归 `and-env-tidy`。

（共享块见 `../_shared/references/safety-redlines.md`；运行时基础定义见 `../_shared/references/base-definition.md`。）

## 需要做的事（义务）

- **[门禁]** 入口为非 master 的当前会话 worktree。
- **[门禁]** 存在改动（相对 master 有 diff 或未提交改动；含文档 / 配置，非仅代码）；否则停下报告，不空跑。
- **[义务]** 当前 worktree 携带的 change 的完成度已判（口径：命名 ∪ diff ∪ **工作树未提交 / 未跟踪**，由 `_shared/worktree_branch_changes.py` 取；三态 `complete` / `incomplete` / `undecidable` 由 `_shared/worktree_merge_check.py --completeness-only` 判；`incomplete` 与 `undecidable` 均列出并交人判、留痕）。
- **[门禁]** **迭代 ↔ change 双向一致**（判据 `./norms/AGENTS-openspec.md` §六「迭代与 change 的关系」）：携带 change 集（口径同上一条）[必须] 被被触碰迭代的 `**change 清单**` 声明（否则「孤儿 change」），清单成员 [必须] 都在携带集内（否则「声明了没做」）——fail-closed；一条分支可承载多个 change（无基数限制）。机械判定由 `../_shared/worktree_merge_check.py` 的 `iteration_binding` 判定块承担（`judge()` 输出 `iteration_binding` 字段，违规原因透出顶层 reasons）。
- **[门禁]** 迭代三件套齐备（存在与对齐判据见 `./norms/AGENTS-docs.md` §1.8「迭代三件套齐备与对齐」）：机械面由 `../_shared/worktree_merge_check.py` 的 `docs_triad` 判定（按当前分支解析迭代目录；`requirements.md` / `design.md` / `test-plan.md` 存在、结构 ⊇ 执行引擎旁模板骨架、互引可检；任一 missing / unfilled / structure / template-broken / broken 即阻断，reasons 直连补课路径）；语义面（R 项 → 技术决策 → needed 层通过标准的链覆盖）由 `and-feature-assess` 产出 findings；本 skill 据其 `recommended_disposition` 计算是否继续（block / needs_human 停下交人）。门禁输入键 = 迭代 / 分支（`--change` 只附带任务完整性报数，不参与证据寻址与三件套判定）。**豁免分支**：纯文档迭代（页脚声明 `**形态**：纯文档` 且引擎机械复核本轮 diff ⊆ 白名单通过，判据 `./norms/AGENTS-docs.md` §1.8「纯文档迭代豁免」）→ `docs_triad` 全 `exempt`，三件套与测试计划义务整体豁免（G3 `not_applicable`，声明与复核结论照常留痕验证报告）；未声明 / 取值未知 / 复核未通过 → 从严照旧阻断。
  报告落点见 `references/verify-standards.md` §八。未齐备 → 停下补齐后重跑，不空跑。
- **[义务]** **change 工件机器名硬编码自查**（advisory，非阻断）：前置门禁环读取 `_shared/worktree_merge_check.py` 判定输出的 `machine_pinning` 字段——命中条目提示改写为机制表述（判据与三态口径唯一权威 `./norms/AGENTS-deploy.md` §九，[禁止] 复述）；`dated` 条目（历史事实形态）与 `exempted_changes`（指针主题）不提示；自查结论与当轮 `machines/active` 环境快照留痕验证报告（供 admit 复判）。命中 [禁止] 阻断闭环。
- **[条件性义务]** 游离态 → 落 `feature/<change>`；有改动 → 提交。
- **[条件性义务]** **验证前本地镜像同步**（本轮改动触及 `skills/` 时）：运行 `python skills/_shared/local_copy_sync.py` 同步本 worktree 运行期副本再进入验证，使测试的 skill = 本轮改的 skill（适用判定与留痕见 standards §二）。
- **[义务]** 合入 master（同步主干）；冲突：机械自动解 / 语义停下交人（见 standards）。
- **[条件性义务]** **change↔代码一致性核对**（见 standards §三）：入参 = 前置门禁**口径**的 change 列表（本步**重取**，不复用前置门禁时刻快照；宿主逐个喂入，不交互选择）；按 finding 的**证据强度**判定——仅**带 `<file>:<lines>` 证据的 CRITICAL** 停下，其余 finding 记账继续；列表为空 → 判「不适用（无关联 change）」并继续；核对报告落迭代目录 `dev-notes/feature/<迭代>/test-reports/`，[禁止] 作为 `and-feature-admit` 门禁输入。
- **[条件性义务]** 经标准入口部署到目标测试环境：先 **ensure-ready**（探就绪读面 `check --json`，含凭据 reason；未就绪驱动入口初始化），再**供给**（skill 直驱目标机 git：确保 base clone → `git worktree add <迭代分支 worktree>` → `cd <worktree>/deploy`）并驱动入口（入口暴露 `warm` 时先驱动预热）`build` / `up`；未就绪处置见 `./norms/AGENTS-deploy.md` §七（② 未就绪 → 提示 + 环境层证据记 `not_executed`，不阻断闭环）。
- **[义务]** 按 `layers` 分层测试：执行顺序与前置闭包按 `../_shared/references/verification-pipeline.md`；三个测试步（unit / systest / e2e）一律经**入口动词 `test --layer`** 执行（unit 先于构建，失败即停；不在 skill 内自跑任何层）；证据落迭代内 `dev-notes/feature/<迭代>/test-reports/latest/<层>/`（`summary.json` + `report.md`）；入口未命中迭代目录时**拒跑**并报「缺迭代目录」（两条合法路径：建迭代目录 / 显式 `EV_ROOT` 沙箱，判据见 `./norms/AGENTS-test.md` §3.2）。
- **[义务]** **长动作一律异步**：`build` / `up` / `warm` 与预计超过分钟级的 `test` 一律用 `test --async` / `build --async` 取句柄，再 `wait --job <句柄>` 轮询（burst 可多轮）；**wait 终态后 [必须] 经 `test --collect --job <句柄>` 收证再推进**（Job Failed 也要收证——失败现场证据价值最高），阶段结论只读 `summary.json`，[禁止] 以 wait 的退出码作测试判定；并按 `./norms/AGENTS-deploy.md` 的长动作义务向会话转述存活与阶段；[禁止] 同步阻塞等待长动作，[禁止] skill 自起后台进程（句柄与 collector 归入口）。
- **[义务]** **内容面审计路由**：读迭代页脚 `**内容面**`（缺省按 `code`）——`article` → [必须] 调 `and-article-validate`；`norm` → [必须] 调 `and-norm-audit`；`design` → [必须] 调 `and-design-audit`；`mixed` 按命中面逐个调用；结论（findings / 判定板摘要 + 报告路径）写入验证报告「内容面审计」小节，[禁止] 调而不记。
- **[义务]** 取证与内容面审计后、推送前 [必须] 调 `and-feature-assess`（`--dir <当前 worktree> --ref HEAD --profile <profile>`），读取 `findings + recommended_disposition`；block / needs_human → 停下交人，allow → 继续；本 skill 自行计算 allowed 并留痕（评估器不做 gate）。
- **[义务]** 验证产物随分支提交。
- **[义务]** 推送分支。

> 义务 [禁止] 被「不适用」或「失败」中断整个闭环——停在报告，不空停（见停止纪律）。

## 停止（目标塌）

入口不符 / 无改动 / 未完成经人判为 apply 未完成 / 语义冲突交人 / **一致性核对报出带 `<file>:<lines>` 证据的 CRITICAL** / 推送或 git 写失败。其余失败记账 + 继续。

## 标准驱动

- 执行入口、验证闭环、档位差异、冲突判定、change↔代码一致性核对、部署驱动、报告体例 [必须] 运行时引用 `references/verify-standards.md`（skill 内部唯一权威）。
- 分层测试与报告落点遵循 `./norms/AGENTS-test.md` §一 / §三。
- 引用基准：AndOps 仓库根（`norms/...` 按仓库根解析）。
- 生命周期契约 [必须] 运行时引用 `../_shared/references/lifecycle-object-contract.md`（A/B/C 唯一权威）：本 skill 执行 `qualify` 阶段动作（`commit` / `compile` / `build` / `test` / `ensure-ready` / `supply-worktree` / `up` / `collect` / `push` / `report`），并 [必须] 创建 / 更新本轮 C 实例表 `dev-notes/feature/<iteration>/lifecycle.json`（对象行随动作更新）；[禁止] 回收动作。

## 反触发

- master 侧准入收口 / 合并 / 归档 → `and-feature-admit`，不在本 skill 范围。
- 环境看管 / **其他与无会话**游离态固化 / 会话回收 → `and-env-tidy`，不在本 skill 范围。
- 普通 git 操作（改文件、rebase 等）不涉及准出 → 不触发本 skill。

## 与共享模块的协作边界

- 执行入口门禁经 `../_shared/worktree_ops_gate.py` 判定（只读）。
- 本 skill 负责编排、冲突判定、部署驱动、报告生成与推送。
