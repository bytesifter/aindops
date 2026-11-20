# Proposal：会话删除通道升级（tidy 归档即可删、授权形态批量化）

## Why

tidy 的会话红线写于「宿主没有删除能力」的时代，这个前提已经不成立：

- **能力已在**：dsh 经自研插件 `@bytesifter/dsh-session-ops` 提供 `list_sessions` / `archive_session` / `delete_session`（`D:/code/dsh-plugins/packages/session-ops/`；删除只收已归档、默认 `dry_run`、`session-live` 拒绝、目录-id 匹配校验）。2026-11-18 discard 实删 4 条亦证通道可用（`dev-notes/governance/20261118-112250/report.md`）。
- **红线仍在**：`skills/and-env-tidy/SKILL.md:63` 明文「**DSH 会话由本 skill 只归档、不删除** … `[禁止]` 调用 `delete_session`（删除只在 discard 经授权）」；`skills/_shared/references/reclaim-contract.md:13` 同口径。两处都按「能力尚缺」的旧前提写。
- **代价在涨**：`dev-notes/governance/20261120-092713/report.md` 要点记 22 条已归档会话目录仍占盘；每批回收必须另起一轮 discard + 逐对象授权（`skills/and-feature-discard/references/discard-standards.md:34`、`:100`），治理终态「无常驻可回收对象」在会话面不可达。

## What Changes

- **tidy 可删已归档会话**：红线改「归档 + 经宿主工具通道删除」，前置保留——已归档、**代码工作已入 git**、`dry_run` 预览、批清单 + 一次人工授权（对齐乙档形态）；仍 `[禁止]` 直接删 `~/.dsh/sessions` 文件、`[禁止]` 未经授权删。
- **授权形态批量化**：已归档会话从「甲档逐对象授权」改「批量清单 + 一次授权 + 逐条删前复验」；清单内**含未入 git 内容**的会话降回逐对象授权。discard 侧同口径（存量兜底共用同一形态）。
- **`session-live` / `blocked-host` 重试口径裁决**：宿主拒绝（仍有运行中工作）记 `blocked-host`（原因 + 会话 id），下一轮 tidy 自动复查一次；仍拒绝则保留在清单，不再无限重试。
- **契约同步（最小改动）**：`lifecycle-object-contract` B 表 `delete-session` 的 `phase` 增 `tidy`、`executor` 增 `and-env-tidy`；`reclaim-contract` §一 改口径（判据正文仍在 `safety-redlines.md` §二，只改指针）；`inventory-contract` 能力表与变更履历补一笔。

## Capabilities

### New Capabilities

- 无（本仓不设 specs，`AGENTS.md` §六.9）。

### Modified Capabilities

- 无。

## Impact

| 面 | 落点 |
|---|---|
| 会话红线 | `skills/and-env-tidy/SKILL.md:63` |
| 治理标准 | `skills/and-env-tidy/references/governance-standards.md:54`（已归档会话审计 → 处置段） |
| 废弃标准 | `skills/and-feature-discard/references/discard-standards.md:34`、`:74`、`:100` |
| 镜像标准 | `skills/and-feature-inspect/references/inspection-standards.md`、`skills/and-env-inspect/references/inspection-standards.md`（同文副本，须一致） |
| 生命周期契约 | `skills/_shared/references/lifecycle-object-contract.md:86`、`:99`、`:104`、`:182` |
| 回收契约 | `skills/_shared/references/reclaim-contract.md:13`、`:57` |
| 安全地板 | `skills/_shared/references/safety-redlines.md:31`（只改指针口径，判据正文不外移） |
| 能力表 | `skills/_shared/references/inventory-contract.md:188`、`:207` |
| 下游 | 继承 `skills/` 的项目：tidy 从「只归档」变「可删会话」，行为变化属 **BREAKING** |
