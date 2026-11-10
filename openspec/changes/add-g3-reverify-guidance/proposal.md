# Proposal：G3 重验指引字段

## Why

qualify `not_executed` 记账 → admit G3 拦截 → 回 qualify 重验补证，是合并门禁的常态循环。目前拦截后的「重验交接块」全靠人工转录判定器输出与工作区事实，2026-11-09 的实际交接块中发生了两处漂移：主干落后写成 behind 1（实际 29），机器指针改绑（115→101）未随块传递。根因是 G3 判定器（`_shared/worktree_merge_check.py` 的 `judge()`）握有全部重验所需事实——`expected_fingerprint` 在引擎内已计算但不透出、义务单位清单在判定循环内现算、机器指针可读未读——却没进输出，恢复信号不可机器消费，每次循环都重演一次手工转录与漂移风险。

## What Changes

- `judge()` 输出新增 **`reverify` 指引块**（仅 `allowed=false` 时填充，`allowed=true` 为 `null`）：
  - `expected_fingerprint`：当前树代码指纹——重验产出的 pass 证据必须对齐的目标值；
  - `needed_layers`：按机器读表态段（test-stances）推导的激活层 → 义务单位清单（声明面缺失时按现有退化规则给退化单位）；
  - `machine_pointer`：`.opencode/machines/active` 声明值，缺失 / 畸形时 `null` 并入 notes（指引字段不参与判定，不新增阻断）；
  - `master_ahead_commits`：待合并分支落后 master 的提交数（informational，取不到为 `null`）。
- 双消费 skill 门禁声明各加一句：阻断时 `reverify` 字段透传为重验 / 交接事实基座（qualify 重验编排、admit 未合并原因区交接）；两 skill `SKILL.md` frontmatter `version` 提升（行为正文变更，`AGENTS-skill.md` §版本）。
- 引擎 docstring 增 `reverify` 输出契约段（机械契约唯一权威，双 skill 指针消费）。
- **纯增量**：`allowed` / `reasons` / `per_layer` / `per_check` 等既有字段语义零变化，G3 判据零放宽——指引块只是把判定器已知事实透出，不是豁免通道。

## Capabilities

### New Capabilities

（无——本仓不设 specs，`AGENTS.md` §六.9；本 change 已在 `.openspec.yaml` 声明 `skip_specs: true`）

### Modified Capabilities

（无——G3 门禁行为判据不变，仅输出契约增列；能力行为归 skill 随包文件，不落 specs）

## Impact

- **代码**：`skills/_shared/worktree_merge_check.py`（`judge()` 结果体 + docstring；纯标准库不变）；`skills/_shared/tests/test_worktree_merge_check.py`（三态 / 边界用例）；装配面 `.opencode/skills/_shared/` 经 `local_copy_sync.py` 镜像同步（`check_skill_copy_sync.py` 守护）。
- **skill 契约**：`and-feature-qualify`、`and-feature-admit` 的 `SKILL.md`（version bump）与 `references/verify-standards.md` / `references/integration-standards.md` 门禁段各一句透传声明。
- **消费方兼容**：JSON 输出纯增字段，AI 消费层与收口 / 验证报告向后兼容。
- **norms 零改动**：G3 判据权威（`AGENTS-test.md` §3.1/§3.2）与纯文档豁免条款均不动；`reverify` 属单一引擎产出的行为契约，归 skill 随包维护（`AGENTS.md` §六.8 Q1）。
- **实施时序**：于本 change 自有 worktree（分支 `feature/add-g3-reverify-guidance`）实施，代码任务前置 = `fill-concept-doc-norm-gaps` 收口合并进 master（迁址先行解堵绑定基数 = 2，收口归 qualify / admit 流程）——本 change 工件在 proposal 期临时落点（该在飞迭代的 worktree）即已触发分支绑定基数 = 2（fail-closed），必须迁出。
