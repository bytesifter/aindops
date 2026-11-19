# Proposal

## Why

`and-requirement-harvest` 现在有两条互相牵制的义务：

1. `harvest-standards.md` §五允许**消费**他轮审计报告（design / norm / implementation / upstream）作为证据——只要读了，结论就受别人的报告口径与树状态影响，独立性不足；
2. `harvest-standards.md` §四有 D/F 判据、§二第 4 轮又做查重，而 `and-workitem-ledger` 的 `register` 同样做 D/F 判型与查重——**同一判据两份实现**，两边结论可能不一致。

本 change 把 harvest 收敛为「独立的三层对账 + 候选产出」，把判型与查重集中到 ledger。

## What Changes

- **删除 harvest 的「消费他轮审计报告」义务**：保留「[禁止] 调用审计 skill」，去掉「有报告则读」；证据全部自采。
- **三层对账定名**：`规划层`（docs / charter / architecture 的声明）→ `迭代层`（`dev-notes/feature` 三件套 + `openspec/changes` 工件）→ `实现层`（skills / code / CLI 现状）。**不使用 L1/L2/L3**，避免与 `and-upstream-audit` 的 L1/L2/L3 同名不同义。
- **harvest 产出收窄**：只出「候选 + 证据 + **建议**类型」；最终 D/F 判型与查重交 `and-workitem-ledger` 的 `register`。
- **ledger 承接判型**：`ledger-standards.md` 的 `register` 义务补「最终判型（D/F）+ 查重」一条；`SKILL.md` 义务同步。
- **不改**：harvest 的只读红线、报告落点 `dev-notes/analysis/<日期>-requirements-harvest/`、五轮方法本身（只改轮次命名与 §五）。

## Capabilities

（无——本仓不承载 specs（根 `AGENTS.md` §六.9）；`.openspec.yaml` 已置 `skip_specs: true`。）

## Impact

| 面 | 触点 |
|---|---|
| harvest | `skills/and-requirement-harvest/SKILL.md`、`references/harvest-standards.md`（§二轮次名 / §四判据 / §五消费义务） |
| ledger | `skills/and-workitem-ledger/SKILL.md`、`references/ledger-standards.md`（`register` 判型 + 查重义务） |
| 镜像 | `.dsh/skills/` 两 skill 副本 |
| 守卫 | `check_skill_contracts.py`（章结构不变，只改正文） |
| 文档 | `docs/reference/skill-map.md` 中 harvest 的能力描述（与 `author-skill-map` 对齐） |
