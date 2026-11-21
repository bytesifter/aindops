# 迭代：reclaim-and-fingerprint-scope（回收通道演练 · 指纹排除面撤出）

## 范围

- 3 个 change 同树：`upgrade-session-delete-channel`（F-94）、`converge-unclean-target-worktree-reclaim`（F-38 余项）、`defer-fingerprint-exclude-face`（撤出指纹排除面改动；F-93 / F-79 回池）。
- 改动面：`and-env-tidy` / `and-feature-discard` 标准面（含 inspect 镜像副本）、生命周期 / 回收 / 安全地板 / 能力表契约指针、治理报告与台账关闭（master 侧）；指纹排除面改动已于 2026-11-21 回退至 master 基线（见「说明」第 4 条）。

## 说明

- 批次派发：`and-workitem-dispatch` 于 2026-11-20 锁定 F-38 / F-79 / F-93 / F-94（台账提交 `3d03c544`，已推送 `origin/master`）。
- 一棵树承载 3 个 change：与 `norms/AGENTS-openspec.md` §六「`create_worktree` 名字 [必须] 传 change 名、分支 `feature/<change>`」互斥，该冲突已登记 F-115；本轮按批次派发标准（`and-workitem-register/references/ledger-standards.md` §八）落地，不新建第二棵树。
- 证据寻址默认落本目录 `test-reports/`。
- F-38 的 change 是执行与取证型（演练 + 授权回收 + 关闭依据），无代码改动。
- **2026-11-21 撤出 `converge-fingerprint-exclude-face`**：合并 master 后准入实测两面门禁皆红（master 引擎期望 `e4daaf0` / 分支引擎期望 `a2cdfab` vs 证据 `901f4ce`），根因是「指纹口径不可观测」的门禁缺陷（详见本迭代 `test-reports/qualify-report.md`「已知缺陷记录」）。处置 = 回退实现三处至 master 基线 + 撤出该 change + 由 `defer-fingerprint-exclude-face` 承载；F-93 / F-79 回台账 `待修`。

**批次**：2026.11.20
**change 清单**：upgrade-session-delete-channel, converge-unclean-target-worktree-reclaim, defer-fingerprint-exclude-face
**内容面**：mixed
**分支**：feature/reclaim-and-fingerprint-scope

**最后更新**：2026-11-21
**版本**：0.2
