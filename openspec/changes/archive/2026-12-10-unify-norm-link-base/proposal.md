# Proposal

## Why

规范与 skill 的引用基址不统一（F-178 / F-147）：同一文件内 `./norms/core/...`（仓根基址）与 `../core/...`（层内基址）并存；`../AGENTS.md` 实际指向不存在的 `norms/AGENTS.md`；核心契约（`norms/core/*.md` 在 `skills/_shared/references/` 有同名快照）里的 `../tests/`、`../worktree_*.py` 只在 skill 副本落点可解析。实测 806 条仓根引用中 0 条真正可达的基线不存在，但**约 200 条**依赖「文件所在目录」或「skill 副本目录」才能解析，读者按仓根跳转失败率随层交错增长；`check_norms` 的 `norm-ref-direction` advisory 长期同数滞留，链接面债务无收敛通道。

## What Changes

- **基址口径定为仓库根**（`./norms/...` / `./docs/...` / `./skills/...` / `./AGENTS.md` / `./dev-notes/...` / `./articles/...`）：
  - 跨目录 `../x` / `../../x` / `../../../x` 全部改写为仓根形态；
  - 核心契约里的 skill 副本相对引用改写为仓根形态（`../tests/` → `./skills/_shared/tests/`，`../worktree_*.py` → `./skills/_shared/worktree_*.py`，`../templates/` → `./skills/_shared/templates/`，`../_shared/` → `./skills/_shared/` 等）；
  - 同目录 `./x.md` 保留（无歧义、且渲染友好）；`../SKILL.md` 这类「消费方 skill 的 SKILL.md」改为文字表述，不留相对路径。
- **失效路径修正**：`docs/technical/mode-system.md` → `docs/technical/mode-system/README.md`；`../application.md`（已删除的 2.x 文档）→ `docs/architecture/deployment.md` §2。
- **F-147**：`skills/aind-article-validate/SKILL.md` 的 `../../norms/AGENTS-article.md §3.5` 改仓根形态。
- **元数据**：42 个被改规范文件页脚版本递进 + 最后更新 2026-12-10；skill `version` 0.4.3 → 0.4.4。
- **快照 / 镜像**：19 份核心契约快照再生，`.dsh/` 镜像同步。

## Capabilities

### New Capabilities

（无——`.openspec.yaml` 声明 `skip_specs: true`；引用基址与文本修订，依据根 `AGENTS.md` §六.9「openspec 不设 specs」。）

### Modified Capabilities

（无——同上，规则内容不变，只统一引用位置。）

## Impact

- `norms/**/*.md`（42 文件）、`skills/aind-*/SKILL.md`（多处跨目录引用）、`skills/_shared/references/*`（19 快照）、`.dsh/` 镜像。
- 无代码 / 行为变化；`check_norms` 仍 0 error / 12 advisory（未新增）；仓根引用可达性实测 806 条 / 0 断裂。

## 触碰路径

```text
norms/
skills/aind-*/SKILL.md
skills/_shared/references/
```
