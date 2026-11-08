# 2026-11-06 worktree 价值盘点试运行（and-worktree-audit e2e 验收）

本报告是 change `add-worktree-audit-skill` 任务 4.2 / 4.3 的真实现场只读试运行产物，按 `skills/and-worktree-audit/references/audit-standards.md`（v0.2）§七口径产出。基准对照：同日手工盘点（proposal「Why」四陷阱校准集）。

- 盘点时刻：2026-11-06（feature worktree `add-worktree-audit-skill` 会话内执行）
- master tip 指纹：`4823bf2`（`git -C D:/code/andops rev-parse master` = `4823bf2e99ed…`）
- 执行入口：`D:/code/andops`（master worktree）
- 数据来源记因（原样引用）：`project_id_source=arg`（API 解析失败，回退完整 id 入参）、`session_source=cli-failed:invalid-json`（opencode API 与 CLI 回退双失败——CLI 对 `session list` 输出为空串，非解析器缺陷；会话面零可得）、`changes_source=cli`
- 执行入口偏差记因：本次为 change 自身 e2e 验收演练，驱动会话位于 feature worktree；全部取数经 `--master-dir D:/code/andops` 锁定执行入口（git 全程显式 `-C`，inventory-contract 执行入口约束满足），全程零写操作；正式运行应由 master 入口会话驱动
- 工具指纹：skill `and-worktree-audit` v0.1.0（经标准入口加载生效）＋ `skills/_shared/worktree_inventory.py` / `worktree_archive_reconcile.py` / `worktree_mirror_check.py`（本 worktree 版）

## 一行结论

**8 个在盘现场，3 个有价值（A 1 / B 1 / C 1 / D 0），E 对账 4 条，待人工确认 3 条。**

## 价值榜

| 现场 | 会话标题 | 主要内容 | 档位 | 建议下一步 | 证据指针 |
|------|---------|---------|------|-----------|---------|
| `D:/code/andops`（执行入口） | （不可得：session face 缺数） | master 基准点：tip `4823bf2`，恒 0/0、clean、无活跃外携带 | —（执行入口） | — | `ahead_master=0`、`dirty=false`（L0 JSON） |
| `add-runner-go-image`（feature/add-runner-go-image） | （不可得） | 补齐 Go 测试 runner 载体供给——修复「`toolchain.go: "1.27"` 已声明而 runner 镜像只有 python/node 两套」的构造环断裂（proposal Why 原文）；4 个 change 全勾（add-runner-go-image 9/9、align-runner-image-ownership 12/12、complete-stacked-change-triads 17/17、unify-base-image-naming 10/10），含四轮 qualify 闭环证据提交 | A | `and-feature-qualify` 复验 → `and-feature-admit` | `ahead_master=11`（主题含 2da3342 第四轮闭环全绿）、`merged=false`、`dirty=false`、`in_merge=false`；判据 A.2：4 change 全勾（`changes_tasks`）；判据 A.4：`extract-verification-pipeline-contract` 归档核销 `reconciled`（`2026-10-20-*` 21/21）且其分支 `merged_to_master=true` |
| `add-worktree-audit-skill`（本 change 现场） | （不可得） | 本 change 自身：新增 and-worktree-audit skill（只读价值盘点）与共享采集扩展（领先提交主题 / ahead-behind / 逐 worktree change 完成度），实施进行中 8/12 | B | 继续实施（当前会话在途） | `changes_tasks` add-worktree-audit-skill **8/12**；`reconcile=not-reconciled`（master 归档无同名）；`mirror=not-mirror`（29 处内容不等，全部为本轮真实修改）；`ahead 0/0`（尚无提交，工作全部未提交） |
| `playful-wizard`（feature/rebind-andops-115-draft） | （不可得） | rebind-andops-machine-115 **前期草稿固化**（192.168.31.x 旧网段口径与 REGISTRY_PORT 键名漂移），提交 `c8dd097` 自述「已被 feature/rebind-andops-machine-115 正式声明取代；留档待人工裁决」 | C | 人工裁决（保留归档 or `and-feature-discard`） | 提交 `c8dd097` 自述全文（§三.C 锚点原样命中）；`ahead_master=3 / behind_master=31`、`ahead_origin=28`（28 提交未推送）、无 change、`dirty=false` |

## E 对账清单

| 编号 | 现场 | 判据命中 | 处置去向 |
|------|------|---------|---------|
| E1 | `rebind-andops-machine-115` | `merged ∧ ¬dirty ∧ ¬in_merge`（0/17、clean、冲突不在途）——代码终端态 | `and-env-tidy`（对账处置） |
| E2 | `stellar-meadow` | detached@`21f26f3` ∧ master 可达（`behind 29 / ahead 0`，祖先可证）∧ `¬dirty` | `and-feature-qualify`（游离态固化）或 tidy |
| E4 | `quiet-knight` | 现场携带 change `upgrade-buildkit-and-realign-gc-policy` 经核销 `reconciled`（归档 `2026-10-24-*` 23/23）——E4 第二析取命中；但 `mirror=not-mirror`（61 处不等）→ §四冲突条款，见待人工确认① | 待人工确认① |
| E4 | `add-host-clean-skill` | 现场携带 change `add-owner-gate-for-environment-destructive-ops` 经核销 `reconciled`（归档 `2026-11-03-*` 13/13）——E4 第二析取命中；但 `mirror=not-mirror`（20 处不等）∧ `in_merge=true` → 见待人工确认② | 待人工确认② |

## 待人工确认区

| 对象 | 存疑点 | 双方证据 | 建议问法 |
|------|--------|---------|---------|
| ① `quiet-knight` | E4（change 核销作废「未完成」信号）与真实未提交内容并立：61 处 dirty 内容与 master 不等（含 `and-machine-manage` 副本面整组删除），B 档信号成立；E 与价值档冲突 → 按 §四入本区，[禁止] 双档并立 | reconcile `verdict=reconciled`（upgrade-buildkit 归档 23/23）vs mirror `verdict=not-mirror`（dirty 66 / mismatched 61 / equal 5）；`merged_to_master=true`（0/389） | 「quiet-knight 的 61 处未提交修改（含删除 and-machine-manage 副本面）是仍需保留的真实工作，还是上次收口的遗留过程态？」 |
| ② `add-host-clean-skill` | 同型冲突叠加合并冲突在途（`in_merge=true`，基线未记录此态）：E4 第二析取命中，但 20 处内容不等（`.opencode` 副本面与 `dev-notes/test-reports/master/latest/e2e/*` 证据文件），B 档信号成立 | reconcile `verdict=reconciled`（add-owner-gate 归档 13/13）vs mirror `verdict=not-mirror`（dirty 107 / equal 87 / mismatched 20）；`in_merge=true`；`merged_to_master=true`（0/180） | 「add-host-clean-skill 的未竟合并（MERGE_HEAD 在位）与 20 处未提交差异是有人在途的工作还是残留态？由谁处置？」 |
| ③ E3 判据缺数 | OpenCode 侧 API 与 CLI 回退双失败（`worktrees_api=0`、`sessions=0`、`orphan_records=0`），手工盘点基线中的 10 条幽灵注册记录与无会话孤儿（`swift-cabin` 双孤儿、`add-host-clean-skill` / `stellar-meadow` 无会话孤儿）本轮无法复核 | `session_source=cli-failed:invalid-json`（CLI 输出空串）vs 手工盘点 2026-11-06 记录（10 条幽灵注册 + 无会话孤儿锚点） | 「API 恢复后补跑 E3 对账，还是人工核对 OpenCode worktree 注册表？」

## 与手工盘点基准的差异解释

四陷阱现场全部按预期分档，判定本体与手工盘点一致；差异均为口径或数据面因素，逐条可解释：

1. **四陷阱核对**：add-runner-go-image → **A** ✓；rebind-115-draft → **C** ✓（`c8dd097` 自述即 §三.C 锚点原文）；upgrade-buildkit → **E4** ✓（reconciled 23/23）；add-owner-gate → **E4** ✓（reconciled 13/13）。
2. **有价值计数差异**：手工口径「约 1.5 个有价值」（A 现场满值 + 本 change 现场折半）；本次按 §三判据 **A 1 / B 1 / C 1**——B（本 change 自身）与 C（待裁决）是处置分类，不折算数值；1.5 是人工折算口径，非标准口径。
3. **E3 缺数差异**：手工盘点时 API 可得（10 条幽灵注册）；本轮 API 与 CLI 回退双失败 → E3 记缺数（待人工确认③），[禁止] 把「缺数」当「无幽灵」。
4. **现场状态漂移**：`add-host-clean-skill` 本轮出现 `in_merge=true`（基线仅记 merged+dirty）——基线后状态漂移，如实记录并入待人工确认②。
5. **会话标题列整体不可得**（session face 缺数）：§五主信号一（领先提交主题）与主信号二（proposal Why/What）不受影响，价值榜主要内容全部有据；[禁止] 以会话标题充当主要内容的纪律本轮天然成立。

## 只读声明

全程零写操作：三个脚本（inventory / reconcile / mirror_check）均只读；git 全部显式 `-C` 锁定且无状态变更命令；未触碰任何现场的 checkout / 工作树状态。留证 JSON（L0 盘点、3 份 reconcile、3 份 mirror）在会话 temp 目录（不属交付产物）。

**最后更新**：2026-11-06 ｜ **版本**：1.0
