# Proposal

## Why

D-43 登记时产品名是 `AndOps`，用户对「AndOps = AI native for DevOps 的简写」不满，要求裁决「名本体 / 展开式 / 载体迁移」三件。**登记后已发生更名**：2026-12-01 归档的 `rename-aindops-surface` 已把产品名、npm 包、CLI 命令、声明面、主目录、skill 前缀全部迁到 `AINDops` / `@aindops/cli` / `aind` / `aindops.yaml` / `~/.aindops` / `aind-*`。当前 README / charter 均以 `AINDops` 为名，全仓无「AI native for DevOps」展开式记载；charter §二 已裁「AI 是环中的执行者，不是产品的组织原则」。

D-43 的实质只剩一条：**要不要把 `AINDops` 重新解释成 AI-native 展开式**。答案是不——那会把 1.3（本仓 docs 版本线）撤下的身份叙事重新挂回产品名，且与 charter §二 相冲。缺的只是把「名是专名、不展开」写成可引用的口径，避免下一轮再次讨论。

## What Changes

- `docs/charter.md` §二 增「命名口径」：`AINDops` 是**专名**，[禁止] 展开为 `AI native for DevOps`；对外只用 `AINDops` + 标语「研发流程，装进项目就能跑」；载体已随 2026-12-01 `rename-aindops-surface` 迁移完成（`@aindops/cli` / `aind` / `aindops.yaml` / `~/.aindops` / `aind-*`），保留面见 `project-owner.md`。
- `docs/concepts/product-philosophy/README.md` §4：把「旧标签在 CLI 等载体残留 / 本 change 清理文案」更新为「已随 rename 迁移清零」，并补同一命名口径。
- **不做载体迁移**：改名所需的迁移已在 `rename-aindops-surface` 完成；本 change 只补口径与事实。
- 两个 docs 页脚刷新。

## Capabilities

### New Capabilities

（无——`.openspec.yaml` 声明 `skip_specs: true`；命名口径与文档事实，依据根 `AGENTS.md` §六.9「openspec 不设 specs」。）

### Modified Capabilities

（无——同上，产品名 / 载体不变。）

## Impact

- `docs/charter.md` §二、`docs/concepts/product-philosophy/README.md` §4。
- 无代码 / CLI / skill 前缀迁移；无下游迁移（下游项目已由 `aind update` 完成更名）。
- 若未来确要换名（而非仅去展开式），须重新开 change 评估 `@aindops/cli` / `aind` / `aindops.yaml` / `~/.aindops` / `aind-*` 的迁移面；本 change 不授权。

## 触碰路径

```text
docs/charter.md
docs/concepts/product-philosophy/README.md
```
