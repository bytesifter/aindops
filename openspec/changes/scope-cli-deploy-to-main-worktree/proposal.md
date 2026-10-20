# Proposal

## Why

`and update --all` 默认把**每个 linked worktree**当作独立安装目标，用全局源（主工作树）内容覆盖其 `.opencode/`。两个机制叠加才造成损害：

1. 目标侧从不识别 linked worktree——`commands.ts` 里的 `linked` 只用于"源不能是 worktree"，批量遍历默认包含，`--skip-worktrees` 才是例外；
2. 同仓 worktree 被 `listExpectedSkillsFor` 的 `samePath(target, repoRoot)` 判为"下游项目"，只部署可分发子集，从而 prune 掉 `distribute: false` 的仅本仓 skill（如 `and-machine-manage`）。

实测（本机）：一次 `and update --all` 把 checkout 于合并前分支的 `quiet-knight` 写成主工作树旧快照，产生 62 项"脏"改动；随后 `and update --all --dry-run` 仍显示会向 2 个 worktree 各写 18 个 skill，并附带"目标项目有未提交改动"的警告后照写。

为何现在修：worktree 的 `.opencode/` 本就由 git 提供，向其部署等于用外部快照覆盖分支状态；一旦发生，收口侧只能在"丢失工作"与"保留脏树"之间二选一，制造永久残留。OpenCode 每次会话都建 worktree，该路径会持续复发。

## What Changes

- **BREAKING**：`and init` / `and update` 在 linked worktree 内执行 SHALL 拒绝（退出非 0），提示在主工作树更新；SHALL NOT 产生任何写入。
- **BREAKING**：`and update --all` **默认跳过** linked worktree，不再把其计入可更新项、不再写入；`--skip-worktrees` 退役，新增 `--include-worktrees`（仅可与 `--all` 连用）作为显式逃生口。
- 登记表迁移：`--all` 执行时把 linked worktree 登记项移出登记表（与 `missing` / `not-installed` 同列），并在计划与报告中单列数量与路径。
- 状态与退出码：复用既有 `pruned` 口径移除 worktree 登记项（不新增状态）；`--strict` 下该迁移 SHALL NOT 视为失败。
- 输出面：`--dry-run` / `--json` / 报告均显式给出"跳过（linked worktree）"及原因；`and list` 不再列 worktree 项。
- 文档与测试：`cli/README.md`、`docs/ops-skills-manual.md` 同步参数与语义迁移；补"worktree 内拒绝"与"批量默认跳过 + 登记表迁移"用例。

## Capabilities

### New Capabilities

无。

### Modified Capabilities

- `andops-cli`: 收窄部署目标域（linked worktree 不再是安装目标）；`--all` 默认跳过并迁移登记表；参数面由 `--skip-worktrees` 改为 `--include-worktrees`；新增跳过状态与退出码口径。

## Impact

- 代码：`cli/src/commands.ts`（init / update / `--all` 的目标判定与登记表迁移）、`cli/src/args.ts`（参数面与 usage）、`cli/src/opencode.ts`（部署期望集合的调用点）、`cli/src/project.ts`（复用 `detectLinkedWorktree`）、`cli/test/{cli,args,installs,opencode}.test.mjs`。
- 行为：`and update --all` 不再写 worktree；`and init`/`and update` 在 worktree 内退出非 0；`and list` 不再显示 worktree 登记项。
- 兼容：本机现有 2 个 worktree 登记项（`quiet-knight`、`swift-canyon`）将在下次 `--all` 时被移除；`--skip-worktrees` 变为明确报错并提示改用默认行为。
- 文档：`cli/README.md`、`docs/ops-skills-manual.md` 中 worktree 相关条目。
