# Proposal

## Why

收口三件套（`and-feature-admit` 主删、`and-env-tidy` 兜底、`and-feature-discard`）用 **`git worktree remove`** 删除本地工作树，但本地工作树是 **OpenCode 创建并管理**的。一旦 git 先把 worktree 注销，OpenCode 的记录立即变成「不可用」，此后：

- `DELETE /api/worktree` 永久返回 `400 WorktreeError`（`force` 无效、`forceRequired` 恒为 null）；
- `POST /api/worktree/refresh` 是**空操作**；
- 目录被 OpenCode 的 **loaded location 句柄锁住**，`rmdir` / `git worktree remove` 全部被拒（`WinError 32`）；
- 于是「记录删不掉 ⇄ 目录删不掉」形成**不可自愈的死锁**。

本项目（projectID `3381949a…c03d0`）已累积 **33 条孤儿**（OpenCode 记录 + 空目录，均在盘上、均 0 文件）。`and-env-tidy` 每轮如实记录却从不收敛——它的兜底原语仍是 `git worktree remove`（对已注销残留为 no-op），审计判据「git 是否注销」对残留**恒真**，且对象模型只有 git worktree，`worktrees_api` 采集了却不参与处置。

四段实测（本轮探索）已定论：

| 探针 | 结果 |
|------|------|
| P4 对**可用** worktree `DELETE /api/worktree` | 记录 + 目录 + git worktree **全部清干净** ✔ |
| P1 对**孤儿** `DELETE /api/worktree`（force false/true） | `400 directory unavailable`，force 无效 ✗ |
| P2 `POST /api/worktree/refresh` | 204，无任何变化 ✗ |
| P3 对孤儿目录 `rmdir` | `WinError 32`（被 OpenCode loaded location 锁） ✗ |

**结论：这是「删除顺序」缺陷**——绕过 OpenCode 用 git 删，就制造了 OpenCode 删不掉、也删不掉的残留。技能侧「创建归 opencode 内置、删除用 git」这条不对称边界就是漏洞本体。

## What Changes

- **预防（核心·防复发）**：把「删除本地工作树」的原语由 `git worktree remove` 改为经 OpenCode 的 `DELETE /api/worktree`（在 worktree **仍可用**时执行），落地于 `and-feature-admit`（生命终点主删）、`and-env-tidy`（兜底）、`and-feature-discard`。
- **对象模型补维**：`_shared` 盘点/分类把「OpenCode 已保存 worktree 记录」纳入对象模型；对「记录在、git 无」的孤儿给出**可执行处置指引**（不再「仅记录，不处置」）。
- **规范对称**：`norms/AGENTS-deploy.md` 补「本地工作树**删除**归 OpenCode」（与既有「本地工作树**创建**归 opencode 内置」对称）。
- **上游反馈**：产出 OpenCode 缺陷 issue 文本（DELETE 拒孤儿 / 记录不随 git worktree 回收 / refresh 空操作）。
- **（不含）既有 33 条孤儿的一次性补救**：该动作需停 OpenCode 服务 + 改 `opencode.db`、会打断进行中会话，属**一次性运维**，**移出本 change**、另起专门执行（方案见 `design.md`「延后」节）。

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

（无——以上均为 skill 内部行为标准（`references/`）与规范变更；`openspec/specs/and-env-tidy` 与 `openspec/specs/and-feature-admit` 均声明「行为正文变更不同步 spec、不产生 spec delta」。故本 change 置 `skip_specs: true`。）

## Impact

- **技能标准（源 + 部署副本）**：`and-feature-admit/references/integration-standards.md`、`and-env-tidy/references/governance-standards.md`、`and-feature-discard/references/discard-standards.md`、`and-env-tidy/SKILL.md`
- **共享引擎**：`_shared/worktree_inventory.py`（孤儿记录对账 + projectID 解析健壮性）、`_shared/worktree_classify.py`（孤儿记录处置）、`_shared/references/inventory-contract.md`（删「git 已覆盖仓库侧」错假设、补 OpenCode worktree API 契约）、`_shared/references/safety-redlines.md`（受控删除原语增补）
- **规范**：`norms/AGENTS-deploy.md`（建删对称）
- **部署副本**：`.opencode/skills/**`（经 `check_skill_copy_sync.py` 同步）
- **（延后）一次性运维**：处置 33 条孤儿需**短暂停 OpenCode 服务**（会打断进行中的会话）→ **不在本 change**，另起专门执行。
- **外部**：OpenCode 上游 issue 文本；不涉及目标机、集群、registry
