# Design

## Context

仓内引用存在三类基址：① 仓库根（`./norms/...`，多数规范与 skill 声明采用）；② 文件所在目录（`./AGENTS-docs.md` 同目录引用，合理）；③ skill 副本目录（核心契约的 `../tests/` / `../worktree_*.py`，因契约在 `skills/_shared/references/` 有快照而只在该处可解析）。F-178 的「约 200 条仅在 skill 副本落点可解析」指第三类与 `../core/` 层内基址混用。

## Goals / Non-Goals

**Goals:**

- 跨目录引用统一到仓根基址；同目录引用保留 `./x`。
- 核心契约的 skill 副本相对引用改为仓根形态（`./skills/_shared/...`）。
- 失效路径修正；F-147 的 skill 路径形态统一。
- 全量复核：仓根引用 0 断裂；`check_norms` 0 error / 12 advisory；快照 / 镜像 0 不一致。

**Non-Goals:**

- 不改同目录 `./AGENTS-docs.md` 形态（渲染友好、无歧义）。
- 不改 docs/、dev-notes/、articles/ 内的引用（本轮只做 norms 与 skill 声明面）。
- 不改任何规则语义；不新增 checker（复核用一次性脚本 + 现有 checker）。

## Decisions

### D1 基址 = 仓库根

与多数既有引用（299 条 `./norms/...`）及「引用基准：AINDops 仓库根」的声明一致。跨目录 `../` 改写为 `./` 形态；代价是 markdown 按文件位置渲染这些跨目录链接会失效，但本体系消费方是 AI（按仓根解析），且仓库已按此约定。

### D2 同目录 `./x.md` 保留

`norms/core/AGENTS-norm-authoring.md` 引用同目录 `./AGENTS-docs.md` 等，按文件位置与仓根都能理解的只有前者；强制改 `./norms/core/x.md` 会把「同目录」变「跨目录」，收益低于改造成本。F-178 的病灶是**跨目录**基址混用，不是同目录引用。

### D3 核心契约的副本相对引用改写

`closeout-orchestration.md` 等契约的 `../tests/check_*.py`、`../worktree_*.py`、`../templates/` 在仓根基址下应指向 `./skills/_shared/...`（快照与源码同名同路径）。改写后仓根可达，且快照再生后仍指向同一路径。

### D4 用一次性脚本 + 复核脚本，不新增常驻 checker

改写按「最长前缀优先」规则执行，避免 `../../core/` 被 `../core/` 先命中产生 `.././`；复核脚本按仓根解析所有反引号路径 token（跳过含 `<` / `*` / `…` / `§` 的模式），统计断裂数。常驻 checker 的成本高于本轮一次性收敛，且 `check_norms` 的 advisory 已覆盖方向面。

## Risks / Trade-offs

- **渲染失效**：跨目录链接按文件位置渲染会 404；本仓消费面是 AI + 仓根约定，接受。
- **批量改写误伤**：最长前缀优先 + 复核脚本 + 只改 `norms/` 与 `aind-*/SKILL.md`，把面收窄；最终 0 断裂证明未误伤可达引用。
- **版本递进**：42 个规范文件版本 +1 minor，属机械修订；审计可按「链接基址统一」批次解释。
