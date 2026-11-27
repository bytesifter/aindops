# 派发报告：声明面对齐（2026.11.27-align-declaration-surface）

## 入口指纹

- branch：`master`；worktree：`D:\code\andops`（与 `git rev-parse --show-toplevel` 一致）
- host：DSH Web GUI（127.0.0.1:51230）
- session：N/A（宿主清单缓存 139 条无法唯一指认当前会话，按 base-definition §七记因）

## 取数与候选

- `ledger.py dispatch-plan`（2026-11-27T11:46+08:00，两本台账 + milestones）：候选池含本批 4 条；`parallel` 段 `conflicts=[]`、`batch_conflicts=[]`，批次级 `suggestion=undeclared`（本批锁定时补 `parallel_ok` 元数据）。
- anomalies 5 条（不阻断，留待归口）：F-45 / F-06 / F-95 / D-19 / F-151 承接的 worktree 均不在场（`closeout-report-conformance` / `session-lifecycle-boundary` 两批承接已失联，台账行待更新或关闭）。
- 并发事实：建树时 master HEAD 已含另一会话的 `docs(ledger): dispatch F-10 -> refresh-dev-notes-ledger`（2eba641b）——并行批次同时派发中，台账行不相交，无冲突。

## 人确认（门）

- 呈现 4 条：F-97（49/P2）、F-128（47/P2）、F-153（45/P2）、F-152（40/P2）；用户确认「确认派发」，feat_dir = `align-declaration-surface`，批次 = `2026.11.27`。

## 锁定（先锁定后建树）

| 编号 | change | 提交 | 并行判定 | 触碰路径集（payload 已留痕） |
|---|---|---|---|---|
| F-97 | normalize-utf8-bom-guard | a1c0341b | parallel_ok | norms/AGENTS-docs.md, skills/_shared/tests/check_norms.py, check_docs.py |
| F-128 | adjudicate-docs-reference-type | 2e10e9d1 | parallel_ok | norms/AGENTS-docs.md, norms/AGENTS-skill.md, docs/reference/skill-map.md, mode-matrix.md, docs/README.md |
| F-153 | purge-legacy-iteration-identity | 1a2c3367 | parallel_ok | openspec/config.yaml, norms/agents-defaults.yaml, norms/AGENTS-docs.md, norms/AGENTS-test.md, dev-notes/feature/2026.11.22-docs-restructure/README.md |
| F-152 | align-docs-layout-declaration | ecc09bc2 | parallel_ok | openspec/config.yaml, norms/agents-defaults.yaml, norms/AGENTS-docs.md |

- 承接三段（四条同值）：`2026.11.27-align-declaration-surface/align-declaration-surface/feature/align-declaration-surface`
- 机械校验链：`dispatch-verify` ok → 逐条 append（committer = ledger CLI，各自提交）→ `precommit` ok（投影对拍双绿）→ push `a5dc8abc..ecc09bc2` → `origin/master..HEAD=0`（锁定成功判据满足）
- 执行插曲：事件 JSON 首次经 `Set-Content -Encoding utf8` 写入带 BOM 被引擎拒读（F-97 同族现象现场复现一次），改无 BOM 写入后成功；事件无半写状态

## 建树与迁入

- 建树：`git worktree add .agents/worktrees/align-declaration-surface -b feature/align-declaration-surface`（基点 2eba641b，含并发 F-10 提交）
- 终态复核：`dispatch-verify --require-worktree` ok（entry=master）
- 迁入：会话工作目录切至树内，交回 `/openspec-propose` 立本批 4 个 change（迭代页脚 `**change 清单**` 声明全部 change）

## 报告落点说明

派发报告无固定落点（D-38 待立项），暂按 analysis 面同构落本路径；D-38 立项后随裁决迁移。

**最后更新**：2026-11-27
**版本**：1.3.0
