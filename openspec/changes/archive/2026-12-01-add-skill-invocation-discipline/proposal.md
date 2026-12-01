# Proposal

## Why

OpenSpec 的 slash 命令在 DSH 宿主里不是「模式开关」，而是**把 skill 正文作为一条 `user/message` 追加进会话历史**：注入之后不随回合失效，只有压缩时会被摘要替换。现行实践按「每次请求重新进入模式」执行，把这句话理解成「每轮再注入一次」。

代价已实测（`session-b04e8bb3` 与 `session-8a43722c`，2026-11-30）：同一份 23,717 字节的 `openspec-explore` 正文，在单个会话里出现 19～28 次；重复副本占长会话上下文读取量的 24.4%，占分叉会话自有全价 miss 的 23.0%。这不是个别失误——88 个 andops 会话中有 28 个存在重复注入，`openspec-explore` 累计多余 153 次。

规范侧目前没有任何一条约束调用节奏：`AGENTS-openspec.md` 规定阶段钩子检查与 worktree 迁移，但不规定「一个阶段的正文该注入几次」。由此有三个后果：①同一份文本重复占用上下文，加速触发压缩；②不同阶段的正文叠加（apply 阶段历史里仍躺着 explore 的「禁止实现」），制造指令冲突；③「漂移时重注」被当作唯一手段，而它恰恰是代价最高的一种。

为何现在：上下文成本解剖 V0 基线（`dev-notes/analysis/20261130-token-cost-anatomy/README.md`）刚落地，D-44 / D-45 / F-185 已登记，但**调用纪律这一项尚无 owner**——它不属自有加载面预算（作者侧），也不属引擎输出接口（工具侧），是使用者侧唯一的可控切片。

## What Changes

- **`norms/flow/AGENTS-openspec.md` 新增 §七「skill 调用纪律」**：把「注入是消息」的语义、三维状态迁移判据（阶段 / 位置 / 历史）、三类合法重注（换树 / 压缩后 / 返工）、漂移时的一句话锚定与反模式，写成可判定的条款。
- **页脚升版**：`最后更新` 2026-11-30、`版本` 2.19 → 2.20。
- **新增宣导文章** `articles/skill-invocation-discipline.md`：以本仓实测为据，讲清「为什么每轮重打命令是浪费、正确做法是什么」；单篇（无篇号），按 `AGENTS-article.md` 的连贯编号正文。
- **`articles/README.md` §1 判定表新增一行**，保持项目级索引与产物一致。
- **不改**：openspec 工具行为、`skills/` 下任何 skill、`cli/`、`.dsh/` 装配面。
- **下游承接**：无——本条为新增纪律，不进 specs、不替代任何已分发条文；若下游曾自行复制「每轮注入」类约定，按 §一「关系继承」随规范分发更新。

## Capabilities

无。本 change 为规范条文与文章内容变更，不改变产品行为；`.openspec.yaml` 已设 `skip_specs: true`。

## Impact

- `norms/flow/AGENTS-openspec.md`：新增 §七、页脚升版。
- `articles/skill-invocation-discipline.md`：新增。
- `articles/README.md`：§1 判定表新增一行。
- 无代码、无接口、无依赖变更。
