# Proposal

## Why

团队的 AI-native 迭代已实际运行两周（2026-09-25 至 2026-10-09，跨 andops / myagent / opencode-plan-mate / ops-tools 四仓），但"是否在加速进化"目前只有主观感觉，缺少可复现的度量。需要一个**无倾向的数据分析报告**：把度量口径、增长曲线、以及在数据面前被证实或被证伪的若干结论完整摊开，让"加速"这一判断可被独立复核，而不是停留在印象层面。

分析过程中同时暴露一个规范缺口：文档分层的迭代层（`dev-notes/`）枚举里没有任何位置承载"分析报告"（`governance/ requirements/ proposals/ test-plans/ test-reports/` 均不匹配）。按 `norms/AGENTS-docs.md` 自身的"未定义文档类型"规则，需要人工裁定归属；本变更采用"新增类型"这一裁定。

## What Changes

- 迭代层新增 `dev-notes/analysis/<topic>/` 子目录，作为**分析报告**落点（对内、过程产物、数据证据，与 `test-reports/` 同层同类）。
- 扩展文档分层规范，把 `analysis/` 纳入枚举：
  - `norms/AGENTS-docs.md` §1.8（四层结构）
  - `norms/agents-defaults.yaml`（`layout.dev_notes`）
- 产出分析报告 `dev-notes/analysis/iteration-efficiency/`（AI-native 迭代效率分析报告），基调为"假设 -> 数据 -> 判决"：
  - 明确度量口径（双层：铸造厂/工厂；分母三选一；rename-aware）
  - 增长曲线与回路指标
  - 显式列出**被推翻的旧指标**（如"身份存活率 48%"实为改名、相关分析中的子集恒等式）
  - 附可复现命令
- （可选）新增 `skills/_shared/` 下的统计脚本，使报告数字可一键复现。

无代码行为、CLI、skill 契约变更。

## Capabilities

### New Capabilities

无（本变更不改动任何 skill / CLI 的行为契约）。

### Modified Capabilities

无。

纯文档 + 规范（docs/tooling）变更，无 spec 级行为变化，已在 `.openspec.yaml` 设置 `skip_specs: true`。

## Impact

- 规范层：`norms/AGENTS-docs.md` §1.8、`norms/agents-defaults.yaml`（`layout.dev_notes` 枚举）。
- 文档层：新增 `dev-notes/analysis/iteration-efficiency/`。
- 审计面：`and-norm-audit` 及文档类型审计需要认识新类型（避免把 `analysis/` 判为"未定义归属"），需在规范中显式登记。
- 无代码、无 CLI、无 skill 行为面变更。
