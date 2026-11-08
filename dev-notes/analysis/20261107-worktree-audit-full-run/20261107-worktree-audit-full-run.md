# 2026-11-07 worktree 在途盘点正式轮（and-worktree-audit 全量运行）

本报告是 `and-worktree-audit` skill 在 0.4 判据（五层流水线 / 在途看板 / L2.5 证据预消化）下的全量正式轮，由 master 执行入口会话驱动，按 `skills/and-worktree-audit/references/audit-standards.md`（v0.4）§七三块口径产出。基准对照：`20261107-worktree-audit-inflight-trial.md`（同日 12:21–12:34 试运行轮，v0.4 e2e 载体）、`20261106-worktree-audit-full-run.md`（v0.3 正式轮，L2.5 定谳的回放源）。

- 盘点时刻：2026-11-07 13:12–13:21（落盘前复核 master tip 未移动）
- master tip 指纹：`f36a04c`（`git -C D:/code/andops rev-parse master` = `f36a04c8e21928fcc5d6a2b911d4a290d764b21f`）
- 执行入口：`D:/code/andops`（master worktree；Step 0 入口检查通过：分支 `master`、依赖 python 3.12.10 / git 2.55.0 / openspec 1.14.3 / opencode 1.19.5 齐备）
- 数据来源记因（原样引用）：`project_id_source=resolved`、`session_source=api`、`changes_source=cli`
- API 面恢复记因：PATH 上 opencode CLI 1.19.5 无 `api` 子命令（首跑 `project_id_source=api-failed`、`session_source=skipped:projectID-unresolved`、`worktrees_api`/`orphan_records` 双零，仅 git 侧可得）；改用桌面版 CLI 2.2.6（`--opencode C:\Users\nixgn\AppData\Roaming\ai.opencode.desktop\cli\2.2.6-x64\opencode-cli.exe`）后 API 契约面全量恢复——33 条会话、19 条已保存 worktree 记录（含 12 条幽灵注册记录）
- 只读边界记因：未执行 `git fetch`（不改远端引用），origin 对比基于本地远端跟踪引用；对被盘对象零写操作（本报告落盘与提交除外，属 §八产物必达）
- 关联伪影记因：master 侧 active change = 0 → `correlations.change_to_branch` 为空映射、`orphans.branches` 为关联伪影（4 条 feature 分支实际均有 worktree 承载，`branch_to_worktree` 完整），不作 E 判据
- 执行入口自身未提交面记因：master 站点 `dirty=true`，唯一内容为未跟踪目录 `dev-notes/tmp/`（其他会话临时散件），不构成 change 载体信号，本报告不处置
- 工具指纹：`skills/_shared/worktree_inventory.py`（含载体感知活跃字段）/ `worktree_archive_reconcile.py` / `worktree_mirror_check.py`（master 入口版，`git -C` 全程显式锁定）

## 一、在途看板（可空头条）

**零在途**（已完成待落地 0 / 实施中 0 / 探讨中 0），E 对账 17 条，待人工确认 0 条。

尾随记因：盘点时刻 2026-11-07 13:21；master tip `f36a04c`；`project_id_source=resolved` / `session_source=api` / `changes_source=cli`；会话面 33 条（master 目录 18、`change-dev` 1、`quiet-knight` 1、`rebind-andops-machine-115` 1、幽灵目录 12）；OpenCode 已保存 worktree 记录 19 条（12 条幽灵）；E 对账 17 条 = E1×1 + E2×2 + E3×12 + E4×2。

零在途的机械依据：

- master 侧 active change = 0（`openspec list --json` = `[]`；`openspec/changes/` 仅 `archive/`）；当日 change `recast-worktree-audit-into-inflight-discovery` 已在 `f36a04c` 归档（13/13）——试运行轮唯一在途行到期收口。
- 4 个现场携带的 10 个 change 全部经 L2 核销 `reconciled`（明细见 E1 / E4 行）：worktree 侧「未全勾」与「dirty」信号按滞后副本作废，不构成未完成。
- 唯一自述被取代的 `playful-wizard` 无 change 携带（`changes_tasks=[]`，`openspec/changes/` 仅 `archive/`），按 §一「被取代的留档不是在途工作」落裁决小节，不入看板。
- 载体三分：A 现场承载（master 执行入口 + 4 个 feature 现场，change 已全部核销转对账）；B 分支承载无现场 0（4 条 feature 分支全部有现场 checkout，`branch_to_worktree` 完整）；C master 登记未开工 0（`changes_registry=[]`）。

## 二、非在途残留对账（含 L2.5 结论与疑似弃坑）

| 编号 | 对象 | 判据命中 | L2.5 结论 | 处置去向 |
|------|------|---------|-----------|---------|
| E1 | `rebind-andops-machine-115` | `merged ∧ ¬dirty ∧ ¬in_merge`（`ahead_master=0 / behind 50`，clean）；携带 change `rebind-andops-machine-115` 经核销 `reconciled`（归档 `2026-11-06-rebind-andops-machine-115` 10/10，来源：现场目录）——代码终端态；la = session 2026-11-06 21:17（stale 0），1 会话 | 不适用（无 mismatch） | `and-env-tidy`（对账处置） |
| E2 | `stellar-meadow` @`21f26f3` | detached ∧ master 可达（`merge-base --is-ancestor 21f26f3 master` exit 0；`ahead 0 / behind 62`）∧ `¬dirty` ∧ `¬in_merge`；head 为 2026-11-06 admit 集成验证证据提交（T2 20261106-135234）；la = branch 2026-11-06 14:02（stale 0），无会话 | 不适用（未提交面为零） | `and-feature-qualify`（游离态固化）或 tidy |
| E2 | `change-dev` @`f36a04c`（= master tip） | detached ∧ HEAD 为 master tip（`ahead 0 / behind 0`）∧ `¬dirty` ∧ `¬in_merge`；有 1 条 attached 会话「and-machine-manage 查 31.115 卡住」2026-11-07 13:16（stale 0，现场不在空闲态） | 不适用（未提交面为零） | `and-feature-qualify`（游离态固化，待该会话结束后）或 tidy |
| E3 | 12 条幽灵注册记录（明细见下） | `orphan_records` 非空（OpenCode 记录在、git 无）：11 条双孤儿（记录 + 游离会话，共 12 个会话）、`swift-cabin` 仅记录无会话；对账处置语义（空壳 / 被引用 / 非空）指针见 `skills/and-env-tidy/references/governance-standards.md` | 不适用（无工作树） | `and-env-tidy`（对账处置；会话侧闲置回收同入口） |
| E4 | `add-host-clean-skill` | 5/5 携带 change 经核销 `reconciled`（E4 第二析取命中：add-host-clean-file-sweep 28/28、add-host-govern-skill 38/38、add-owner-gate-for-environment-destructive-ops 12/13→归档 13/13、rekey-test-evidence-and-retire-tier 20/20、tune-host-govern-thresholds 20/20；来源：现场目录）∧ mirror `not-mirror`（dirty 107 / compared 107 / equal 87 / mismatched 20）∧ `in_merge=true`；`merged_to_master=true` / `ahead_master=0` / `behind 213`；la = branch 2026-11-01 16:57（stale 5），无会话 | **冲突标记 20/20**：MERGE_HEAD 存在（`809cce9`，master 侧 admit 证据提交 T2 20261101-190006）；未解决路径 9 条 / 5 组（`.opencode` 与根 `skills/` 两份副本：`worktree_merge_check.py`、`test_worktree_merge_check.py`、`and-feature-admit/SKILL.md`、`and-feature-admit/references/integration-standards.md`，另 `norms/AGENTS-openspec.md`）；文件级冲突标记抽样实锤（`and-feature-admit/SKILL.md` 第 3/6/9 行 `<<<<<<<` / `=======` / `>>>>>>>`）；携带 change 全归档——未竟合并定谳为可弃过程态（与试运行轮、正式轮 ② 定谳一致） | 经人工确认后 → `and-env-tidy` / `and-feature-discard` |
| E4 | `quiet-knight` | 4/4 携带 change 经核销 `reconciled`（E4 第二析取命中：extract-verification-pipeline-contract 21/21、fix-qualify-completeness-gate-determinacy 13/13、recast-and-machine-into-ai-native-capability 32/32、upgrade-buildkit-and-realign-gc-policy 0/23→归档 23/23；来源：现场目录）∧ mirror `not-mirror`（dirty 66 / compared 21 / equal 5 / mismatched 61）；`merged_to_master=true` / `ahead_master=0` / `behind 422`；la = session 2026-10-20 09:18（**stale 18 > 14，站点级标注疑似弃坑**），1 会话（「之前修改了哪些 skill 规范」） | **过期副本 56 + 死路径残影 5 + 真未知 0**（明细见下节）；正式轮 ① 的 61 处原始计数经预消化全部定谳 | 经人工确认后 → `and-env-tidy` / `and-feature-discard` |

### L2.5 证据预消化明细（mismatch 全量 81 处，逐条机械分类）

| 对象 | mismatch 构成 | 分类 | 定谳证据（机械可复核） |
|------|---------------|------|------------------------|
| `add-host-clean-skill` | 20 ×「内容指纹不等（真实修改）」 | **冲突标记 ×20** | `in_merge=true` + MERGE_HEAD `809cce9`；9 条 unmerged 路径（5 组，双份布局副本）；`and-feature-admit/SKILL.md` 含 `<<<<<<< HEAD` / `>>>>>>> master`；分支 `0/213` 全落后 + `reconciled ×5` |
| `quiet-knight` | 45 ×「worktree 侧删除、master 侧存在」 | **过期副本 ×44 + 死路径残影 ×1** | 44 路径在 master 工作树实有（`Test-Path` 逐路径为真，且 master 现行持续维护该 skill：`5e07a7c` 2026-11-07）；残影 1：`and-machine-manage/references/intents.md` 在 master 已不存在（`5a8a8ab` 删除）——worktree 删除方向与 master 淘汰方向一致，但整组删除意图已被 master 现行保留覆盖 |
| `quiet-knight` | 12 ×「内容指纹不等（真实修改）」 | **过期副本 ×12** | 11 路径内容可追至 master 既有 blob（`rev-list --all --objects` 逐路径比对命中）；`.opencode/.andops-manifest.json` 为旧技能命名清单（`and-design-system-audit` / `and-openspec-upstream-audit`，master 已改名 `and-design-audit` / `and-upstream-audit`） |
| `quiet-knight` | 4 ×「master 无此 blob（新增内容）」 | **死路径残影 ×4** | 4 路径在 master 工作树均不存在（`Test-Path` = False）：`and-design-system-audit/references/audit-criteria.md`、`and-openspec-upstream-audit/references/audit-criteria.md`（改名遗留）、`and-openspec-upstream-audit/lint.py`、`and-implementation-audit/references/audit-criteria.md`（master 该目录无此文件） |

**分类汇总**：冲突标记 20 / 过期副本 56 / 死路径残影 5 / 真未知 0（合计 81）。分类未触发任何处置动作（只读红线）。

### E3 明细（12 条幽灵注册记录；会话标题来自 API 会话面，仅参考信号）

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

无会话孤儿（git worktree 在、会话记录无）命中 3 处：`add-host-clean-skill`、`playful-wizard`、`stellar-meadow`——主分类分别在 E4 / 裁决小节 / E2 行，不双结论并立，此处仅留痕。

### 值得？否 → 裁决小节（§3.3 象限，非 E 编号）

| 对象 | 双轴判定 | 证据指针 | 建议下一步 |
|------|----------|----------|-----------|
| `playful-wizard`（feature/rebind-andops-115-draft） | 值得？**否**（目标已被取代）/ 可以？是（clean、无冲突、无阻塞、非滞后镜像——独立草稿非副本） | 领先提交 `c8dd097` 自述「chore(draft): 固化 rebind-andops-machine-115 前期草稿（192.168.31.x 旧网段口径与 REGISTRY_PORT 键名漂移，已被 feature/rebind-andops-machine-115 正式声明取代；留档待人工裁决）」（陷阱 2 校准锚点原样命中），另 2 个为 master 合并提交（`8e6abb8`、`8af4326`）；改动面仅 `.opencode/machines/115.env`、`.opencode/machines/active`（`git show --stat c8dd097`）；`ahead 3 / behind 64`、`ahead_origin=28`（28 提交未推送）；无 change 携带；无会话；stale 1 | 裁决：人工裁决保留归档 or `and-feature-discard` 受控废弃（原 C 档语义，0.4 起落处置侧） |

### 疑似弃坑小节

- change 行命中 0：本轮零在途，无未完成 change 行越过 14 天政策线。
- 站点级标注 1：`quiet-knight` stale 18（session 2026-10-20 后未活跃）——已随 E4 行标注「疑似弃坑」；其 4 个 change 全部归档核销，弃坑判读不改变处置去向（经人工确认后 tidy / discard），人可救回（任一时间源刷新即回板）。

## 三、待人工确认区

**空（0 条）**——L2.5 预消化后仅真未知上送，本轮真未知 0；活跃不可得 0（全部站点 / 分支 / change 行 `last_activity` 非空）；判据冲突 0（E4 两处均由 L2.5 定谳，不再与在途信号并立，故不入本区）。正式轮 ①② 两条「E4 × 真实修改信号并立」已连续两轮证据定谳（冲突标记 / 过期副本 + 死路径残影），残影 / 过期副本类证据已在表内留指针供人工覆核。

**版本记录**

- 2026-11-07：0.4 判据全量正式轮首跑（master 侧 active change 归零后首次；五层流水线全量，81 处既有现场 mismatch 全部定谳、零在途、待人工确认 0；新增 `change-dev` E2 命中）

**最后更新**：2026-11-07
**版本**：1.0
**依据**：`skills/and-worktree-audit/references/audit-standards.md` v0.4（§一在途定义 / §三在途与看板判据 / §四 E 判据 / §5.2 活跃取源映射 / §5.3 L2.5 分类 / §七三块口径 / §八提交义务）
