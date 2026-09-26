## Why

validate-article skill 源位于 `myagents.md/skills/validate-article/`，但被 `.gitignore` 忽略、未纳入版本控制。skill 是可分发产物，应版本化以保留其演进历史、便于分发。当前 `.gitignore` 白名单不含 `skills/`，`.githooks/pre-commit` 的白名单也不含 `skills/`，导致无法提交。

## What Changes

- 修改 `.gitignore`：加入 `!skills/` 与 `!skills/**`，使 `skills/validate-article/` 可被 git 跟踪
- 修改 `.githooks/pre-commit` 的 `ALLOWED_PATTERNS`：加入 `skills/.*`，使提交保护允许提交 skill 文件
- 结果：`skills/validate-article/`（SKILL.md / lint.py / references / sync.sh）纳入版本控制

## Capabilities

仓库配置改动（.gitignore + pre-commit），validate-article 无 spec 级行为变化，本 change 声明 `skip_specs: true`。

### New Capabilities

（无）

### Modified Capabilities

（无 —— 纯仓库跟踪配置改动，非 spec 行为契约变化）

## Impact

- 修改 `.gitignore` 与 `.githooks/pre-commit`
- `skills/validate-article/` 由「被忽略」转为「可跟踪」
- 不影响 validate-article 运行逻辑、不影响任何规范文档内容
