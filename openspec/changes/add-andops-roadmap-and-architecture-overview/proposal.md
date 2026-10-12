# Proposal

## Why

本仓文档体系未归位：细化链（`愿景 → 架构 → 技术方案 → change → 代码`）上游的**愿景**（`docs/roadmap.md`）与**架构**（`docs/architecture/`）两槽均缺失，唯一承载愿景的 `docs/process-vision.md` 是**团队级方法论**（其自述"团队级愿景 / 产品路线图归各项目"），却放在 `docs/` 根、不属任何规范定义落点，且其「能力现状」事实层已落后实现约一周——漏记**审计族（5 个 skill）**、**机器域（and-machine）**、**CLI（andops-cli）**三块已建能力。

结果：维护者没有一篇可据以理解系统的全景；`and-design-system-audit` 会把非规范落点的文档标为「未定义类型」；后续 change 的上游确认（`AGENTS-project.md` §6.3）无据可依。本次即按 §6.3「上游缺失 → 先补上游文档」把愿景与架构两槽补齐。

## What Changes

- **新增 `docs/roadmap.md`**：AndOps 项目愿景（环路参照系 + 项目要变成什么）+ 能力现状（**与实现对齐**：实现 / 验证 / 收口 / 部署(dev,test) / 就绪 / 机器域 / 审计族 / CLI）+ **未完成清单**（需求环节、方案环节、发布能力、生产部署、运维运营）。
- **新增 `docs/architecture/README.md`**：系统概览（1-8 节：定位与读者 · 系统上下文与分层 · Skill 全景 · 三条时间线〔机器初始化 / 项目接入 / 目标机代码供给〕· 共享引擎与契约 · 证据与产物落点 · 维护者扩展点 · 权威源索引）。
- **`docs/process-vision.md` 退役**：其愿景内容迁入 `docs/roadmap.md`；退役方式（删除 vs 保留薄壳指针）在 design 定。
- 期间澄清并固定**环节语义**：`交付 = 制品（build/镜像），已建`；`部署 = 开发/测试机部署，已建`；未建收敛为 `发布 / 生产部署 / 运维`。

## Capabilities

### New Capabilities

无（本 change 为**文档产物**，不改变任何 skill 行为契约；按 `AGENTS.md` §六.9 规范/spec 边界原则走 `skip_specs`，见 `.openspec.yaml` 的 `skip_specs: true`）。

### Modified Capabilities

无。

## Impact

- **文档**：新增 `docs/roadmap.md`、`docs/architecture/README.md`；`docs/process-vision.md` 退役。
- **不涉及**：`skills/`、`cli/`、`norms/` 的任何代码或行为契约；无 API / 依赖变化。
- **下游收益**：`and-design-system-audit` 获得合格落点；后续 change 的「上游确认」有据；`docs/process-vision.md` 的下游引用（`norms/AGENTS-glossary.md`、`dev-notes/analysis/*` 等）需随之改指 `docs/roadmap.md`。
