# Design

## Context

见 `proposal.md` - Why。需对齐的既有事实：

- skill 名字一物三用：**目录名 = OpenSpec 能力名 = CLI 派生命令名**；`and-local-governance` 现存于约 14 个源文件 + 镜像 + 1 目录 + 1 命令 + 1 OpenSpec 能力。
- OpenSpec **无原生能力改名**：改名须在同一 change 内 `REMOVED`(旧) + `ADDED`(新)；旧能力 spec 被清空需 `retire_capabilities: true`（`change-metadata/schema.js` 认可该字段）。
- `cli/` **目录派生**：`cli/src/registry.ts` 为空壳注释，`opencode.ts` 的 `listSourceSkills()` 遍历 `skills/` 派生 command 与镜像；`cli/` 全目录无写死 skill 名。
- `.opencode/` 是**安装产物**（`and update` 重生成），非手改。
- 在飞 change `cleanup-skill-asset-residue` 改的正是本 skill 的 `references/{norm-extraction,report-template}.md`。

## Goals / Non-Goals

**Goals:**
- 把 skill 名从 `and-local-governance` 改为 `and-dev-governance`，名实相符（覆盖派生 ns 兜底回收）。
- 一次性把**源**（skills/ 目录 + 交叉引用 + 规范/文档 + OpenSpec 能力）改净，历史不动。
- CLI 零代码改动，靠目录派生 + `and update`。

**Non-Goals:**
- 不改 skill 行为与 `references/` 内容（只改名字/引用）。
- 不改 `cli/` 代码、不动 openspec 历史与 `dev-notes/` 历史。
- 不引入 dev 分支。

## Decisions

### D1: 新名 `and-dev-governance`

`dev` = **开发环境**（本地 worktree / 分支 / 会话 + 派生 ns），**非 dev 分支**。在 SKILL 描述/文档点明该语义，避免与"dev 分支"歧义。

### D2: 能力改名走 REMOVED + ADDED + `retire_capabilities`

OpenSpec 无原生改名：本 change 的 `specs/and-local-governance/spec.md` = `REMOVED`；`specs/and-dev-governance/spec.md` = `ADDED`（含 `## Purpose`）。`.openspec.yaml` 置 `retire_capabilities: true`，否则归档因旧能力 spec 清空而被拦。
Alternatives：只改 skill 目录不动能力名——会长期"skill 名 ≠ 能力名"，与 restructure D2 确立的"skill 名与能力名一致"冲突，否。

### D3: CLI 零改动，`.opencode/` 重生成

`cli/` 目录派生，无需改码。改名后跑 `and update`（源仓库场景，跳过 AGENTS.md）：生成 `and-dev-governance.md` + skills 副本、prune 旧 `and-local-governance.md`/目录。

### D4: 只改"源"，历史不动

`openspec/changes/archive/**` 与 `dev-notes/**` 保留旧名（历史事实）。改名残留核验以"活文件零引用"为口径（历史除外）。

### D5: 前置排序——先收 `cleanup-skill-asset-residue`

它改动本 skill 的 `references/{norm-extraction,report-template}.md`；改名会移动这些路径。**先收它，再改名**，避免两处互相踩。

## Risks / Trade-offs

- [能力改名残留] → 仓库有过前车之鉴（restructure 改名后仍漏 `andops-cli` 旧名）。Mitigation：残留核验用"全仓 grep 旧名，活文件归零（历史除外）"，覆盖 5 类引用源。
- [`.opencode` 未重生成] → 手改易漏。Mitigation：统一走 `and update`，核验 command 目录与 skills 目录均已更名、旧项已 prune。
- [与在飞 change 冲突] → D5 排序；改名 change 在 cleanup 收口后再实施。
- [dev 歧义] → D1 显式声明语义。

## Migration Plan

1. `git mv skills/and-local-governance skills/and-dev-governance`；改 `SKILL.md` name/description、`governance-standards.md` 内自指。
2. 改交叉引用（and-integrate / and-verify / and-release / `_shared/references/deploy-contract.md`）与规范/文档（norms、docs、AGENTS.md）。
3. 落 OpenSpec deltas（REMOVED / ADDED / `andops-cli` MODIFIED）。
4. `and update` 重生成 `.opencode/`（command + skills 镜像，prune 旧）。
5. 回归：全仓 grep 旧名（活文件零残留，历史除外）+ `openspec validate` + 镜像一致。

Rollback：`git mv` 回旧名 + 还原引用 + 撤 deltas；无数据迁移。
