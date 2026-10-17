# Design

## Context

见 `proposal.md` — Why（动机与四段实测 P1–P4）。这里只补实现所需的现状与约束：

- **本地工作树由 OpenCode 创建**（opencode `worktree` 表 + 目录 + git worktree 三态一体）；技能只通过 `git worktree remove` 删除，形成不对称。
- OpenCode 对每个**已保存记录**加载一个 loaded location（持目录句柄 + watcher），可从 `GET /api/debug/location` 观测。
- `DELETE /api/worktree` 体为 `{projectID, directory, force}`（三者必填，来自 `/openapi.json`）；`POST /api/worktree/refresh` 体为 `{projectID}`。
- 技能的治理对象模型（`_shared/worktree_inventory.py` → `worktree_classify.py`）当前只对 `git_worktrees` 求解处置；`worktrees_api` 采集但不参与。
- `projectID` 是**完整 40 位 id**（如 `3381949a…c03d0`）；路径里的 `338194` 只是目录名前缀，误用会 404/空集。
- 技能源码在 `skills/`，运行副本在 `.opencode/skills/`，由 `check_skill_copy_sync.py` 校验同步。

## Goals / Non-Goals

**Goals:**

- 让收口三件套**不再制造** OpenCode 工作树孤儿（预防）。
- 让任意「OpenCode 记录 − git worktree」差集对象**可被识别、可被处置**（对象模型补维 + 报告口径）。
- 规范层确立「本地工作树删除归 OpenCode」，与「创建归 OpenCode」对称。

**Non-Goals:**

- 不修改 OpenCode 本体（其缺陷走上游反馈）。
- **不含既有 33 条孤儿的一次性补救**——该动作需停 OpenCode 服务 + 改 `opencode.db`，会打断进行中会话，属**一次性运维**，另起专门执行（方案见「延后」节）。
- 不把「停服务 + 改 DB」做成技能常规链路能力。
- 不处置其他 projectID 的同类残留（除非后续显式纳入）。
- 不触及目标机、集群、registry。

## Decisions

### D1 删除原语：经 OpenCode API，而非 git

本地工作树删除统一走 `DELETE /api/worktree {projectID, directory, force:false}`，**在 worktree 仍可用时**执行（生命终点：已合并 + 干净）。

- 依据：P4 实证可用（记录 + 目录 + git worktree 全清）；P1 证明先 git 删后就永久 400。
- **替代方案**：① 保留 `git worktree remove`（否决：每轮制造孤儿）；② git 删 + 事后补救（否决：P1/P2 证明补救无门）。
- **关键不变式**：[禁止] 对 OpenCode 创建的工作树调用 `git worktree remove`——这是孤儿的唯一来源。API 删除失败 → **保持原状 + 记原因**（不回落 git），此时 worktree 仍是合法 git worktree，可下轮重试，**不产生孤儿**。
- `force` 恒 `false`；失败即该对象停、继续其他对象（沿用既有停止纪律，[禁止] 强制）。
- 分支删除仍归 git（`git branch -d`，沿用去 upstream 误拒序列）；worktree 删除失败则跳过其分支删除。

### D2 projectID 解析健壮化

删除与盘点都以**完整 projectID** 为锚。`worktree_inventory.py` 增加解析：`GET /api/project` → 取 `canonical == master_dir` 的 `id`；[禁止] 用路径前缀。解析失败 → 记原因、跳过 OpenCode 侧对象（不臆断）。

### D3 对象模型补维：OpenCode 记录成为一类对象

`worktree_inventory.py` 输出 `orphan_records` = `worktrees_api` 中**落在本项目 worktree 根下、且不在 `git_worktrees`** 的目录；`worktree_classify.py` 将其纳入处置清单，判据（全部满足才可清）：

1. 在 OpenCode worktree 根下且属于本 projectID；
2. 不在 `git_worktrees`；
3. 目录为空（0 条目、无 `.git`）；
4. 不是任何**活跃会话**的 `location.directory`；不是当前会话/执行入口。

不满足者保留 + 报告（对应历史「被活跃会话占用 → 保留」的正确保守）。

### D4 兜底原语替换

`and-env-tidy` 的「清理审计 + 兜底」中，兜底动作由 `git worktree remove` 改为 **D1 的 API 删除**；审计判据由「git 是否注销」改为「**OpenCode 记录是否已消失**」（原判据对残留恒真，是失效根因之一）。

### D5 报告与规范口径

- `and-env-tidy` 治理报告把「孤儿记录」从「仅记录，不处置」升级为**含可执行处置指引**的结构节。
- `norms/AGENTS-deploy.md` 增「**删除**归 OpenCode」条目，与「创建归 opencode 内置」对称；`safety-redlines.md` 增该受控删除原语（[禁止] 无授权 force）。
- 上游贡献一份 issue 文本（记录在 change 内或 `dev-notes/`），描述 DELETE 拒孤儿 / 记录不随 git 回收 / refresh 空操作。

## 延后（不在本 change）

**既有 33 条孤儿的一次性补救**移出本 change（见 Non-Goals）。方案（供另起专门运维执行时参考）：

```
① 备份 opencode.db
② 停 OpenCode 服务（opencode service stop）→ 释放全部 loaded location 句柄
③ rmdir 目标空目录
④ 清 opencode.db：DELETE FROM worktree WHERE project_id=? AND directory IN (孤儿集)
                   DELETE FROM project WHERE worktree  IN (孤儿集)
⑤ 启动服务并复验（记录数 / 目录 / loaded location）
```

- **替代方案**：① `DELETE /api/debug/location`（evict）→ rmdir（否决为主方案：记录仍在 ⇒ 很可能重新落回；仅作⑤失败时的诊断手段）；② 纯手工（保留为降级路径）。
- 该动作**破坏性且会打断进行中会话** → 必须以治理报告的**人工确认**为前提执行。

## Risks / Trade-offs

- [API 删除在 worktree 被占用时可能也失败（同 Windows 锁）] → 失败即保留原状 + 记原因；因未回落 git，不会制造孤儿，可下轮重试。
- [技能对 OpenCode 服务产生新依赖，服务不可用时收口受阻] → 盘点本就依赖 `opencode api`；不可用时按既有降级（记原因、跳过 OpenCode 侧对象），不阻断 git 侧闭环。
- [（延后）一次性补救需停服务、打断会话、触碰 opencode.db] → 不在本 change 内；另起运维执行时以备份 + 人工确认 + 停/起窗口 + 复验为准，只删「空 + 无 git + 无活跃会话」的目录与对应记录。
- [改用 API 后，若某 worktree 有分支被 checkout，API 是否连带处理未验证] → 分支删除仍独立走 git；worktree 删除失败则跳过分支删除，保持保守。
- [误删活跃会话落点目录] → D3 判据①–④ 显式排除（本项目历史已出现过「残目录是活跃会话落点」的情形）。

## Migration Plan

1. **预防先行**（无数据影响）：落地 D1–D4 到 `skills/**` 与 `.opencode/skills/**`，过收口套件（含 `check_skill_copy_sync.py` 等）。
2. **规范对称**（D5）：`norms/AGENTS-deploy.md` + `safety-redlines.md`。
3. **上游反馈**（D5）：产出 issue 文本。
- **（延后）一次性补救**：不在本 change；另起专门运维执行（方案见「延后」节）。
- **回滚**：预防为文本 / 脚本变更，回退提交即可。

## Open Questions

- （延后）一次性补救是否封装为独立小工具（便于复用于其他 projectID），随该次运维执行决定；不在本 change 内。
- 其他 projectID 的同类残留是否纳入，待用户决定；本 change 默认只处理本项目 `338194`。
