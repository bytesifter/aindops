# Proposal

## Why

迭代层 `dev-notes/` 的五个子域中，`requirements/`（迭代需求）与 `proposals/`（迭代技术方案）是「孤儿」——`agents-defaults.yaml` 只有一行注释（「迭代需求」「区别于 docs/technical/ 的全局技术方案」），没有任何规范正文定义目录分组与文件命名，导致这两个产物在实际项目中无家可归或各自为政。同时，`docs/` 与 `dev-notes/` 作为完整文档（权威），与 openspec 落地层（加工工具/引用）的边界没有在规范中明确——`AGENTS-project.md` §6.3 已隐含「技术方案不得以 change 的 design.md 临时充当」，但缺一句显式声明。

探索阶段已确认三个决策：① 全部子域按 feature 分目录（方案 B，与 test-plans/test-reports 同构）；② dev-notes/docs 是完整文档 = 权威，openspec 是加工/引用层；③ 文件命名对齐 test-plans 的 README + 按需拆篇模式。

## What Changes

- **修改** `./norms/AGENTS-docs.md` §1.8 迭代层：补全 `requirements/` 与 `proposals/` 的落点 + 目录分组 + 文件命名规则（按 feature 分目录，kebab-case；README.md 总览 + 按需拆篇）
- **修改** `./norms/AGENTS-docs.md` §1.8 迭代层：补一句「dev-notes/docs 是完整文档（权威），openspec 落地层是加工/引用层」的边界声明
- **修改** `./norms/agents-defaults.yaml` `layout.dev_notes`：`requirements/` 与 `proposals/` 注释补全为「按 feature 分目录 + README 拆篇」结构
- 本 change 为纯规范正文变更，不产生任何行为 spec 变更，`.openspec.yaml` 声明 `skip_specs: true`（对齐 `AGENTS.md` §六.9）。

## Capabilities

### New Capabilities

无（本 change 为规范内容变更，已声明 `skip_specs: true`，不建行为 spec）。

### Modified Capabilities

无（不修改任何 `openspec/specs/` 下能力）。

## Impact

- **规范体系**：`./norms/AGENTS-docs.md` §1.8 迭代层补全 requirements/proposals 规则 + 权威/引用边界；`./norms/agents-defaults.yaml` `layout.dev_notes` 注释同步；`AGENTS-docs.md` 元数据「最后更新 / 版本」更新（对齐 §六.2）。
- **程序项目**：迭代需求与迭代技术方案获得明确落点与命名规则，与 test-plans/test-reports 同构，形成「需求 → 方案 → 计划 → 报告」一条 feature 证据链。
- **无代码 / 无 API / 无 spec 变更**：不触碰任何 `openspec/specs/`、`skills/`、`cli/`、`.opencode/`。
