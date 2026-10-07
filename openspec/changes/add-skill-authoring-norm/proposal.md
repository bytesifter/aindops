# Proposal

## Why

skill 持续演进，但 **skill 的「产物形态」无据可依**：目录 / `SKILL.md` 结构 / `references/` 组织 / 命名 / spec 与分发，全靠各 skill 各自为政，没有单一权威（`norms/` 无 skill 规范；`docs/ops-skills-manual.md` 是运行者手册、非作者视角）。而外部已有 **Agent Skills 标准**（Anthropic 2025-10 发布、2025-12-18 起为开放标准）——正解是像 `AGENTS-code`（引官方 + 团队增量）那样立一份 **skill 产物规范**：引用标准、只收 AndOps 增量。（原稿写成「产物形态 + 工程方法/机制」混合体，不像产物规范，本次改型。）

## What Changes

- **新增 `norms/AGENTS-skill.md`（skill 产物规范）**，触发层。主题 = **skill 产物形态**；主体**引用 Agent Skills 标准**（官方规范 `skill.md` + 最佳实践：渐进披露 L1/L2/L3、`SKILL.md` ≤500 行、脚本 vs LLM 边界），只收 AndOps 团队增量，标准正文不复述（§六.10）。骨架：
  1. 产物形态（引标准）；2. 目录与命名（`skills/<name>/`、`and-*`、`_shared/`）；3. `SKILL.md` 结构（frontmatter 字段、description 面向搜索、章节、篇幅）；4. `references/` 与脚本；5. 采用声明与分发（spec 指针、`.opencode/skills/` 副本）；6. 归属与落点；7. 元数据。
- **删除方法 / 机制内容**：原稿的「声明面 / 生产者 / 部署面准入」「默认值分离」「契约一致性校验」「落地与自举纪律」不在产物形态范围，直接删除（通用原则已由元规则 §六.5 等覆盖）。
- **在 `AGENTS.md §二` 触发层登记该规范**（§六.1 层归属单一权威：清单只在 §二 维护）。
- **`harden-skill-contract-boundaries/design.md` 收回 D5/D6**（原指向本规范 §五/§七，该两节已删）；D1 保留（指向保留的「落点」节）。

## Capabilities

### New Capabilities

（无。本变更为**规范内容变更**——新增一份规范文档，无系统行为契约变化；按 `AGENTS-openspec.md`（§六.9）走 `skip_specs`，`.openspec.yaml` 置 `skip_specs: true`。）

### Modified Capabilities

（无。）

## Impact

- **新增**：`norms/AGENTS-skill.md`（团队规范体系·触发层，产物规范）。
- **修改**：`AGENTS.md §二`（登记一行）；`norms/AGENTS-openspec.md`（接收「skill 采用声明 spec 指针式」规则）。
- **引用**：Agent Skills 标准（外部权威，`skill.md` 官方规范 + 最佳实践）。
- **联动**：`harden-skill-contract-boundaries/design.md` 收回 D5/D6（去已删节的指针）。
- **被约束对象（本变更不直接改）**：`skills/**` 的开发将遵循本规范。
- **非目标**：规范体系按"AI-native 环路阶段"的整体重构（另案）；本变更不改任何 skill 行为、不改 `cli/`。
