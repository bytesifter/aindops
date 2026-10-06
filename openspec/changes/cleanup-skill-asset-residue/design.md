# Design

## Context

见 `proposal.md` - Why（动机不复述）。当前需对齐的既有事实（已在仓库核对）：

- **报告结构目前双份**：`and-integrate/references/integration-standards.md` §八 与 `and-local-governance/references/governance-standards.md` 报告要求 各自用散文列小节；各 skill 又另有一份 `references/report-template.md` 给出表格骨架。两处都描述结构 → 模板已漂移（缺「master 集成验证」「环境回收」小节）。
- `skills/and-local-governance/references/norm-extraction.md` 是孤儿（活文件零引用），内容已被 `governance-standards.md` 覆盖，仅残留旧阈值 `session_idle_days=15`。
- `openspec/specs/andops-cli/spec.md` 的「注册清单」需求把权威写成 `cli/src/registry.ts` 并要求含 `and-worktree-governance`；但 `registry.ts` 已改为目录派生的空壳注释，该 skill 已退役。
- **分发约束**：`andops-cli` 只把 `skills/and-*/` 与 `skills/_shared/` 拷到目标项目 `.opencode/skills/`；`skills/` 顶层其它目录不会被分发。
- `.opencode/skills/` 是 `skills/` 的提交副本（`and update` 生成），需与源一致。

## Goals / Non-Goals

**Goals:**
- 报告结构收敛为**单一权威**，消除 §八 与模板的双份漂移。
- 清除残留/过时/退役名内容，使 AI 读到的 skill 与 spec 一致。
- 新结构随 skill 分发（目标项目可用）。

**Non-Goals:**
- 不改 skill 判定逻辑（`_shared/*.py`）与报告内容语义（仅改结构与存放）。
- 不改 CLI 代码（`registry.ts` 已是目录派生）。
- 不新增 spec 能力，不动 `and-*` 审计 skill 行为。

## Decisions

### D1: 报告结构单一权威 = 模板，集中到 `skills/_shared/templates/`

模板升为报告结构的**唯一权威**；各 skill 标准只保留"规则 + 指针"，不再枚举小节/表头。模板从各 skill `references/` 迁入 `skills/_shared/templates/`（`integration-report.md` / `governance-report.md`），并补全到当前结构（补「master 集成验证结果」「环境回收（派生 ns）」小节）。

理由：双份描述是漂移根因（§六.7 主题单一权威）；集中到 `_shared/` 与既有「跨 skill 契约放 `_shared/references/`」的结构一致，且是可分发位置（见 D5）。
Alternatives：
- **T1** 删模板、骨架并入各 §八 —— 文件最少，但把"填表骨架"塞进标准正文，规则与产物混在一起；模板概念消失，日后扩报表类型无从复用。
- **T2** 模板留在各 skill `references/` 并升权威 —— 与 T4 等价但分散，无"统一引用"。
- **双份都留并互相挂链** —— 双权威，直接否。

### D2: 删除影子文档 `norm-extraction.md`

它无任何引用、内容被 `governance-standards.md` 覆盖、且携带旧阈值。删除（含 `.opencode` 镜像）比"改指针"更干净——该文件本身就是"复述权威"的产物。

### D3: `andops-cli` 注册清单需求改为"目录派生"

MODIFIED 该需求：skill 集合单一权威 = `skills/` 目录，`registry.ts` 不再维护清单；移除已退役 `and-worktree-governance`。这是本 change **唯一** spec 行为变更。
Alternatives：REMOVE 整条 —— 与「opencode command 部署」需求部分重叠；但保留一条"无独立清单 + 退役名排除"的契约仍有防回归价值，故取 MODIFIED 而非 REMOVE。

### D4: 缺链文档补引用而非删除

`red-lines.md`（红线映射机制）与 `docs/ops-skills-manual.md`（人读手册）内容唯一、非冗余，只是无人点名。补引用：`and-validate-article/SKILL.md` 指向 `references/red-lines.md`；`README.md` 链接该手册。

### D5: 共享模板必须位于 `_shared/` 下

因 `andops-cli` 只分发 `and-*/` 与 `_shared/`，`skills/templates/` 顶层目录不会被拷到目标项目。故模板目录取 `skills/_shared/templates/`，确保 `and update` 将其分发到 `.opencode/skills/_shared/templates/`。

### D6: `.opencode/skills` 镜像同步

`.opencode/skills/` 是 `skills/` 的副本。增删改落地后以 `skills/` 为源重新生成镜像（或等价地同步两处），避免两侧漂移。

## Risks / Trade-offs

- [§八 改指针后仍偶发复述结构] → §八 明示"结构以模板为准"且不再列小节；评审以"§八 是否出现小节枚举"为检查点。
- [模板成为权威后仍可能漂移] → 漂移面从"两处"收敛到"一处"，这是可达的最小面。
- [`_shared/templates/` 引入新约定] → 约定最小化：仅"跨 skill 输出骨架放此处"，并在模板自述一处说明，避免扩散。
- [镜像两处不一致] → 以 `skills/` 为源，提交前核对 `.opencode/skills/` 与源一致（沿用既有 `and update` 机制）。

## Migration Plan

1. 建 `skills/_shared/templates/`，迁入并补全两个模板（升权威）。
2. 改两处 §八：去结构枚举、加指针。
3. 删两个 `report-template.md` 与 `norm-extraction.md`（含 `.opencode` 镜像）。
4. 补 `red-lines.md` / `ops-skills-manual.md` 引用。
5. 落 `andops-cli` spec delta（MODIFIED）。
6. 同步 `.opencode/skills/` 镜像。

Rollback：恢复被删文件与 §八 原文、撤 spec delta；无数据迁移。
