# Proposal

## Why

`docs/process-vision.md` 的"全链路环路"节（`update-process-vision` 建立）目前是**线性列举**（"需求 → 方案 → … → 演进"），闭环仅靠一句话声明，读者看到的是"一条链"而非"一个环"；且环路只画环节、未体现参与者——尤其是**需求的把控权在用户（需求方）手里**这一团队底线没有在图上表达。愿景文档应让"环路"与"两类人"可视化。

## What Changes

- **`docs/process-vision.md` §三 全链路环路**：由线性列举改为 **ASCII 环路图**（九个环节首尾相接的闭环：需求→方案→实现→验证→交付→部署→运维→反馈→演进）。
- **环路图体现"两类人"**：类人 1 = **用户（需求方）**，守环路入口，把控需求（原始需求人绝不交出）；类人 2 = **团队（交付方）**，守环路出口，把控验收/审计（证据评审、最终拍板）；交付证据回流用户，环路闭合。
- **§五 角色分工同步**：将"人"拆为"用户（需求方）"与"团队（交付方）"两类，与环路图一致；AI/系统角色不变。
- **BREAKING**：无（纯文档愿景表述增强，不改变规范与 skill 行为契约）。

## Capabilities

### New Capabilities

无。

### Modified Capabilities

无。

> 本 change 为团队级愿景文档表述增强（文档/规范层，非 skill 行为契约）。按 `AGENTS.md` §六.9（规范内容变更走 `skip_specs`，`openspec/specs` 仅保留 skill 行为契约）在 `.openspec.yaml` 声明 `skip_specs: true`，不建行为 spec。

## Impact

- **修改**：`docs/process-vision.md`（§三 环路图 + 两类人；§五 角色分工拆两类人）。
- **不修改**：`AGENTS-*.md` 规范文件、`skills/`、`openspec/specs` 既有行为 spec。
- **系统/环境**：无（纯文档/愿景层 change）。
- **测试**：愿景文档按 myagents.md 规范体系自检（AGENTS-docs 等）；非技术文章，不适用 validate-article。
