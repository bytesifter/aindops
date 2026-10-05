# Design

## Context

See `proposal.md` - Why。现状（已在 andops 仓库核对代码）：

- **部署约定三处复述**：`verify-standards.md §五`、`integration-standards.md §九`、`governance-standards.md §清理` 各写一遍「驱动项目部署入口 / seed 由 skill 给 / 前缀由入口合成」，无单一权威；集群操作纪律（变更经入口、验证可直连）从未成文，全仓无 `kubectl`/`helm`（恰好成立而非规则）。
- **步骤二态**：`and-verify` 步骤结局只有「执行 / 停」（`verify-standards §七`）；`norms/AGENTS-test.md §3.2` 已有「未执行层记『未执行』不阻塞」口径，但流程在部署步骤即停，到不了报告。相对照，`and-integrate` Step 5 已是「非门禁（失败仅出报告）」——同一"驱动不了"事实，verify 停、integrate 降级。
- **关联 1:1 命名**：`worktree_inventory.py` L262 `change_to_branch` 按 `"feature/" + change.name` 匹配；`worktree_classify.py` `change_by_branch[branch]` 单值。多 change 分支上，第二个 change 关联为 `None`；in-progress 门控只看名字匹配的那个，搭车的未完成 change 漏过 `pending_merge`。
- **标准↔脚本漂移**：`integration-standards.md §三` 档位 1 判据列「三类任务勾选」，`worktree_merge_check.py` 的 `judge()` 未实现（档位 1 直接 `allowed=True`）。
- **发布无主**：`AGENTS-project.md §5.3` 规定「master 测试通过后打 tag」，但 2026-09-27 的 design 显式排除「tag 不进 skill 收尾链」；`and-integrate` Step 5（部署 master + 完整测试）已观测到「master 测试通过」，触发点在手、动作无主。
- **master 状态**：`and-integrate` Step 4 `git add -A`（收口提交）+「领先即发布」；`add -A` 会连 master 历史滞留一起扫。
- **保留阈值内嵌**：`session_idle_days = 15` 写在 `governance-standards.md §79` / SKILL / 两契约，未按 §六.5 集中到 `agents-defaults.yaml`。

## Goals / Non-Goals

**Goals:**
- 三件套契约自洽：部署约定单一权威、步骤三态、change 完整性门禁、master 状态边界清晰、保留阈值可配。
- 让「无运行时产物」的变更不再卡死；让「未完成 change」的分支在 feature 侧即被拦下、在 master 侧不被静默吞掉。
- 为未来发布能力留出干净的接缝（`and-release`），不改变现有验证 / 集成 / 看管职责。

**Non-Goals:**
- 不实现 `and-release`（仅建占位桩）。
- 不改 `cli/`（不新增「规划中」过滤；桩靠内容声明未实现）。
- 不改项目 `deploy/`（跨仓配套，另仓）。
- 不改 `and-*` 审计类 skill。
- 不引入「废弃」change 终态（OpenSpec 无此态；放弃 = 从分支删除）。

## Decisions

### D1: 集群操作契约单一权威（`_shared/references/`）

- **决定**：抽一份共享契约，写两档规则——运维变更动作（集群部署 / 应用部署 / 应用升级）`[必须]` 经**项目部署入口**，`[禁止]` skill 直接变更集群；测试验证类访问（读状态 / 探针 / 日志）可直接访问。三 skill 改为指针引用。
- **理由**：三处复述违反 `AGENTS.md §六.7`（主题单一权威）；且每分支隔离模型（`ns=<前缀>-<seed>`）成立的前提是「所有变更经入口合成 ns」，该依赖此前无人声明。
- **措辞**：写「项目部署入口」，不点名 `deploy.sh`（`deploy.sh` 只是某项目实例；沿用既有「不绑定具体项目实现」原则）。
- **Alternatives**：内联三处——否决（漂移风险 + 违反单一权威）。

### D2: 验证步骤三态（执行 / 不适用 / 阻塞）

- **决定**：`and-verify` 步骤结局补第三态「**不适用**（报告记『未执行』，继续）」；仅当「目标依赖该步骤且做不成」才「阻塞（停）」。判定由 AI 现场按目标依赖判；机器只保证「未执行」标记的**格式**供 `and-integrate` 门禁解析。
- **理由**：`AGENTS-test §3.2` 已承认「某层可未执行」，但流程二态把「不适用」误当「阻塞」，连带掐死报告与推送（实测 `retire-local-secret-file`）。
- **Alternatives**：硬编码「无运行时产物即跳过」枚举——否决（过机械，且判定应相对目标）。

### D3: change 完整性门禁（分支=单元）

- **决定**：
  - **关联模型**：分支携带的 changes = 命名匹配 `feature/<C>` ∪ 分支相对 master 的 diff 命中 `openspec/changes/<C>/`（三点 diff，排除 `archive/`）。改动 `worktree_inventory.py`（关联）+ `worktree_classify.py`（`change_by_branch` 单值→列表，任一 in-progress 即不可合并）。
  - **complete 判定**：落 `_shared/worktree_merge_check.py`（复用既有 `tasks.md` 读取），deterministic 输出 `tasks_total/tasks_done/incomplete`；`and-verify` 与合并门禁同源消费。
  - **前置门禁**：`and-verify` 干活前判定「分支携带的 changes 全 complete」，否则停下报告。
  - **补漂移**：`integration-standards §三` 档位 1「任务勾选」落进脚本（让标准说的 = 脚本做的）。
  - **显式报因**：`and-integrate` 对未完成（in-progress）分支记「未合并（原因）」，不再静默。
  - **无废弃档**：OpenSpec 只有 `in-progress`/`complete`；放弃某 change = 从分支删除（不再被携带）。
- **理由**：命名匹配 1:1 使多 change 分支的第二个 change 隐形，in-progress 门控失效（搭车漏过）；标准声明的判据未实现（空头）。
- **Alternatives**：显式声明（`.openspec.yaml` 加 branch 字段）——否决（漏声明 = 静默空头，比漏判更危险）；强制 1:1——否决（与现实冲突）。

### D4: `and-release` 占位桩

- **决定**：新增 `skills/and-release/SKILL.md`，正文显式声明「占位 · 未实现；被调用即停下报告，不执行任何动作」，`description` 标注未实现。不动 `cli/`。
- **理由**：`cli/src/opencode.ts` 对 `skills/and-*` 一律派生 command（无「规划中」过滤），故桩的安全性**必须**靠内容自声明；「啥都不做」的静默空转会被 agent 误用。
- **翻转记录**：2026-09-27 的 design 曾定「tag 不进 skill 收尾链，由人工/CI 执行」。本 change 建桩即**推翻**该决定；但桩阶段不动 `AGENTS-project.md §5.3`，待 `and-release` 真实现时再改规范并认旧决定。
- **Alternatives**：改 CLI 加「planned」过滤使桩不可调用——否决（动进程面大，且失去命令级「未来规划」提示）。

### D5: master 状态边界（integrate = 本次产物）

- **决定**：`and-integrate` = 合并 + 归档 + 提交 / 发布**本次运行产物**（merge 提交 + 归档产物 + 集成报告），仍是唯一写主干；**不碰** master 历史滞留——若进入时 master 已脏（非本次产物）→ 停下报告，不擅自纳入。发布动作暂留 integrate；`and-release`（未来）只管版本 / tag。
- **理由**：对称——verify 取 master 不判它（信任源），integrate 倒 master 不判它（容器）；「唯一写主干」要求 integrate 仍是 writer，故不能把提交 / 发布整体外移给一个空桩。
- **Alternatives**：纯合并把提交 / 发布全交 release——否决（release 是空桩 → 合并推不出去）；`add -A` 连历史滞留一起收——否决（碰 master 既有状态）。

### D6: 保留阈值集中可配

- **决定**：`session_idle_days` 15 → **2**（天），并从 skill 内嵌挪到 `norms/agents-defaults.yaml`；skill 运行时读取该值作 `--idle-days` 默认，`--idle-days` 仍可覆盖；共享模块保留兜底默认（2，用于目标项目缺 `agents-defaults.yaml`）。
- **理由**：§六.5「可迭代默认值集中 `agents-defaults.yaml`」；大量迭代下 15 天过长。回收只删旧会话、不丢代码（未合并分支走「先固化后回收」），缩至 2 天代价可接受。
- **Alternatives**：留 skill 内嵌——否决（违反 §六.5）。

## Risks / Trade-offs

- **[三态判定靠 AI → 可复现性下降]** → 机器保「未执行」标记格式 + 门禁解析口径固定；判定范围仅限「目标是否依赖该步骤」。
- **[diff 派生关联误纳非本分支 change]** → 仅取 `openspec/changes/` 直接子目录、排除 `archive/`；命名匹配为主、diff 为辅。
- **[桩被误调用]** → 内容显式「未实现，立即停」+ `description` 标注。
- **[目标项目无 `agents-defaults.yaml`]** → 共享模块保留兜底默认（2）；不改变「模块不内嵌业务常量」的口径（兜底常量已存在）。
- **[integrate 进入时 master 脏就停 → 变相阻塞]** → 历史滞留本应罕见（根因是旧门控 bug，已修）；停下报告交人工，不擅自收拾。
- **[跨仓 `deploy.sh` 仍不接受 seed]** → 本 change 不动 deploy（另仓）；三态使「入口不就绪」对**无运行时产物**的变更可降级记账而非硬停。

## Migration Plan

1. 新增 `skills/_shared/references/`（集群操作契约，暂名 `deploy-contract.md`）；三 skill 改指针引用、删复述。
2. `and-verify` 三态：改 `verify-standards §三/§七` + `SKILL.md`。
3. change 完整性：改 `_shared/worktree_inventory.py`（关联：命名 ∪ diff）、`_shared/worktree_classify.py`（分支多 change 门控）、`_shared/worktree_merge_check.py`（complete 判定）+ 各自 `references/` 契约 + `tests/`；`and-verify` 加前置门禁；`and-integrate` 显式报因；补 `integration-standards §三` 档位 1。
4. 新增 `skills/and-release/SKILL.md`（占位桩）。
5. `and-integrate` master 状态边界：改 `SKILL.md Step4` + `integration-standards §六` + `report-template.md`。
6. `session_idle_days`：`norms/agents-defaults.yaml` 新增；SKILL / `governance-standards` / 两契约改为读取；共享模块兜底 2。
7. 执行 `and update`（源仓库场景）重生 `.opencode/`。
8. 验证：`python -m pytest skills/_shared/tests/` 通过；grep 确认无复述残留 / 旧口径（`add -A` 全收、in-progress 静默跳过、§三档位1 声明未实现）；`openspec validate converge-ops-skill-contracts` 通过。

**Rollback**：复原上述文件即可，无数据迁移。

## Open Questions

- 集群契约的文件名（`deploy-contract.md` 暂名）与 `_shared/references/` 内组织——实施时定，不影响结构与任务。
- `and-release` 桩的 `version`（`0.0.0` 占位 vs `0.1.0`）——实施时定。
