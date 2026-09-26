## Context

动机见 `proposal.md` - Why。承接方向乙：规范文件是文档、权威在 `AGENTS.md`；`openspec/specs` 只留 skill 行为契约。现状 4 个「规范内容类」spec 冗余且漂移。规范管要求、不改代码。

## Goals / Non-Goals

**Goals:**
- 正规移除 4 个规范内容类 spec（可追溯）
- 把「规范内容不做 spec」固定进 §六 防复发
- 只保留 5 个 skill 契约 spec

**Non-Goals:**
- 不改任何 skill 契约 spec
- 不改 4 个 spec 迁移后的规范正文（已有，仅在新 delta 里指向）
- 不动 `AGENTS-*.md` 的其他内容

## Decisions

### 决策1：用 REMOVED delta 正规移除

**选择**：对 4 个能力各写 delta `specs/<cap>/spec.md`，`## REMOVED Requirements` 列全部需求（附 Reason + Migration）；归档 sync 时逐条移除，空 spec 删除。

**理由**：可追溯（归档 change 保留原因）；符合 OpenSpec 语义。
**替代**：直接删目录——快但丢"为什么"，否决。

### 决策2：防复发写入 §六 第 9 条

**选择**：`AGENTS.md` §六 增「规范与 spec 边界」：规范内容（`AGENTS-*.md`）是文档，其变更走 `skip_specs`，不建行为 spec；`openspec/specs` 只保留 skill 行为契约。

**理由**：不写规范，下次必重犯。

### 决策3：本次非 skip_specs

**选择**：本 change 带 spec delta（REMOVED），不设 `skip_specs`。

**理由**：本次动的是 **spec 本身**（移除能力），属 spec 级动作——与"规范内容变更走 skip_specs"不矛盾。

### 决策4：移除在归档时生效

**选择**：apply 阶段只改 `AGENTS.md` §六.9；4 个主 spec 的移除去由归档 sync 完成。

**理由**：OpenSpec 的 REMOVED 在归档时应用；不手工删 spec 目录，保持单一执行路径。

## Risks / Trade-offs

- [REMOVED 未列全 → 残留或校验失败] → 逐能力核对需求数（10/13/2/5）与 `### Requirement:` 头一致
- [误删被引用的 spec] → 已核：无人运行时读；仅 `lint.py` 注释提及 change 名
- [移除后无人记账规范内容] → 记账由 change 产物（proposal/design/tasks，归档保留）承担

## Migration Plan

- apply：`AGENTS.md` §六 增第 9 条 → 校验
- archive：sync 移除 4 个主 spec；确认 `openspec list --specs` 只剩 5 个 skill spec
- 回滚：归档前可 git/openspec 还原；规范文件可 git 还原

## Open Questions

（无）
