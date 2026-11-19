# Proposal

## Why

`docs/reference/loops.md` §2 的现状是「半建，缺生产者 skill」；`dev-notes/backlog.md` 的 D-13 仍在「待立项」。实际后果：每个迭代的 `requirements.md` / `design.md` / `test-plan.md` 都靠人手写，缺件只能靠准出时发现；D-01 / D-02 也是同源缺口（需求 / 方案生产者）。

本 change 补「定义环三件套起草」这一格。

## What Changes

- **新增 `and-iteration-draft`**：定义环 / 知识线 / 能力，单 mode `draft`（path = `observe→assess→prepare`，无终态无门，契约 `report`）。
- **输入**：change 工件（proposal / design / tasks）+ 本轮 diff + 迭代页脚（批次 / change 清单 / 内容面）。
- **产出**：`dev-notes/feature/<迭代>/requirements.md` / `design.md` / `test-plan.md` 的**草案**（按 `_shared/templates/dev-notes/` 三段契约），分层层表态留空待人确认。
- **人的唯一确认点**：分层表态（unit / systest / e2e）；[禁止] 代人选 `needed` / `not_needed`。
- **不挂钩子**：本 change 不修改 `and-feature-qualify` 的前置义务；「准出前必须有三件套」仍由既有门禁（`docs_triad`）判定。
- **D-01 / D-02 / D-13 合并裁决**：本 change 即三者的共同落点；登记时把三行指向本 change。

## Capabilities

（无——本仓不承载 specs（根 `AGENTS.md` §六.9）；`.openspec.yaml` 已置 `skip_specs: true`。）

## Impact

| 面 | 触点 |
|---|---|
| 新 skill | `skills/and-iteration-draft/`（`SKILL.md` + `references/draft-standards.md`） |
| 文档 | `docs/reference/mode-matrix.md` +1 行、`docs/reference/skill-map.md` 已预留该行 |
| 镜像 | `.dsh/skills/` + manifest（27 → 28；按依赖顺序在 `move-version-placeholder-to-docs` 之后执行） |
| 守卫 | `check_skill_contracts.py`（mode 表 / 章结构 / 命名）、`check_skill_copy_sync.py` |
| 台账 | D-01 / D-02 / D-13 状态与去向回写（master 侧 ledger） |
