# Proposal

## Why

团队缺少一张"怎么造产品"的流程地图。产品路线图（各项目的 roadmap）回答"这个产品要变成什么"，是项目级、各项目自持的；但 AI-native 产研流程（开发/测试/环境全链路）回答"团队怎么造任何项目"，是团队级、跨项目通用的。现状：已有 `ai-native-process-test-framework`（三阶段测试框架）等零散规范，但没有愿景层的独立载体把它们统起来。写代码被 AI 廉价化之后，交付重心从"实现"转向"证据"，需要一张团队级愿景明确走向，且与产品路线图分开演进。

## What Changes

- **新增团队级愿景文档** `docs/process-vision.md`（myagents.md 仓库 docs/ 目录，目录不存在则创建），内容**去项目化**——不绑定任何具体项目、不出现具体项目的部署载体或技术选型。
- 愿景文档确立七块内容：定位一句话、两张地图（产品路线图 vs 产研流程愿景）、核心命题（流程四层、环境三阶段、纪律）、角色分工、范围边界、成熟度演进、治理约定。
- 明确愿景与产品路线图的关系：**分开演进**，各项目引用但不改写；与 `ai-native-process-test-framework` 的关系：愿景为上层参照系，规范为契约层。
- 不修改任何项目代码（myagent 等不受影响），不触碰 myagents.md 现有 specs（design-system-audit / implementation-audit / norm-audit / openspec-upstream-audit / validate-article）。
- **BREAKING**：无。

## Capabilities

### New Capabilities

无。

### Modified Capabilities

无。

> 本 change 为团队级愿景文档变更（文档/规范层，非 skill 行为契约）。按 `AGENTS.md` §六.9（规范内容变更走 `skip_specs`，`openspec/specs` 仅保留 skill 行为契约）在 `.openspec.yaml` 声明 `skip_specs: true`，不建行为 spec。

## Impact

- **新增**：`myagents.md/docs/process-vision.md`（含 docs/ 目录创建）。
- **修改**：无项目代码；不修改 myagents.md 现有 openspec specs。
- **系统/环境**：无（纯文档/规范层 change）。
- **测试**：愿景文档按 myagents.md 规范体系自检（AGENTS-docs 等）；非技术文章，不适用 validate-article。
