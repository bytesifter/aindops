# Proposal

## Why

测试主题闭环缺「事后证据」：`AGENTS-test.md` 规划了测试分层、目录、测试计划（Test Plan）与过程，但**没有测试报告**——三阶段（单元/系统内/端到端）测试跑完，结果不留存、不汇总、不落盘，归档只要求「确认无回归」而无证据留痕。同时文档体系无分层：`docs/` 混装「规划 + 对外 + 执行证据」，治理报告落在 `.and-governance/`、测试计划落在 `docs/testing/`（不在 `layout.docs` 里）、迭代技术方案与需求无固定落点——执行阶段产物（报告/需求/方案）「无家可归」，违反 `AGENTS-docs.md` §1.2「未定义文档类型规则」。

## What Changes

- **建立文档体系四层模型**（权威源 `AGENTS-docs.md` 新增一节）：
  - 层 1 对外层：`articles/`（宣传文章）
  - 层 2 顶层规划层：`docs/`（roadmap / architecture / technical=全局技术方案与流程 / user-guide / api-reference / getting-started）——稳定、对外、讲「系统长什么样」
  - 层 3 迭代层：**新增 `dev-notes/` 独立目录**——过程、对内、记录「这次迭代实际做了什么」
  - 层 4 落地层：`openspec/`（保持现状，独立目录不动）
- **新增迭代层 `dev-notes/`**，含四个子域：
  - `governance/`：治理报告（**迁移**自 `.and-governance/reports/`）
  - `requirements/`：迭代需求（与 openspec proposal 语义重叠，但迭代=团队多人多任务、openspec=一次 change）
  - `proposals/`：迭代技术方案（区别于 docs/technical/ 的全局技术方案）
  - `test-plans/`：测试计划（**迁移**自 `docs/testing/`，按 feature 分目录）
  - `test-reports/`：测试报告（**新增**，按 feature 分目录，三阶段各一份：`unit-report.md` / `integration-report.md` / `e2e-report.md`）
- **`AGENTS-test.md` 补测试报告**：定义测试报告为 feature 级成果物，落 `dev-notes/test-reports/<feature>/`，三阶段各一份，记录用例数/通过/失败/覆盖/风险；测试计划落点由 `docs/testing/` 改为 `dev-notes/test-plans/`
- **`AGENTS-worktree-governance.md` + skill 报告落点迁移**：治理报告由 `<master worktree>/.and-governance/reports/` 改为 `<master worktree>/dev-notes/governance/`
- **`AGENTS-docs.md` §1.7 收窄**：`docs/technical/` 语义定位为「全局技术方案/流程」；迭代技术方案归 `dev-notes/proposals/`
- **`agents-defaults.yaml` layout 更新**：新增 `dev-notes/` 结构；`worktree_governance.reports_dir` 改；`docs/` 不再含 `testing/`

## Capabilities

### New Capabilities

<!-- 无：不引入新的 skill 行为契约；测试报告/迭代层为规范文档定义，不进 spec（符合 AGENTS.md §六.9：规范内容走 skip_specs，spec 只收 skill 行为契约） -->

### Modified Capabilities

- `and-worktree-governance`：`治理报告落盘` Requirement 的报告落点由 `.and-governance/reports/` 改为 `dev-notes/governance/`（skill 行为契约变化，需 delta spec）

## Impact

- 修改（规范文档，走规范变更）：`norms/AGENTS-docs.md`（四层模型 + §1.7 收窄）、`norms/AGENTS-test.md`（测试报告 + 测试计划落点迁移）、`norms/AGENTS-worktree-governance.md`（报告落点）、`norms/agents-defaults.yaml`（layout.dev_notes + reports_dir）、`AGENTS.md` §二（层归属表，若需）
- 修改（skill 行为契约，走 spec）：`openspec/specs/and-worktree-governance/spec.md`（`治理报告落盘` Requirement 落点）、`skills/and-worktree-governance/SKILL.md`（硬编码路径）、`skills/and-worktree-governance/references/report-template.md`（路径）
- 存量迁移：`.and-governance/reports/<时间戳>.md` → `dev-notes/governance/`；`docs/testing/` 若存在 → `dev-notes/test-plans/`
- 外部影响：审计类 skill（and-design-system-audit / and-norm-audit）运行时经根 AGENTS.md 定位规范、不写死目录，天然兼容四层模型
- 行为影响：三阶段测试报告成为 feature 级强制成果物；治理报告、测试计划换落点（存量渐进迁移，新遵循）
