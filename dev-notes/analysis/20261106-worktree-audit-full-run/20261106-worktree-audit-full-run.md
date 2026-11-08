# 2026-11-06 worktree 价值盘点正式轮（and-worktree-audit skill 全量运行）

本报告是 `and-worktree-audit` skill 准入后的首次全量正式轮，按 `skills/and-worktree-audit/references/audit-standards.md`（v0.3）§七口径产出，由 master 执行入口会话驱动。基准对照：同日手工盘点校准集 + `20261106-worktree-audit-trial.md`（e2e 试运行轮）。

- 盘点时刻：2026-11-06 22:05–22:16（落盘前复核 master tip 未移动）
- master tip 指纹：`4e8c87a`（`git -C D:/code/andops rev-parse master` = `4e8c87aa4330e859b2addc06595a2e108617ef69`）
- 执行入口：`D:/code/andops`（master worktree，Step 0 入口检查通过）
- 数据来源记因（原样引用）：`project_id_source=resolved`、`session_source=api`、`changes_source=cli`（master 侧 active changes=0，全部已归档）
- API 面恢复记因：PATH 上 opencode CLI 1.19.5 无 `api` 子命令（首跑 `project_id_source=arg`、`session_source=cli-failed:invalid-json`、`worktrees_api`/`orphan_records` 双零）；改用桌面版 opencode CLI 2.2.5（`--opencode C:\Users\nixgn\AppData\Roaming\ai.opencode.desktop\cli\2.2.5-x64\opencode-cli.exe`，连在跑 server v2.2.5）后 API 契约面全量恢复——28 条会话、18 条已保存 worktree 记录（含 12 条幽灵注册记录）。trial 轮「会话面零可得 / E3 缺数」本轮补齐
- 只读边界记因：未执行 `git fetch`（不改远端引用），origin 对比基于本地远端跟踪引用；全程对被盘对象零写操作（本报告落盘与提交除外，属 §八产物必达）
- 关联伪影记因：master 侧 0 个 active change → `correlations.change_to_branch` 为空、`orphans.branches` 为关联伪影（4 条 feature 分支实际均有 worktree 承载，`branch_to_worktree` 完整），不作 E 判据
- 工具指纹：`skills/_shared/worktree_inventory.py` / `worktree_archive_reconcile.py` / `worktree_mirror_check.py`（master 入口版，`git -C` 全程显式锁定）

## 一行结论

**6 个在盘现场（git worktree，含执行入口），2 个有价值（A 0 / B 1 / C 1 / D 0），E 对账 16 条，待人工确认 2 条。**

尾随记因：盘点时刻 2026-11-06 22:16；master tip `4e8c87a`；`project_id_source=resolved` / `session_source=api` / `changes_source=cli`；会话面 28 条（master 目录 14、`rebind-andops-machine-115` 1、`quiet-knight` 1、游离 12）；OpenCode 已保存 worktree 记录 18 条（12 条幽灵）；E 对账 16 条 = E1×1 + E2×1 + E3×12 + E4×2。

## 价值榜

| 现场 | 会话标题 | 主要内容 | 档位 | 建议下一步 | 证据指针 |
|------|---------|---------|------|-----------|---------|
| `D:/code/andops`（执行入口） | 执行 and-worktree-audit skill（本轮会话；目录共 14 会话，最近活跃 2026-11-06 22:07） | `add-worktree-audit-skill` 准入后的注册残留：`.opencode/.andops-manifest.json` 补登 `and-worktree-audit`（commands 与 skills 两处清单）、`.opencode/commands/and-worktree-audit.md` 描述刷新，两文件已改未提交（diff +5/−2），属该 change 准入收尾未竟 | B | 人工确认后提交该注册残留（收尾 `add-worktree-audit-skill` 的注册面；不属合并 / 归档结构变更） | `dirty=true`；mirror `not-mirror`（mismatched 2/2，两文件「内容指纹不等（真实修改）」）；`ahead_master=0`、`in_merge=false`；`git -C D:/code/andops diff --stat` = 2 files changed |
| `playful-wizard`（feature/rebind-andops-115-draft） | （无会话） | rebind-andops-machine-115 前期草稿固化：192.168.31.x 旧网段口径与 REGISTRY_PORT 键名漂移的留档记录；领先提交 `c8dd097` 自述「已被 feature/rebind-andops-machine-115 正式声明取代；留档待人工裁决」，另含两个 master 合并提交（`8e6abb8`、`8af4326`） | C | 人工裁决（保留归档 or `and-feature-discard` 受控废弃） | `merged_to_master=false`、`ahead_master=3 / behind_master=55`、`ahead_origin=28`（28 提交未推送）、`dirty=false`；`commit_subjects` 内 `c8dd097` 自述全文（§三.C 校准锚点原样命中）；无 change |

## E 对账清单

| 编号 | 现场 | 判据命中 | 处置去向 |
|------|------|---------|---------|
| E1 | `rebind-andops-machine-115` | `merged ∧ ¬dirty ∧ ¬in_merge`（`ahead_master=0 / behind 41`，clean）；携带 change 经核销 `reconciled`（归档 `2026-11-06-rebind-andops-machine-115` 10/10）——代码终端态 | `and-env-tidy`（对账处置） |
| E2 | `stellar-meadow` @`21f26f3` | detached ∧ master 可达（`ahead 0 / behind 53`，祖先可证）∧ `¬dirty`；head 为 2026-11-06 的 admit 集成验证证据提交（T2 20261106-135234） | `and-feature-qualify`（游离态固化）或 tidy |
| E3 | 12 条幽灵注册记录（明细见下） | `orphan_records` 非空（OpenCode 记录在、git 无）：11 条双孤儿（记录 + 游离会话，共 12 个会话）、`swift-cabin` 仅记录无会话；对账处置语义（空壳 / 被引用 / 非空）指针见 `skills/and-env-tidy/references/governance-standards.md` | `and-env-tidy`（对账处置；会话侧闲置回收同入口） |
| E4 | `add-host-clean-skill` | 5/5 携带 change 经核销 `reconciled`（E4 第二析取命中）；但 mirror `not-mirror`（20/107 不等）∧ `in_merge=true` → §四冲突条款，见待人工确认② | 待人工确认②（经人工确认后 → `and-env-tidy` / `and-feature-discard`） |
| E4 | `quiet-knight` | 4/4 携带 change 经核销 `reconciled`（E4 第二析取命中）；但 mirror `not-mirror`（61/66 不等）→ §四冲突条款，见待人工确认① | 待人工确认①（经人工确认后 → `and-env-tidy` / `and-feature-discard`） |

E3 明细（12 条幽灵注册记录；会话标题来自 API 会话面，仅参考信号）：

- `add-worktree-audit-skill`（双孤儿；会话「andops 未完成会话分析」2026-11-06 21:40）
- `fix-anchor-line-pairing`（双孤儿；会话「andops runner-go 供给链缺失」2026-11-06 16:23）
- `audit-qualify-admit-materials`（双孤儿；会话「qualify 缺测试计划校验」2026-11-06 21:17）
- `gentle-falcon`（双孤儿；会话「qualify/admit 模版材料对齐校验」2026-11-05 23:31）
- `add-deploy-wait-semantics`（双孤儿；会话「deploy提速与早失败义务」2026-11-05 22:52）
- `add-runner-go-image`（双孤儿；2 个会话：「用 and-env-ready 检查 192.168.31.115」2026-11-06 21:17、「and-machine-manage 修复任务」2026-11-06 21:13）
- `add-capability-unit-selection`（双孤儿；会话「执行 and-feature-admit 工作流」2026-11-06 21:17）
- `add-concept-docs-norm`（双孤儿；会话「概念文档规范刻度决断」2026-11-05 18:01）
- `add-reclaim-reference-and-evidence`（双孤儿；会话「Reclaim evidence in AGENTS-deploy.md」2026-11-05 14:09）
- `silent-squid`（双孤儿；会话「gateway 证据缺口卡住 17/21」2026-11-04 20:55）
- `clever-comet`（双孤儿；会话「C:\Users\nixgn 目录可清理项」2026-11-05 11:26）
- `swift-cabin`（仅记录无会话）

无会话孤儿（git worktree 在、会话记录无）命中 3 处：`add-host-clean-skill`、`playful-wizard`、`stellar-meadow`——主分类分别在待人工确认② / 价值榜 C 行 / E2 行，不双档并立，此处仅留痕。

## 待人工确认区

| 对象 | 存疑点 | 双方证据 | 建议问法 |
|------|--------|---------|---------|
| ① `quiet-knight`（feature/extract-verification-pipeline-contract） | E4（4/4 change 核销作废「未完成」信号）与 B 档信号（61 处未提交内容与 master 不等）并立 → §四冲突条款入本区，[禁止] 双档并立；差异含 `and-machine-manage` 副本面整组删除（46 文件「worktree 侧删除、master 侧存在」）与 4 个「master 无此 blob（新增内容）」（and-design-system-audit / and-implementation-audit / and-openspec-upstream-audit 的 criteria 与 lint.py）；关联会话「之前修改了哪些 skill 规范」2026-10-20 后未活跃（17 天） | reconcile `verdict=reconciled` ×4（extract-verification-pipeline-contract 21/21、fix-qualify-completeness-gate-determinacy 13/13、recast-and-machine-into-ai-native-capability 32/32、upgrade-buildkit-and-realign-gc-policy 23/23）vs mirror `verdict=not-mirror`（dirty 66 / compared 21 / equal 5 / mismatched 61）；`merged_to_master=true`（0/413）、`ahead_master=0` | 「quiet-knight 分支已并入 master、4 个 change 全部归档核销，现场仍有 61 处与 master 不等的未提交内容（含 and-machine-manage 副本面整组删除与 4 个 master 没有的新文件）——这些是上次收口未带走的真实工作，还是可弃的过程残留？」 |
| ② `add-host-clean-skill`（feature/add-host-clean-skill） | E4（5/5 change 核销）与 B 档信号（20 处不等）并立，叠加未竟合并态（`in_merge=true`）：MERGE_HEAD `809cce9` 为 master 侧 admit 证据提交（T2 20261101-190006），合并方向 master→feature、6 组 UU 冲突文件（`worktree_merge_check.py`、and-feature-admit SKILL/standards、`norms/AGENTS-openspec.md`，`.opencode` 与根两份副本）；暂存的两个 change 归档目录 master 已有（`2026-11-01-anchor-tier-to-change-delta`、`2026-11-01-sweep-norm-topic-authority-residue` 经 `git ls-tree` 证实）；无会话记录 | reconcile `verdict=reconciled` ×5（add-host-clean-file-sweep 28/28、add-host-govern-skill 38/38、add-owner-gate-for-environment-destructive-ops 13/13、rekey-test-evidence-and-retire-tier 20/20、tune-host-govern-thresholds 20/20）vs mirror `verdict=not-mirror`（dirty 107 / equal 87 / mismatched 20）；`merged_to_master=true`（0/204）、`ahead_master=0`；`git rev-parse MERGE_HEAD` = `809cce9` | 「add-host-clean-skill 分支已全部并入 master、5 个 change 归档核销，现场却卡在一条未完成的 master 合并（MERGE_HEAD 809cce9，6 组冲突）——是按『abort 合并后回收现场』处置，还是先人工审阅那 20 处差异再定？」 |

## 版本记录

- 2026-11-06：正式轮首跑（API 面经桌面版 CLI 2.2.5 恢复；L0-L2 机械结论全量；E4×B 冲突 2 处按 §四入待人工确认区）

**最后更新**：2026-11-06
**版本**：1.0
**依据**：`skills/and-worktree-audit/references/audit-standards.md` v0.3（§三档位 / §四 E 判据 / §五合成 / §七口径 / §八提交义务）
