# Design

## Context

动机见 `proposal.md` — Why。约束来自规范体系自身：

- `norms/AGENTS-openspec.md` §三 是各 openspec 阶段钩子表的唯一权威，§六 是 worktree 分治。
- 本次探索确立的判据：**可以指认（记录里提及 and-*），不可指派（机制/任务里命令流程去调 and-*）**。
- 先行先例：`2026-10-07-define-deploy-standard` 的 task 2.2 已把 `norms/AGENTS-deploy.md` 的消费者措辞通用化为「收口 skill / 看管 skill」，本次把同一手法推广到 openspec 契约。

## Goals / Non-Goals

**Goals:**

- 让 `AGENTS-openspec.md` 的**流程 / 钩子**不再依赖或点名 `and-*`。
- 保留一切机制约束（归档位置、先后时序、原生 `validate` 兜底）。

**Non-Goals:**

- 不搬走 §六 的 worktree 分治（feature / master 位置约束是机制，保留）。
- 不动 `openspec/specs/and-*`（属**存储**）、`openspec/config.yaml`（属**记录**）——按判据二者可「指认」。
- 不改 `skills/and-admit/references/integration-standards.md`（上层权威副本不变）。

## Decisions

**D1 — §三 L46 引注降为机制句。** 删除「原 5 项前置检查中的 4 项 …… 前移至合并门禁（`and-admit` ……）」整段；保留「`master 分支`位置约束 + openspec 原生 `validate` 作第二道防线」。理由：迁移史与合并门禁归上层，且 `integration-standards.md` §三 已是权威；L44 已含 master 位置检查，引注不再承载规则。
_备选：整段删除引注。_ 采用保留机制句——「原生 validate 作第二道防线」是 openspec 机制信息，值得留一行。

**D2 — §六 L98 去指派、留时序。** 改写为「归档动作在 feature 分支**合并进 master 之后**执行；未合并 → 不归档」，删去 `and-admit`、「合并门禁未过」「集成收口报告」。
_备选：整条时序搬去上层。_ 否决——「归档必须在合并后」是 openspec 使用位置约束的一部分，留在此处更内聚；本 change 只需去名，不需搬家。

**D3 — 判据「指派 vs 指认」留作理由，不新立元规则。** 本 change 只做去名，不引入新条款，避免 scope 膨胀；判据在 proposal / design 中留存以备后续。

## Risks / Trade-offs

- **[去名后读者不知谁触发归档]** → 触发归上层（`/and-admit`），§六 只描述机制；不属本契约职责。
- **[与 tasks-iteration-only 同时改 §三]** → 两者改 §三 的不同行（本 change 改归档阶段引注，彼 change 加 propose 阶段行），顺序合并不冲突。
- **[过度精简致语义缺失]** → 只删上层句、保留机制句，并以自检核对无 `and-*` 残留。

## Migration Plan

1. 改 `norms/AGENTS-openspec.md` §三 L46、§六 L98。
2. 自检：`norms/AGENTS-openspec.md` 内 `and-admit` / `and-qualify` / `and-tidy` 无命中。
3. 规范一致性检查器 `skills/_shared/tests/check_norms.py` 通过。

- 回滚：改动仅两处文本，`git checkout` 即还原。
