## Why

validate-article 的 L2 可读性只检查标题层级组织，不检查「标题是否内容化」。但层1规范（`AGENTS-article.md §3.1`）要求标题须总结本节内容。因此已写 / 历史文章（如 `01-agent-cognition.md`、`02-asyncio-foundation.md`）的 `## 题眼`、`## 收束` 类纯功能标签标题无法被校验检出。

需在 validate-article 自包含地补上「标题内容化」检查（纯 skill 级改动，不改 spec、不改 lint.py），使校验能检出这类标题并给内容化替代建议。

## What Changes

- 修改 `skills/validate-article/SKILL.md`：L2 可读性加入「标题内容化」检查要点
- 修改 `skills/validate-article/references/article-types.md`：新增「标题内容化」一节（自包含，不引用 `AGENTS-article.md`，保证 skill 可独立分发）
- 重跑 `sync.sh` 部署到 `~/.config/opencode/skills/validate-article/`
- 不改 lint.py、不改 validate-article spec、不改 AGENTS-article.md

## Capabilities

纯 skill 级改动，validate-article 无 spec 级行为变化，本 change 声明 `skip_specs: true`（不产生 delta spec）。

### New Capabilities

（无）

### Modified Capabilities

（无 —— 纯 skill 实现层改动，非 spec 行为契约变化）

## Impact

- 修改 validate-article 的 `SKILL.md` 与 `references/article-types.md`
- 重新部署到 `~/.config/opencode/skills/validate-article/`
- 不影响 lint.py、不影响 AGENTS-article.md、不影响任何代码
