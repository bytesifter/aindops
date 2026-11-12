# Proposal：issue-ledger 独立问题台账

## Why

问题台账现在寄生在 `docs/roadmap.md` §7.1：roadmap 是对外规划层，回答「往哪走」；问题台账是过程状态，回答「哪里坏了、谁去修、何时关闭」。两者语义不同，却共用一份文档。两天内条目从 12 涨到 28（待修 19 / 已派发 2 / 暂缓 4 / 已关闭 3），roadmap 被 bug tracker 化，方向内容被埋；同时台账没有关闭复核、归档与单写者约束，继续增长只会更重、更易冲突。

## What Changes

- 新增 `dev-notes/issues.md` **单文件常驻台账**：开放表（待修 / 已派发 / 暂缓）+ 已关闭索引；`F-xx` 稳定键，不复用不重排。
- 在 dev-notes 顶层规则中增加「常驻台账页」例外（非动作目录、非动作实例、单文件、活台账、可被 master 侧 skill 直接更新、不参与门禁）。
- `docs/roadmap.md` §7.1 删表改**指针**，roadmap 只保留方向内容；§十治理约定同步。
- 「发现即登记」改为**单写者模型**：feature 侧（`and-feature-qualify`）在验证报告写「去向 / 待登记清单」，master 侧（`and-feature-admit` / `and-env-tidy` / `and-feature-discard`）统一登记进台账并在关闭时移入已关闭索引。避免单文件在多分支并发编辑产生合并冲突。
- 迁移存量 28 条：19 待修 + 2 已派发 + 4 暂缓入开放表；3 已关闭入已关闭索引；编号保留。
- 可选守卫 `check_issue_ledger.py`：ID 唯一、状态闭集、已派发必须有 change、closed 不进开放表。

## Capabilities

本仓不设 `openspec/specs/`（根 `AGENTS.md` §六.9）；本 change 为纯文档 / 规范 / 流程调整，无 spec 级行为变更。`.openspec.yaml` 设 `skip_specs: true`，不创建 spec delta。

- **New Capabilities**：无
- **Modified Capabilities**：无

## Impact

- `norms/AGENTS-docs.md` §1.8（dev-notes 顶层规则：常驻台账页例外）与 `norms/agents-defaults.yaml` 的 `layout.dev_notes`
- `dev-notes/README.md`（动作分类学总账：常驻页说明）
- `docs/roadmap.md` §7.1 / §十（删表改指针、版本递增）
- `skills/and-feature-qualify/references/verify-standards.md` §八、`skills/and-feature-admit/references/integration-standards.md` §八（发现即登记的单写者口径；镜像副本同步）
- 新增 `dev-notes/issues.md`；可选 `skills/_shared/tests/check_issue_ledger.py` 与测试
- `openspec/config.yaml` 的 `context` 目录总图补 `dev-notes/issues.md`
- 不涉及 API、运行时依赖、部署与镜像
