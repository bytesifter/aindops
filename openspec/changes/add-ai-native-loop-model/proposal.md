# Proposal

## Why

规范体系缺一个"全流程模型"与统一词汇，导致三处问题：

- **无成熟度刻度**：`docs/process-vision.md` 只有一条 9 环节单环，"当下 AI-native"与"未来 AI-native"混层——把目标态的参与度当成现状描述。
- **一词多义内耗**："层"在体系里有 6 种含义（加载层 / 文档分层 / 细化链 / 测试分层 / 文章三层 / …），相互踩踏；`AGENTS-project §6.3`（细化链）与 `AGENTS-docs §1.8`（文档分层）都自称"层清单唯一权威源"。
- **闭环悬空**：`articles/` 里已有一版成熟的 **v3「技能 × 深度 × 承载者」** 人机分工模型，但它是对外层叙事、未上提进参照系；规范（AGENTS-*.md）与 skill 因此无法与"人机分工"闭环。

补齐后，团队有一条**可执行、可审计、对外可解释**的 AI-native 全流程参照系，且规范 + skill 保持闭环。

## What Changes

- **改造 `docs/process-vision.md` 为三段式**（模型名「AI-native 全流程环路」）：
  1. **环路骨架（稳定，不随成熟度变）**：阶段 4（顶层规划 / 迭代规划 / 迭代实现 / 运维与运营）× 环节 7（需求 / 方案 / 实现 / 验证 / 交付 / 部署 / 运维）× 回边 2（反馈 / 演进）；人工测试为「验证」子层。
  2. **人机分工（当下档 / 目标档）**：上提 `articles/` v3「技能 × 深度 × 承载者」，含两条边界（入口价值抉择 / 出口证据与审计）。
  3. **能力现状（事实层）**：只写真实现状，未核实标「未验证」。
- **新建 `norms/AGENTS-glossary.md`**：体系名词索引（**指针式**：术语 → 权威文件 + §锚），收录 阶段 / 环节 / 分层 / 回边 / 细化链 / 人工测试 / 承载者 / 深度 等；不复述定义。
- **清退自有旧用词（限范围）**：如 `docs/process-vision.md` "环境按阶段分层"、`norms/AGENTS-test.md` §3.2 "三阶段"；**openspec 术语一律服从 openspec，不改**。
- **确立两条架构约定**：①「规范 + skill + 证据」闭环红线（`articles/` 可引用、不承重）；② 优先业已成立的术语，避免自造词。
- 本 change 为**规范内容变更**，`.openspec.yaml` 声明 `skip_specs: true`，**不建行为 spec**。

## Capabilities

### New Capabilities

无（本 change 为规范内容变更，已声明 `skip_specs: true`，不建行为 spec）。

### Modified Capabilities

无（不修改任何 `openspec/specs/` 下能力；skill 行为契约不变）。

## Impact

- **规范体系**：`docs/process-vision.md`（三段改造）；新增 `norms/AGENTS-glossary.md`；`AGENTS.md` §二 收录 glossary 到路由表；`norms/AGENTS-docs.md` §1.8、`norms/AGENTS-test.md` §3.2 清退措辞；`norms/agents-defaults.yaml`（如涉默认值）。
- **一致性**：环路模型与术语在规范层有唯一权威；"层 / 链"两轴分开，消除 `AGENTS-project §6.3` 与 `AGENTS-docs §1.8` 的双权威。
- **不涉及**：`articles/` 正文改写、`skills/` 与 `cli/` 代码、`.opencode/` 生成物、openspec 自身用语。

## 附录：现状与闭环缺口（**非规范**；仅本 change 的现状/动机）

按「闭环红线」（每环节 = 规范 + skill + 证据三件）体检当前体系。**此表为衍生物、时效性强，不进 `docs/process-vision.md` 或任何 `norms/` 文件**（design D9）。

| 环节 | 规范 | skill | 证据落点 | 缺口 |
|------|------|-------|---------|------|
| 需求 | ✗ | ✗ | `dev-notes/requirements/`（半） | 缺规范 + 生产者 |
| 方案 | 半（散在 docs/project） | ✗ | `dev-notes/proposals/`、`test-plans/` | 缺规范 + 生产者 |
| 实现 | ✓ `AGENTS-code` | ✓ `/opsx-apply` | 代码 | — |
| 验证 | ✓ `AGENTS-test` | ✓ `and-verify` | `dev-notes/test-reports/` | — |
| 交付 | ✗ | ✗ | ✗ | 全缺 |
| 部署 | ✗ | ✗ | ✗ | 全缺 |
| 运维 | 半（仅本地） | 半（`and-local-governance`） | ✗（生产侧） | 缺生产侧 |
