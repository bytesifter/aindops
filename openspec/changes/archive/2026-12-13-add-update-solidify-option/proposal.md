# Proposal

## Why

`aind update` 升级登记项目安装面时，升级产物与目标项目未提交内容混在同一工作区：升级 diff 不可审计、前后状态不可区分。现状对目标项目脏检查面（cli/src/commands.ts:611-614 单项目、:970-973 `--all`）只警告「CLI 不会执行 git commit / push」便继续 apply——每次 `update --all` 后登记项目留 dirty 尾巴需人工逐项提交，且下次 update 重复同一条警告，永不收敛（台账 D-52）。

## What Changes

- `aind update` 新增固化（solidify）机制，**默认开启**（裁决① C 组合档）：
  - 升级前：目标项目有未提交内容时，先以 `chore(aindops): pre-update <源SHA>` 提交固化现场；
  - 升级后：以 `chore(aindops): update <CLI版本>` 提交固化升级产物；
  - 无未提交内容时只提交后件；两个 commit 各自可 revert。
- 固化范围 = 全部未提交内容（staged + unstaged + untracked，`git add -A` 语义）（裁决②）。组合语义如实展开：master 检出上的固化提交会包含该检出上全部未提交内容（含用户在途改动），警告文案提示此语义。
- 非 master 检出**只警告不提交**（裁决③）：跳过两段固化，警告给手工提交指引；`update --all` 汇总报告哪项被跳过；master 检出照常固化。
- 默认不 push，新增显式 `--push` 档（裁决④）：非 master 检出即使给了 `--push` 也不推；默认完全不推。
- 新增 `--no-solidify` 关闭固化（回退旧行为：仅警告、不提交）。
- `checkTargetDirty` 检查面扩齐：`.opencode` + `AGENTS.md` 两面之外补齐现存宿主装配面（`.dsh` 等），使 `--all` 报告与实际固化面一致（design 裁量）。
- `cli/README.md` 行为契约同步（选项表、update 行为段、安全边界段）。

## Capabilities

### New Capabilities

（无——本仓 openspec 不设 specs（AGENTS.md §六.9），`.openspec.yaml` 已声明 `skip_specs: true`。）

### Modified Capabilities

（无——同上；本 change 为 cli 代码面机制改动，行为契约落 `cli/README.md`。）

## Impact

- `cli/src/args.ts`：`--solidify` / `--no-solidify` / `--push` 参数定义与解析（update 命令限定）。
- `cli/src/git.ts`：`checkTargetDirty` 检查面扩齐；新增固化 helper（主干检出判定、`add -A` + commit、可选 push）。
- `cli/src/commands.ts`：update / update --all 命令流——脏警告处改为固化决策与警告文案，`--all` 汇总报告跳过项。
- `cli/src/opencode.ts`：applyUpdate 前后挂固化动作（写面全集：AGENTS.md / command 面 / skills 面 / aindops.yaml / machines/ 占位 / `.aindops-manifest.json`）。
- `cli/test/`：新增固化用例（master 双 commit / 无现场单 commit / 非 master 跳过 / `--no-solidify` / `--push` 档 / 非 master `--push` 不推），形态随现有 `*.test.mjs`（node:test + helpers.mjs 真 git 仓 fixture）。
- `cli/dist/`：tsc 重建产物（`npm run build`），不手改。
- `cli/README.md`：行为契约同步（选项表 :69 附近、update 行为段 :90-112、安全边界段 :224-230）。
- 目标项目 git 历史：master 检出上新增至多两个 chore 提交（各自可 revert）；默认不改远端。
