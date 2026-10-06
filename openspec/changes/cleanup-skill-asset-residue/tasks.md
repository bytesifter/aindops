# Tasks

> 交付物：清理三类残渣——影子文档（`norm-extraction.md` / 两个 `report-template.md`）、退役名残留（`andops-cli` 注册清单需求）、缺链（`red-lines.md` / `ops-skills-manual.md`）。设计见 `design.md`（T4：模板升为报告结构唯一权威，集中于 `_shared/templates/`）。
> `.opencode/skills/` 是 `skills/` 的提交副本，各组的增删改需同步镜像（编辑两处或执行 `and update`）。

## 1. 建共享模板（报告结构升权威）

- [x] 1.1 新建 `skills/_shared/templates/integration-report.md`：以 `skills/and-integrate/references/report-template.md` 为底，补全至当前结构（增「master 集成验证结果」小节，与 `integration-standards.md` §九 对齐）。验证：文件存在，且小节覆盖 §八（合并/归档/收口提交与发布/未合并原因）+ §九（master 集成验证）全部报告要求
- [x] 1.2 新建 `skills/_shared/templates/governance-report.md`：以 `skills/and-local-governance/references/report-template.md` 为底，补全至当前结构（增「环境回收（派生 ns）」小节，与 `governance-standards.md` 报告要求对齐）。验证：文件存在，且动作结果小节覆盖 §八 列出的全部类别（游离态固化/清理/环境回收/回收/纯会话回收/保留/卡死/异常/待合并）
- [x] 1.3 同步两个模板到 `.opencode/skills/_shared/templates/`。验证：`.opencode` 副本与 `skills/` 源逐字一致（`git diff --no-index` 为空）

## 2. 标准去结构枚举、改指针

- [x] 2.1 改 `skills/and-integrate/references/integration-standards.md` §八：删除小节/表格级结构枚举，保留规则，新增指针「报告结构见 `../../_shared/templates/integration-report.md`」。验证：§八 不再枚举报告小节（无 `## 合并门禁与合并` 等），且含该指针路径
- [x] 2.2 改 `skills/and-local-governance/references/governance-standards.md` 报告要求：删除结构枚举，保留规则，新增指针「报告结构见 `../../_shared/templates/governance-report.md`」。验证：报告要求不再枚举动作结果小节，且含该指针路径
- [x] 2.3 同步 2.1/2.2 两文件的 `.opencode/skills/` 镜像。验证：与 `skills/` 源逐字一致

## 3. 删除影子文档

- [x] 3.1 删除 `skills/and-integrate/references/report-template.md` 与 `skills/and-local-governance/references/report-template.md`（含 `.opencode/skills/` 镜像）。验证：`git ls-files` 不再含这 4 个路径；全仓 `grep -r report-template` 无活引用
- [x] 3.2 删除 `skills/and-local-governance/references/norm-extraction.md`（含 `.opencode/skills/` 镜像）。验证：文件不存在；全仓 `grep -r norm-extraction` 无活引用

## 4. 补缺链引用

- [x] 4.1 在 `skills/and-validate-article/SKILL.md` 增加指向 `references/red-lines.md` 的引用（并同步 `.opencode` 镜像）。验证：SKILL.md 含该指针且路径存在
- [x] 4.2 在 `README.md` 的 `docs/` 条目下增加 `docs/ops-skills-manual.md` 链接。验证：README 含该链接且路径存在

## 5. andops-cli spec 校正

- [x] 5.1 核对本 change 的 `specs/andops-cli/spec.md`：MODIFIED 需求名与主 spec 完全一致，正文不再把 `and-worktree-governance` 列为必需项。验证：`openspec validate cleanup-skill-asset-residue` 通过；delta 需求名与 `openspec/specs/andops-cli/spec.md` 第「CLI skill 注册清单与现行 skill 集合一致」条一致

## 6. 整体回归（集成检查）

- [x] 6.1 全仓 grep 回归：无 `session_idle_days=15`；`report-template` / `norm-extraction` 无活引用；`and-worktree-governance` 在**活内容（skills / norms / docs / AGENTS / README）不作为现行 skill 出现**。验证：上述 grep 符合预期。（说明：主 spec `andops-cli` 的 `and-worktree-governance` 条目由本 change 的 delta 在**归档时**收敛为「已退役」提及，属归档阶段结果，不在本 apply 项硬判。）
- [x] 6.2 镜像一致性：`skills/` 与 `.opencode/skills/` 的对应文件逐字一致。验证：`git diff --no-index skills .opencode/skills`（排除 `openspec-*` 生态目录）无差异
