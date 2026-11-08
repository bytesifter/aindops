# Proposal: admit-legacy-branches-and-migrate-dev-notes-layout

## Why

2026-11-08 收口后 master 仍有 4 个 feature 分支被合并门禁拦下：`feature/add-async-test-verbs` 因其迭代目录采用日粒度命名与 master 月粒度引擎（`_ITER_RE`）不匹配形成自引用拦截，其余三分支（`windows-nginx-frontdoor`、`align-machine-dashboard-catalog`、`align-deploy-data-lifecycle`）因旧布局三件套缺失且落后 master 16-17 个提交被拦。同时，今日刚合入的两个已归档迭代目录（`2026.11-allow-verification-mutations`、`2026.11-restore-executor-quota-and-dash-idle-semantics`）采用月粒度命名，一旦 add-async 分支把引擎切到日粒度即成引擎不可解析的「隐形」目录，且 `adjust-iteration-batch-granularity` 设计中「月粒度采纳数为 0」的声明已事实过期。需要一次收口把这 4 个分支全部准入，并把 dev-notes 布局收敛到单一日粒度形态。

## What Changes

- **Round 1 · 引导 admit `feature/add-async-test-verbs`**：用 master 引擎 + 显式 `--iteration 2026.11.07-add-async-test-verbs` 跑门禁（已实测 `allowed: true`，引擎 diff 审计为纯解析面改动、判定逻辑零改动）；显式路径跳过页脚分支自动确认，由 AI 人工核验页脚身份锚并在收口报告留痕；一并归档该分支承载的两个 change（`add-async-test-verbs` 17/17、`adjust-iteration-batch-granularity` 8/8）；合并后引擎切换到日粒度批次。
- **Round 2 · 三分支正常 admit**：`windows-nginx-frontdoor` / `align-machine-dashboard-catalog` / `align-deploy-data-lifecycle` 逐个 rebase 取齐 master（获得日粒度引擎与今日合入内容）→ 把旧布局三件套（`dev-notes/{proposals,requirements,test-plans}/<change>/README.md`）迁移到新迭代目录，目录名按受理日（各 change proposal 首次提交日）命名 → 同步导致既有证据指纹全部过期，按各自 test-plan 的表态重跑证据 → 正常门禁合并、归档、删分支。
- **三件套迁移目录名（受理日语义，权威 = adjust-iteration-batch-granularity 设计 D1）**：
  - `2026.11.07-windows-nginx-frontdoor`（受理 2026-11-07 20:09）
  - `2026.11.08-align-machine-dashboard-catalog`（受理 2026-11-08 00:20）
  - `2026.11.08-align-deploy-data-lifecycle`（受理 2026-11-08 00:41）
- **月粒度存量改名（修正投影而非遗留声明）**：`2026.11-allow-verification-mutations` 与 `2026.11-restore-executor-quota-and-dash-idle-semantics` 改名为受理日命名（受理日均待 apply 时按 proposal 首次提交实测）+ 页脚批次行同步 + 测试计划留痕一句，保持「格式单一」哲学不破例。
- **过期声明修正**：`adjust-iteration-batch-granularity` 归档设计中「零存量迁移」声明修正为「存量 2 个，已迁移」，消除规范与现实矛盾。
- **语义冲突复核（必做检查项）**：`configure-monitor.sh` 被 `align-machine-dashboard-catalog` 与已进 master 的 `restore-executor-quota-and-dash-idle-semantics` 双改，Round 2 同步该分支时人工复核语义冲突（发现真实语义冲突即停下交人）。

## Capabilities

### New Capabilities

（无——本 change 为治理收口与文档布局迁移，无新系统能力）

### Modified Capabilities

（无——无 spec 级行为变化，`.openspec.yaml` 已声明 `skip_specs: true`）

## Impact

- **引擎（随 Round 1 合并自动切换）**：`.opencode/skills/_shared/dev_notes_layout.py`、`worktree_merge_check.py`（正则/文案/提示）、`templates/dev-notes/*` 与 `templates/qualify-report.md`（格式说明）、`tests/test_dev_notes_templates.py`、`tests/test_worktree_merge_check.py`——全部来自 add-async 分支既有实现，本 change 不新写引擎代码。
- **dev-notes/**：新增 3 个迭代目录（三件套迁移 + 证据归位）；2 个已归档月粒度目录改名；`dev-notes/README.md` 布局说明由引擎变更带动的口径核对。
- **openspec/changes/archive/**：归档 5 个 change（add-async-test-verbs、adjust-iteration-batch-granularity、windows-nginx-frontdoor、align-machine-dashboard-catalog、align-deploy-data-lifecycle）；修正 1 个归档 design 的过期声明。
- **deploy/**：`configure-monitor.sh` 语义冲突复核。
- **远端与目标机**：master 两轮推送、4 个 feature 分支合并后删除、master 集成验证（两轮 admit 各一次，Round 1 为 unit-only 宽松档可豁免档位按当日口径执行）。
- **执行纪律**：全程宽松模式仅限 profile unit-only（仅集成验证证据强度放宽）；合并门禁 G3 与安全红线永不放宽；[禁止] `--force` / `-D`；语义冲突必须停下交人。
