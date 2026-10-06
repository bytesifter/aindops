# Proposal

## Why

`restructure-ops-skills` 与 `cleanup-userlevel-skill-residue` 收尾后，仍留有三类"残渣"，都会被 AI 在读 skill / spec 时读到：

1. **影子文档漂移**：`skills/and-local-governance/references/norm-extraction.md` 写死 `session_idle_days=15`（权威值已改为 2），且该文件在活文件里无任何引用（孤儿）；`report-template.md`（`and-integrate` / `and-local-governance`）落后于各自标准 §八（缺「master 集成验证」「环境回收」小节）。
2. **退役名残留**：`openspec/specs/andops-cli/spec.md` 的「注册清单」需求仍要求注册 `and-worktree-governance`（已退役），且把 skill 清单权威写成 `cli/src/registry.ts`（该文件已改为目录派生的空壳注释）。
3. **缺链**：`red-lines.md`、`docs/ops-skills-manual.md` 内容有效但无任何引用，AI 不一定会读到。

这些与「更新/重构没同步到辅助文档」是同类问题。集中清理一次，避免后续再靠人肉 grep 才发现漂移与矛盾。

## What Changes

- **删除影子文档** `norm-extraction.md`（`skills/and-local-governance/references/` 及其 `.opencode` 镜像）：内容已被 `governance-standards.md` 覆盖，仅残留旧阈值。
- **报告模板集中化**：新增 `skills/_shared/templates/`（`integration-report.md` / `governance-report.md`），把两个报表骨架从各 skill `references/` 迁入并补全到当前结构；模板升为**报告结构唯一权威**。
- **删除** `skills/and-integrate/references/report-template.md` 与 `skills/and-local-governance/references/report-template.md`（及镜像）。
- **标准去结构枚举**：`integration-standards.md` §八、`governance-standards.md` 报告要求只留规则 + 指向模板的指针，避免双权威再漂移。
- **修 `andops-cli` 注册清单需求**：skill 集合单一权威改为 `skills/` 目录派生（无独立清单），去掉已退役的 `and-worktree-governance`。
- **补引用**：`and-validate-article/SKILL.md` 指向 `references/red-lines.md`；`README.md` 链接 `docs/ops-skills-manual.md`。
- 同步 `.opencode/skills` 镜像。

## Capabilities

### New Capabilities
（无）

### Modified Capabilities
- `andops-cli`: 修订「CLI skill 注册清单与现行 skill 集合一致」——skill 集合单一权威改为 `skills/` 目录派生（无独立 registry 清单），移除已退役的 `and-worktree-governance` 及其示例。

## Impact

- **skills/**：删除 `and-local-governance/references/norm-extraction.md`、`and-integrate/references/report-template.md`、`and-local-governance/references/report-template.md`；新增 `_shared/templates/{integration-report,governance-report}.md`；修改 `and-integrate/references/integration-standards.md`、`and-local-governance/references/governance-standards.md`、`and-validate-article/SKILL.md`。
- **.opencode/skills/**：上述增删改的镜像同步。
- **openspec/specs/andops-cli/spec.md**：经本 change 的 delta 合并。
- **README.md**：新增 `docs/ops-skills-manual.md` 链接。
- **不涉及**：skill 判定逻辑（`_shared/*.py`）、`and-*` 审计 skill 行为、CLI 代码（`registry.ts` 已是目录派生，无需改）。
