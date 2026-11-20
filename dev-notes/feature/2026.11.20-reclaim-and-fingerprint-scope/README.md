# 迭代：reclaim-and-fingerprint-scope（回收通道演练与指纹排除面收敛）

## 范围

- 3 个 change 同树：`converge-fingerprint-exclude-face`（F-93 + F-79 合并承载）、`upgrade-session-delete-channel`（F-94）、`converge-unclean-target-worktree-reclaim`（F-38 余项）。
- 改动面：`skills/_shared/worktree_merge_check.py` + 单测、`norms/AGENTS-test.md` §3.2、`and-env-tidy` / `and-feature-discard` 标准面（含 inspect 镜像副本）、生命周期 / 回收 / 安全地板 / 能力表契约指针、治理报告与台账关闭（master 侧）。

## 说明

- 批次派发：`and-workitem-dispatch` 于 2026-11-20 锁定 F-38 / F-79 / F-93 / F-94（台账提交 `3d03c544`，已推送 `origin/master`）。
- 一棵树承载 3 个 change：与 `norms/AGENTS-openspec.md` §六「`create_worktree` 名字 [必须] 传 change 名、分支 `feature/<change>`」互斥，该冲突已登记 F-115；本轮按批次派发标准（`and-workitem-register/references/ledger-standards.md` §八）落地，不新建第二棵树。
- 证据寻址默认落本目录 `test-reports/`。
- F-38 的 change 是执行与取证型（演练 + 授权回收 + 关闭依据），无代码改动。

**批次**：2026.11.20
**change 清单**：converge-fingerprint-exclude-face, upgrade-session-delete-channel, converge-unclean-target-worktree-reclaim
**内容面**：mixed
**分支**：feature/reclaim-and-fingerprint-scope

**最后更新**：2026-11-20
**版本**：0.1
