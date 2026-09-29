# Proposal

## Why

现有 `docs/process-vision.md`（2026-09-26 由 `add-process-vision` 建立）只覆盖"AI-native 产研流程"——定位为团队级流程地图，流程止于验证、范围限开发/测试/环境。这与团队已确立的更大抱负不符：团队定位是 **AI-native DevOps 全链路**（AI 写代码、系统自动验证、AI 辅助运维、人做需求与证据判断），并明确"原始需求人绝不交出"。远景作为团队级参照系，需要从"流程地图"升级为"DevOps 全链路愿景"，回答团队怎么用 AI 原生方式完成开发/测试/交付/部署/运维全链路。

## What Changes

- **重写 `docs/process-vision.md`**（纯文档，skip_specs），从"AI-native 产研流程愿景"升级为"AI-native DevOps 愿景"。
- 定位升级：AI 写代码、系统自动验证、**AI 辅助运维**、人做需求与证据判断；**原始需求人绝不交出**为底线。
- 流程从"四层止于验证"扩展为**全链路环路**：需求 → 方案 → 实现 → 验证 → 交付 → 部署 → 运维 → 反馈 → 演进。
- 新增"演进方向"：现在人驱动 AI（AI 辅助、人完成全流程）→ 长期 AI 驱动（时间驱动的平台、AI 自动执行全链路），人在环上守两端（入口=原始需求，出口=验收/审计）。
- 角色分工扩展至 Ops 侧：系统增自动监控/告警/发布流水线；人增变更/事故决策与验收；AI 增运维辅助。
- 范围边界从"开发/测试/环境"扩展为"开发/测试/交付/部署/运维/监控全链路"。
- 保留两张地图（产品路线图 vs 团队级愿景）、治理约定（change 驱动 + 版本化）框架。
- 人机参与度矩阵（按规划/实现/评审/审计维度）**留待后续成熟度专项细化**，不在本版展开（远景与成熟度分离）。
- **BREAKING**：无（纯文档愿景重写；规范与 skill 行为契约不受影响）。

## Capabilities

### New Capabilities

无。

### Modified Capabilities

无。

> 本 change 为团队级愿景文档变更（文档/规范层，非 skill 行为契约）。按 `AGENTS.md` §六.9（规范内容变更走 `skip_specs`，`openspec/specs` 仅保留 skill 行为契约）在 `.openspec.yaml` 声明 `skip_specs: true`，不建行为 spec。

## Impact

- **修改**：`docs/process-vision.md`（全文重写）。
- **不修改**：`AGENTS-*.md` 规范文件、`skills/`、`openspec/specs` 既有行为 spec。
- **系统/环境**：无（纯文档/愿景层 change）。
- **测试**：愿景文档按 myagents.md 规范体系自检（AGENTS-docs 等）；非技术文章，不适用 validate-article。
