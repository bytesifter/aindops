# Design

## Context

现状见 `proposal.md - Why`。补充事实：`norms/AGENTS-deploy.md`（§二/§三/§四/§五/§八）、`norms/AGENTS-glossary.md`、`docs/ops-skills-manual.md`、`and-admit` / `and-qualify` / `and-tidy` 已统一用「分支 / 分支派生 / `--branch`」；仅 `and-discard`（`SKILL.md` + `references/discard-standards.md`）与 `skills/_shared/templates/governance-report.md` 残留 `seed / seed 派生 / --seed`。`.opencode/skills/**` 为 `skills/**` 的逐字副本，须同步。

## Goals / Non-Goals

**Goals：**
- 全仓活跃文件部署身份词收敛为「分支 / 分支派生 / `--branch`」。
- 补完 `62a6a17` replay 的漏网文件。

**Non-Goals：**
- 不改契约语义（动词语义 / `ns` 合成 / 三对象不变量）。
- 不动 `openspec/changes/archive/**`、`dev-notes/**` 历史。
- 不改外仓 myagent（归 `migrate-myagent-deploy-entry`）。

## Decisions

### D1 目标词取「分支」而非「seed」

**决策**：统一到「分支 / 分支派生 / `--branch`」。
**理由**：① 已是多数派（规范 + glossary + docs + 3 个 skill）；② `seed` 与部署入口「播种」语义（`seed` 动词 / `SEED_DEFAULTS` / `SEED_MODEL`）撞名；③ F0 定为「规范为准 / myagent 迁移」，myagent 的 `--seed` 反正要改，无「少改 myagent」的取舍。
**备选**：留 `seed`（改动面更大、撞名保留）→ 否决。

### D2 只改活跃文件

**决策**：只改 `skills/**` 与 `.opencode/skills/**` 副本；`archive/**` 与历史报告不改。
**理由**：历史是既成事实，改写违反"归档不改"惯例。

## Risks / Trade-offs

- [改漏副本导致源/副本不一致] → 收口套件 `skills/_shared/tests/check_skill_copy_sync.py` 守护；改完必跑。
- [外仓 myagent 在 C5 完成前仍用 `--seed`] → 属跨仓时序，本 change 在 Impact 记录，不依赖其完成。

## Migration Plan

纯文本改动，`git revert` 回滚；无数据迁移。
