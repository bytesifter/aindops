# Proposal

## Why

团队在探索 AI-native 软件工程形态的讨论中形成了完整观点链（岗位消失 → 事×参与度组织 → 价值抉择底线 → 迭代转队列 → 人变判断者/出资者），并核对了现成理论锚点（Sheridan 自动化级别、Fitts' List、Meaningful Human Control、SE 3.0 等）。这些讨论值得沉淀为一篇可发布的技术文章，向业界传达"AI-native 软件工程的组织形态"立场，同时验证团队自身的愿景主张。当前仓库无 `articles/` 产物，本文为该系列首篇。

## What Changes

- **新增 `articles/` 目录与首篇文章**：`articles/ai-native-software-engineering-shape.md`（AI-native 软件工程：岗位消失之后，软件工程还剩什么）。
- 文章为单一连贯编号正文（AGENTS-article.md §3.1：`## 一、` 开篇 + `## 二~八、` 正文，标题内容化，无元信息块）。
- 内容覆盖八节：为什么重想软件工程 → 传统岗位定义职责 → 职责定义参与者 → 事×参与度（定义/执行/评审/验收/审计）→ 功能分配 → 价值抉择底线 → 迭代转队列 → 人变判断者/出资者。
- 引入理论锚点作为可核实出处（①）：Sheridan & Verplank 1978 自动化级别、Fitts' List / HABA-MABA（含 arXiv 2505.04722）、Meaningful Human Control（Article 36 / NATO STO / TNO）、SE 3.0（arXiv 2410.06107）、Human-in/on-the-loop；业界观察标 ②（如"岗位拆解"观察）。
- 观点陈述显式标注为作者主张/观察（AGENTS-article.md §3.4 ②），无无中生有断言。
- **BREAKING**：无（纯新增文章产物，不影响任何规范或 skill 行为契约）。

## Capabilities

### New Capabilities

无。

### Modified Capabilities

无。

> 本 change 为 `articles/` 技术文章产物（触发层，撰写 articles 类文章）。按 `AGENTS.md` §六.9（规范内容变更走 `skip_specs`，`openspec/specs` 仅保留 skill 行为契约）与 AGENTS-article.md（文章不建行为 spec）在 `.openspec.yaml` 声明 `skip_specs: true`，不建行为 spec。

## Impact

- **新增**：`articles/` 目录 + `articles/ai-native-software-engineering-shape.md`。
- **不修改**：`AGENTS-*.md` 规范文件、`skills/`、`openspec/specs`、`docs/process-vision.md`。
- **系统/环境**：无（纯文章产物）。
- **测试**：文章按 AGENTS-article.md 规范自检（连贯编号正文 / 标题内容化 / 事实纪律 / 红线），并可用 validate-article skill 校验。
