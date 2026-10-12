# Design

## Context

动机见 `proposal.md` - Why。约束：`norms/AGENTS-docs.md` §1.8 是「文档分层（产物落点）」的唯一权威，现定义 `dev-notes/requirements/<feature>/README.md` 为「需求总览：需求清单 + 优先级 + 判据摘要」+ 拆篇；§三 是「变更-文档映射」权威；§六.9 要求规范内容变更走 `skip_specs`。规范管要求、不改代码。

现实证据（承接项写法不一，均指向同一物）：`rename-seed-to-branch` / `relocate-app-artifacts-out-of-machine` 用 `## 一、外仓承接项（myagent）`；`deploy-target-local-git-supply` 用 `## 三、参照实现（myagent，外仓）`；`define-deploy-standard` 用表格行 `参照实现 | myagent（外仓）`。

## Goals / Non-Goals

**Goals:**

- 给「下游承接项」一个标准**名称**与**形状**，写进 requirements README 的必备内容
- 让「契约变更 → 下游义务」进入 §三 变更-文档映射，使评审与 propose 阶段有据

**Non-Goals:**

- 不建立任何跨项目 change（change 限单项目）
- 不引入契约版本 / changelog / 迁移史（另一主题）
- 不改任何 skill；不回填历史迭代 README

## Decisions

### 决策1：形态 = requirements README 的必备小节

**选择**：在 `AGENTS-docs.md` §1.8 的 `dev-notes/requirements/<feature>/` 条目中，把「下游承接项」列为 README 必备小节：统一名称「下游承接项」，内容 = 本次迭代对**下游项目**产生的契约义务（对象项目 / 要改什么 / 是否 BREAKING / 归属哪个下游 change）；无下游影响时显式写「无」。

**理由**：承接项的内容本就是「本次迭代的需求与影响」，落 requirements README 与 §1.8 既有定义同层，不新造载体。

**替代方案**：新造 `dev-notes/handoff/` 目录——否决。会与 requirements 平行、加重分裂，且违背「不新造机制」。

### 决策2：以「下游承接项」为唯一名称，吸收既有涌现写法

**选择**：统一取名「下游承接项」，覆盖现存的「外仓承接项 / 参照实现（…外仓）」写法。

**理由**：三种写法指向同一物；统一名才可被 §三 映射与评审稳定引用。

**替代方案**：保留多写法、只要求「有这一节」——否决，无法在映射表里稳定引用。

### 决策3：C2 挂进 §三 变更-文档映射

**选择**：§三 表新增一行——变更类型「契约 / 破坏性变更影响下游项目」，关键词「契约 / 接口 / BREAKING / 下游 / 外仓」，必须修改的文档「`dev-notes/requirements/<feature>/README.md`（下游承接项）」。

**理由**：§三 是「什么变更改什么文档」的权威；纳入后 propose 阶段据此生成文档任务，避免漏记账。

**替代方案**：只在 §1.8 定义、不进 §三——否决，那样仍靠人记得去写，漏记无法被评审捕获。

## Risks / Trade-offs

- [必备小节增加文档负担] → 无下游影响写「无」即可，成本近零
- [「是否影响下游」判定有主观性] → 由 §三 关键词 + 评审兜底，不作硬门禁
- [历史迭代 README 不合新形] → 不回填；新迭代遵循、存量渐进
- [被误解为「跨项目 change」] → 在 §1.8 明确：承接项是**记录**不是 change，下游 change 由下游自建

## Migration Plan

- **apply**：修改 `AGENTS-docs.md` §1.8 + §三 并更新「最后更新 / 版本」；运行 `skills/_shared/tests/check_norms.py` 与 `openspec validate standardize-downstream-obligations`
- **回滚**：`git revert`，无数据迁移
- **归档**：无 spec 变更（`.openspec.yaml` `skip_specs: true`）

## Open Questions

（无）
