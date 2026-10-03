# Tasks

## 1. skills 源文件引用修正

- [x] 1.1 修改 `skills/and-worktree-governance/references/governance-standards.md` 中 2 处 `AGENTS-openspec.md §二`（§54、§56 归档钩子表引用）→ `§三`；验证 grep 该文件无残留 `AGENTS-openspec.md §二`
- [x] 1.2 修改 `skills/and-worktree-governance/references/report-template.md` 中 1 处 `AGENTS-openspec.md §二`（§30 归档前置检查引用）→ `§三`；验证 grep 该文件无残留 `AGENTS-openspec.md §二`

## 2. .opencode/skills/ 同步副本修正

- [x] 2.1 同步修改 `.opencode/skills/and-worktree-governance/references/governance-standards.md` 与 `report-template.md` 中对应引用（§二 → §三）；验证两副本与源文件引用一致（grep 无残留旧编号）

## 3. 整体校验

- [x] 3.1 全局 grep `AGENTS-openspec.md` § 引用，确认除 `archive/` 与 `dev-notes/governance/`（历史产物不回改）外无残留 `§二` 指向已失效目标；验证命中均为 §三 或文件级引用
- [x] 3.2 运行 `openspec validate fix-openspec-section-refs --strict`，验证：无 ERROR（skip_specs 声明生效，不要求 spec delta）
