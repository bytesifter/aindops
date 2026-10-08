# Design

## Context

动机见 `proposal.md` — Why。约束与现状：

- `norms/AGENTS-test.md` §四.1 是 tasks.md 组织规则的唯一权威（`AGENTS-openspec.md` §二 以指针引用它）。
- `AGENTS.md` §六.8 Q2：违反代价中等 → 走 openspec 钩子表（`AGENTS-openspec.md` §三）检查。
- 现状量化：「归档本 change」任务行 `myagent` 8 条 + `andops` 17 条 = **25 条**；当前在飞 change `slim-machine-from-deploy` 无收口任务（已合规）。

## Goals / Non-Goals

**Goals:**

- tasks.md 收敛为「只装迭代任务」。
- 闭环触发改为上层**状态驱动**（`openspec list` → `complete` → 准出 / 归档）。
- 前向生效，不回改历史。

**Non-Goals:**

- 不回改 25 条历史任务行（历史不可改）。
- 不删 apply 阶段质量门禁（`AGENTS-test.md` §四.2 的「归档一致性」等）——那是**检查项**，不是任务行。
- 本 change 不引入确定性检查器，只落「规则 + 钩子表一行」。

## Decisions

**D1 — 判据按语义「指派」，不按字符串。** `[禁止]` 判定的是「该任务是否在指派一个收口 / 归档动作」，而非「是否出现 `and-*`」。理由：用户明确选语义口径；也顺带覆盖「归档本 change」这类不点名却同性质的指派。
_备选：按角色限定（仅消费项目禁止）。_ 否决——依赖运行时角色判断，且 `andops` 的「实现 skill」任务本就不是指派，语义口径天然不误伤。

**D2 — 承认 25 条历史任务行非法，但仅前向。** 不修改归档件；新规则只约束未来 change。写入 `proposal.md` 的 BREAKING 段与 `tasks.md` 的说明。

**D3 — 注入点为钩子表，而非根 `AGENTS.md`。** 按 §六.8 Q2「代价中等 → openspec 钩子表检查」，在 `AGENTS-openspec.md` §三 propose 阶段加一行检查（依据指向 `AGENTS-test.md` §四.1）。
_备选：摘要进根 `AGENTS.md`（Q2 高代价档）。_ 否决——违反代价中等，钩子表已足够。

## Risks / Trade-offs

- **[移除任务行后无人记得归档]** → 触发改由上层状态驱动：`and-admit` 从 `openspec list` 发现 `complete` change；`and-tidy` 亦在盘点中标注待归档对象。本 change 需在规范中写明该触发方式。
- **[语义判据边界模糊]** → 在 §四.1 给出正反例：`实现` / `编写测试` / `更新文档` 合法；`经 <skill> 固化` / `归档本 change` / `推送分支` 非法。
- **[与 decouple-openspec-charter-andops 同时改 §三]** → 改不同行，顺序合并不冲突。

## Migration Plan

1. 改 `norms/AGENTS-test.md` §四.1（加 `[禁止]` 条 + 正反例）。
2. 改 `norms/AGENTS-openspec.md` §三 propose 表（加一行检查，依据指向 `AGENTS-test.md` §四.1）。
3. 自检：`skills/_shared/tests/check_norms.py` 通过；`openspec validate --change tasks-iteration-only` 通过。

- 回滚：改动仅文本，`git checkout` 还原；历史归档件未动。
