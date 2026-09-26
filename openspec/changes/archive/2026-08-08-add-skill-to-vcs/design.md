## Context

validate-article skill 源在 `myagents.md/skills/validate-article/`，但 `.gitignore`（`*` + 白名单）不含 `skills/`，且 `.githooks/pre-commit` 白名单不含 `skills/`，导致 skill 无法提交、未版本化。skill 是可分发产物，应纳入版本控制。动机见 `proposal.md - Why`（仓库配置改动，skip_specs）。

## Goals / Non-Goals

**Goals:**

- `skills/validate-article/` 纳入 git 版本控制
- `.gitignore` 与 `pre-commit` 白名单一致地允许 `skills/`

**Non-Goals:**

- 不改 validate-article 运行逻辑（SKILL.md / lint.py / references 内容不动）
- 不抽独立仓库（当前 skill 源就在规范体系仓库，先在此版本化）
- 不改任何规范文档内容

## Decisions

### D1: skill 提交到规范体系仓库（myagents.md）

**选择**：将 `skills/validate-article/` 纳入 myagents.md 仓库版本控制。

**理由**：skill 源当前就在 `myagents.md/skills/`，与其「创作 skill 的逻辑」（规范体系 + OpenSpec 追踪）同仓版本化，演进历史与分发来源一致；待真要分发时再抽独立仓库。

**备选**：抽独立仓库（干净、利于分发，但当前无此需求，多仓管理开销）。

### D2: `.gitignore` 与 `pre-commit` 白名单同步扩展

**选择**：`.gitignore` 加 `!skills/`、`!skills/**`；`.githooks/pre-commit` 的 `ALLOWED_PATTERNS` 加 `skills/.*`。

**理由**：两处白名单须一致——`.gitignore` 决定能否跟踪，`pre-commit` 决定能否提交；缺一则无法入库。

### D3: 暂不启用 pre-commit hook

**选择**：本 change 只把 `skills/` 纳入白名单，不配置 `core.hooksPath` 启用 hook。

**理由**：启用 hook 是独立的运维决策；本 change 聚焦「skill 可跟踪、可提交」，hook 是否启用不影响 git 跟踪本身。

## Risks / Trade-offs

- **[分发后同步]** skill 将来抽独立仓库时，需从本仓库移出并保持规范体系引用一致 -> 届时单独处理迁移。
- **[hook 未启用]** pre-commit 白名单改了但 hook 未启用，实际提交不自动拦截 -> 属既有状态（hook 本就未启用），非本 change 引入。

## Migration Plan

无迁移。实现步骤：改 `.gitignore` -> 改 `pre-commit` -> 验证 `skills/` 变为可跟踪 -> （可选）提交。
