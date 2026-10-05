# Proposal

## Why

运维三件套（`and-verify` / `and-integrate` / `and-local-governance`）与共享引擎 `_shared/` 在连续多轮迭代后积累了若干**契约接缝**，并已在实测中造成死路（「验证跑完、master 合不了」）：

- 部署入口约定被三个 skill 各复述一遍、无单一权威；集群操作纪律（变更经入口、验证可直连）从未成文。
- 步骤只有「执行 / 停」两态，缺「不适用」——无运行时产物的变更会卡死在部署步骤，且连带掐死报告与推送。
- 合并路径从不校验 change 完整性：`and-integrate` 对未完成（in-progress）分支静默跳过不说原因；`integration-standards` §三声明的「任务勾选」判据在 `worktree_merge_check.py` 中未实现（标准↔脚本漂移）。
- 发布（tag）无归宿（`and-integrate` 持续集成，不应等于发布）；master 状态处理边界含糊。
- 会话保留阈值 `session_idle_days = 15` 天过长且内嵌 skill，未按「可迭代默认值集中」放 `agents-defaults.yaml`。

本 change 一次性收敛上述接缝，使三件套的契约自洽、单一权威。

## What Changes

- **集群操作契约单一权威**：抽 `skills/_shared/references/` 一份集群操作契约——运维变更动作（集群部署 / 应用部署 / 应用升级）`[必须]` 经项目部署入口，`[禁止]` skill 直接变更集群；测试验证类访问（读状态 / 探针 / 日志）可直接访问。三 skill 改为指针引用，不再各自复述。
- **验证步骤三态**：`and-verify` 步骤结局由二态（执行 / 停）改为三态——**执行** / **不适用**（报告记「未执行」，继续）/ **阻塞**（停）。无运行时产物时，部署与系统内 / e2e 记「不适用」，不阻断；只有「目标依赖该步骤且做不成」才停。
- **change 完整性门禁**：分支 = 合并单元；「分支携带的 changes」= 命名匹配 `feature/<change>` ∪ 分支相对 master 的 diff 命中 `openspec/changes/<name>/`；要求全部 `complete` 方可合并。`and-verify` 加前置门禁（未完成即停）；`_shared` 出确定性 complete 判定（verify 与合并门禁同源消费）；补 `integration-standards` §三档位 1「任务勾选」漂移；`and-integrate` 对未完成 change 显式报原因（不再静默吞掉）。
- **新增 `and-release` 桩**：`skills/and-release/`（占位 · 未实现），被调用即停下报告「尚未实现」，不执行任何动作；Command 派生照常（平台不内建「规划中」过滤，不动 `cli/`）。
- **master 状态边界收敛**：`and-integrate` = 合并 + 归档 + 提交 / 发布**本次运行产物**（唯一写主干），不碰 master 历史滞留；`and-release`（未来）只管版本 / tag。
- **保留阈值**：`session_idle_days` 15 → 2（天），并从 skill 内嵌挪到 `norms/agents-defaults.yaml`。

## Capabilities

### New Capabilities

无。本 change 为 skill **行为正文变更**（正文在 `references/`，不动采用声明 spec），`.openspec.yaml` 声明 `skip_specs: true`。新增的 `and-release` 为**占位桩**（未实现，不构成可采用的系统行为），其采用声明 spec 待其真正实现时另建。

### Modified Capabilities

无（沿用 `restructure-ops-skills` / `add-branch-env-lifecycle` 的「行为正文变更不同步 spec」口径）。

## Impact

- **`skills/`**：
  - 新增 `skills/and-release/SKILL.md`（占位桩）。
  - 新增共享契约 `skills/_shared/references/`（集群操作契约）。
  - `skills/and-verify/`（SKILL + `references/verify-standards.md`）、`skills/and-integrate/`（SKILL + `references/integration-standards.md` + `references/report-template.md`）、`skills/and-local-governance/`（SKILL + `references/governance-standards.md`）。
  - 共享引擎：`_shared/worktree_inventory.py`（关联：命名 ∪ diff）、`_shared/worktree_classify.py`（分支多 change 门控）、`_shared/worktree_merge_check.py`（change 完整性判定），及其 `references/` 契约与 `tests/`。
- **`norms/`**：`norms/agents-defaults.yaml` 新增 `session_idle_days: 2`。
- **不涉及**：`cli/`（不新增过滤，桩靠内容声明未实现）、项目 `deploy/`（跨仓配套，另仓）、`.opencode/` 生成物（后续 `and update` 再生）。
