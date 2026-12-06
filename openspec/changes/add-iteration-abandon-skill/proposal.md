# Proposal

## Why

生命周期只建模**成功路径**：A 表里 `active-change` / `local-worktree` / `feature-branch` / `session` 的 `consumed_by` 全是 `merge`，B 表有 `delete` 但那是「经授权孤儿」的 discard 动作，没有「人在中途决定不做了」的入口。现状代价：中途放弃只能借道三套互不相干的机制——关台账、手工 `rm -rf` change 目录（无 skill 覆盖、无丢件清单）、树与分支悬空无 owner；2026-11-20 已实测三份 change 定义 blob 因手工删除而不可达。

## What Changes

- **新增 skill `aind-feature-abandon`**（形态裁定 = 新建，不扩 `aind-feature-discard`）：对象 = **在途迭代**（change / worktree / branch / 会话），意图驱动（人指定放弃，不必先跑治理盘点）；逐对象授权 + 丢件清单 + `dry_run` 预览。
- **B 表新增动作 `abandon` 与新 phase**：`phase=abandon`（phase 闭集 5→6）、`consumes=active-change / local-worktree / feature-branch / session`、`produces=deleted / reclaimed / archived`、`executor=aind-feature-abandon`、`requires=validate-identity + audit（清单）`、`requirement=required`、`skip_policy=无在途对象 → not_applicable；未授权 → blocked-human`、`evidence=废弃报告 + 丢件清单 + 授权记录`、`failure=删除即停`。
- **§五 阶段 owner 增 `abandon` 行**：master（`aind-feature-abandon`），动作为 `abandon / report`；边界 = 只碰未合并且在途对象，[禁止] 碰已合并载体 / `durable` / `released`；会话归档沿用既有通道（子会话随父 `cascade`）。
- **A 表补放弃边**：`active-change` / `local-worktree` / `feature-branch` 的 `close_disposition` 增 `abandon（经授权）`。
- **§六 增不变量**：`abandon` 只作用于未合并且在途的对象；已合并载体仍归 admit 主回收 / discard 乙丙档。
- **文档与计数**：`docs/reference/skill-map.md`（§2.2 补放弃路径、§3 实现环增行、目标态 28→29）与 `docs/reference/mode-matrix.md`（头行计数 28→29、新增 `abandon` 行）；`aind-feature-qualify` / `aind-feature-admit` / `aind-feature-discard` 的反触发行指向新 skill。
- **台账收口不越权**：本 skill 产出「承接行处置单」，关闭仍归 `aind-workitem-close`（治理线单写者）。

## Capabilities

### New Capabilities

- 无。本仓 `openspec/` 是变更工作台、不设能力规格（`AGENTS.md` §六.9）；本 change 已在 `.openspec.yaml` 声明 `skip_specs: true`。

### Modified Capabilities

- 无。

## Impact

- 契约：`norms/core/lifecycle-object-contract.md`（phase 闭集 / A 边 / B 动作 / §五 / §六；`skills/_shared/references/` 快照重生成）。
- 新能力：`skills/aind-feature-abandon/SKILL.md` + `references/abandon-standards.md`。
- 文档：`docs/reference/skill-map.md`、`docs/reference/mode-matrix.md`；三份既有 skill 的反触发段。
- 副本：`.dsh/skills/` 镜像（新 skill 目录随 `local_copy_sync.py` 同步；宿主 manifest 由 master 侧 `aind update` 刷新）。
- 不改 `cli/`、`deploy/`；不新增对象类型（只新增动作与 phase）。

## 触碰路径

```text
norms/core/lifecycle-object-contract.md
skills/_shared/references/lifecycle-object-contract.md
skills/aind-feature-abandon/SKILL.md
skills/aind-feature-abandon/references/abandon-standards.md
skills/aind-feature-qualify/SKILL.md
skills/aind-feature-admit/SKILL.md
skills/aind-feature-discard/SKILL.md
docs/reference/skill-map.md
docs/reference/mode-matrix.md
.dsh/skills/
```
