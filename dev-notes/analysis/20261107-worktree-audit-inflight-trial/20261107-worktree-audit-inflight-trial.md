# 2026-11-07 worktree 在途盘点试运行轮（audit-standards 0.4 五层流水线 e2e）

本报告是 change `recast-worktree-audit-into-inflight-discovery` 任务 5.2 / 5.3 的真实现场只读试运行，按 `skills/and-worktree-audit/references/audit-standards.md`（v0.4）§七三块口径产出，由 master 执行入口会话驱动。基准对照：`20261106-worktree-audit-full-run.md`（v0.3 正式轮，本轮 L2.5 收敛判据的录证回放源）。

- 盘点时刻：2026-11-07 12:21–12:34（落盘前复核 master tip 未移动）
- master tip 指纹：`3cfb217`（`git -C D:/code/andops rev-parse master` = `3cfb217561a46322d1ee192b5e1eab680b0916a7`）
- 执行入口：`D:/code/andops`（master worktree，Step 0 入口检查通过：分支 master、依赖 python/git/openspec/opencode 齐备）
- 数据来源记因（原样引用）：`project_id_source=resolved`、`session_source=api`、`changes_source=cli`
- API 面恢复记因：PATH 上 opencode CLI 1.19.5 无 `api` 子命令（首跑 `project_id_source=api-failed`、`session_source=skipped:projectID-unresolved`，会话面零可得）；正式轮所用的桌面版 CLI 2.2.5 路径已随版本升级失效，改用 2.2.6（`--opencode C:\Users\nixgn\AppData\Roaming\ai.opencode.desktop\cli\2.2.6-x64\opencode-cli.exe`）后 API 契约面全量恢复——32 条会话、18 条已保存 worktree 记录（含 12 条幽灵注册记录）
- 只读边界记因：未执行 `git fetch`（不改远端引用），origin 对比基于本地远端跟踪引用；全程对被盘对象零写操作（本报告落盘与提交除外，属 §八产物必达）
- 关联伪影记因：master 侧唯一 active change 即本 change 且无关联分支 → `correlations.change_to_branch` 为空映射、`orphans.branches` 为关联伪影（4 条 feature 分支实际均有 worktree 承载，`branch_to_worktree` 完整），不作 E 判据（与正式轮同构）
- 工具指纹：`skills/_shared/worktree_inventory.py`（含本 change 新增载体感知活跃字段）/ `worktree_archive_reconcile.py` / `worktree_mirror_check.py`（master 入口版，`git -C` 全程显式锁定）

## 一、在途看板（可空头条）

**1 个在途 change（已完成待落地 0 / 实施中 1 / 探讨中 0），E 对账 16 条，待人工确认 0 条。**

尾随记因：盘点时刻 2026-11-07 12:34；master tip `3cfb217`；`project_id_source=resolved` / `session_source=api` / `changes_source=cli`；会话面 32 条（master 目录 18、`quiet-knight` 1、`rebind-andops-machine-115` 1、幽灵目录 12）；OpenCode 已保存 worktree 记录 18 条（12 条幽灵）；E 对账 16 条 = E1×1 + E2×1 + E3×12 + E4×2。

| change | 进度 | 载体形态 | 会话亲缘 | 活跃 | 值得？ | 可以？ | 建议下一步 |
|--------|------|----------|----------|------|--------|--------|-----------|
| `recast-worktree-audit-into-inflight-discovery` | 11/13（来源：master 目录） | A 现场承载（执行入口站点；登记与实施同站） | master 目录 18 会话，最近「执行 and-worktree-audit skill」2026-11-07 12:21（本轮会话；非定向归因） | 登记未提交 = 新生（`registered-uncommitted`，`stale_days=0`）；站点级 la = session 12:21 | 是（本轮实施目标本身，无取代声明） | 是（`in_merge=false` / 无阻塞 / 非滞后镜像——在途源头） | 推进：继续实施 5.2/5.3 → 准出收口 |

- 生命周期分组：实施中 ×1（`changes_tasks` 11/13 未收口 + 现场未提交实施面）；已完成待落地 ×0；探讨中 ×0。
- 证据指针：`changes_registry[].last_activity.source=registered-uncommitted`（`stale_days=0`）；master 站点 `dirty=true`、`changes_tasks=[recast 11/13 in-progress]`、`ahead_master=0`、`in_merge=false`；mirror 对 master 自身 `not-mirror`（57 处，构成见「master 站点未提交面」）——在途源头现场，非残留。
- **自指命中记因**：proposal 指出的盲区（「本 change 自身在 master 登记未开工，于任何可想象输出中均不出现」）本轮反例实证——本 change 以 A 形态入榜，站点行在途表达（dirty + 11/13 + 本会话活跃）与 change 行（registered-uncommitted 新生）双可见。

### master 站点未提交面（在途证据，不入残留分类）

mirror check 对执行入口自身 `not-mirror`（dirty 57 / mismatched 57），构成三类：

- 本 change 实施面 54 处：`skills/` 源面 6 改 + 新测试 1 增、`.opencode/skills/` 镜像面 6 改 + 1 增（4.1 镜像同步产物）、`openspec/changes/recast-*/` 4 增、`dev-notes/test-plans/recast-*/` 1 增（5.1 产物）；
- B 档残留 1 处：`.opencode/commands/and-worktree-audit.md` 未提交修改（`add-worktree-audit-skill` 收尾注册残留，正式轮已判定，本 change 准出时核对并入提交面或交 tidy）；
- 对面会话临时产物 37 处：`dev-notes/tmp/` 未跟踪散件（其他会话 drill/probe 脚本与草稿），属 tidy 对账候选，本报告不处置。

## 二、非在途残留对账（含 L2.5 结论与疑似弃坑）

| 编号 | 现场 | 判据命中 | L2.5 结论 | 处置去向 |
|------|------|---------|-----------|---------|
| E1 | `rebind-andops-machine-115` | `merged ∧ ¬dirty ∧ ¬in_merge`（`ahead 0 / behind 46`，clean）；携带 change 经核销 `reconciled`（归档 `2026-11-06-rebind-andops-machine-115` 10/10）——代码终端态；la = session 2026-11-06 21:17（stale 0），1 会话 | 不适用（无 mismatch，mirror `clean`） | `and-env-tidy`（对账处置） |
| E2 | `stellar-meadow` @`21f26f3` | detached ∧ master 可达（`ahead 0 / behind 58`，祖先可证）∧ `¬dirty`；head 为 2026-11-06 的 admit 集成验证证据提交；la = branch 2026-11-06 14:02（stale 0），无会话 | 不适用（未提交面为零） | `and-feature-qualify`（游离态固化）或 tidy |
| E3 | 12 条幽灵注册记录（明细见下） | `orphan_records` 非空（OpenCode 记录在、git 无）：11 条双孤儿（记录 + 游离会话，共 12 个会话）、`swift-cabin` 仅记录无会话；对账处置语义（空壳 / 被引用 / 非空）指针见 `skills/and-env-tidy/references/governance-standards.md` | 不适用（无工作树） | `and-env-tidy`（对账处置；会话侧闲置回收同入口） |
| E4 | `add-host-clean-skill` | 5/5 携带 change 经核销 `reconciled`（E4 第二析取命中）∧ mirror `not-mirror`（20/107 不等）∧ `in_merge=true`；la = branch 2026-11-01 16:57（stale 5），无会话 | **冲突标记 20/20**：MERGE_HEAD `809cce9` 存在；文件级冲突标记实锤（抽样 3 文件 2 命中 `<<<<<<<`/`>>>>>>>`：`worktree_merge_check.py`、`and-feature-admit/SKILL.md`）；分支 `0/209` 全落后——合并完成与否不改变落后事实（正式轮 ② 定谳回放一致） | 经人工确认后 → `and-env-tidy` / `and-feature-discard` |
| E4 | `quiet-knight` | 4/4 携带 change 经核销 `reconciled`（E4 第二析取命中）∧ mirror `not-mirror`（61/66 不等）；la = session 2026-10-20 09:18（**stale 18 > 14，疑似弃坑标注**），1 会话（「之前修改了哪些 skill 规范」） | **过期副本 56 + 死路径残影 5 + 真未知 0**（明细见 L2.5 节；正式轮 ① 的 61 处原始计数本轮全部预消化定谳） | 经人工确认后 → `and-env-tidy` / `and-feature-discard` |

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

无会话孤儿（git worktree 在、会话记录无）命中 3 处：`add-host-clean-skill`、`playful-wizard`、`stellar-meadow`——主分类分别在 E4 / 裁决小节 / E2 行，不双结论并立，此处仅留痕。

### 值得？否 → 裁决小节（§3.3 象限，非 E 编号）

| 现场 | 双轴判定 | 证据指针 | 建议下一步 |
|------|----------|----------|-----------|
| `playful-wizard`（feature/rebind-andops-115-draft） | 值得？**否**（目标已被取代）/ 可以？是（clean、无冲突、无阻塞、非滞后镜像——独立草稿非副本） | 领先提交 `c8dd097` 自述「已被 feature/rebind-andops-machine-115 正式声明取代；留档待人工裁决」（陷阱 2 校准锚点原样命中），另 2 个为 master 合并提交（`8e6abb8`、`8af4326`）；`ahead 3 / behind 60`、`ahead_origin=28`（28 提交未推送）；无 change 携带；无会话；stale 1 | 裁决：人工裁决保留归档 or `and-feature-discard` 受控废弃（原 C 档语义，0.4 起落处置侧） |

### 疑似弃坑小节

- change 行命中 0：唯一在途行 `recast-worktree-audit-into-inflight-discovery` 为新生（stale 0），无未完成 change 行越过 14 天线。
- 站点级标注 1：`quiet-knight` stale 18（session 2026-10-20 后未活跃）——已随 E4 行标注「疑似弃坑」；其全部 4 个 change 已归档核销，弃坑判读不改变处置去向（经人工确认后 tidy / discard），人可救回（任一时间源刷新即回板）。

## 三、L2.5 证据预消化明细（任务 5.3 载体）

L1/L2 产出 mismatch 全量 81 处（feature 现场面；master 自身 57 处为在途实施证据，见上节，不入残留分类），逐条机械分类（判据 = `references/audit-standards.md` §5.3 四分类）：

| 现场 | mismatch 构成 | 分类 | 定谳证据（机械可复核） |
|------|---------------|------|------------------------|
| `add-host-clean-skill` | 20 ×「内容指纹不等（真实修改）」 | **冲突标记 ×20** | MERGE_HEAD 存在（`git rev-parse MERGE_HEAD` = `809cce9`，master 侧 admit 证据提交 T2 20261101-190006）；文件级冲突标记抽样实锤 2/3（`skills/_shared/worktree_merge_check.py`、`skills/and-feature-admit/SKILL.md` 含 `<<<<<<<`/`>>>>>>>`）；分支 `0/209` 全落后 + `reconciled ×5`——未竟合并定谳为可弃过程态（与正式轮 ② 人工定谳一致） |
| `quiet-knight` | 45 ×「worktree 侧删除、master 侧存在」 | **死路径残影 ×1 + 过期副本 ×44** | 残影 1：`and-machine-manage/references/intents.md` 在 master 工作树已不存在（提交 `5a8a8ab` 2026-11-05 删除）——worktree 删除方向与 master 提交态一致。副本 44：44 路径在 master 工作树全部实有（master 提交史从未删除过这些路径）；qk HEAD 为 master 祖先（`ahead 0 / behind 418`）→ 删除内容按构造 ∈ master 历史 blob（ls-tree 逐路径比对：15 条与 master 当前 blob 相等、29 条为历史旧版、0 条 master 侧无源）；叠加 `reconciled ×4`——删除面为 master 已有工作的过时工作台状态，不含领先工作 |
| `quiet-knight` | 12 ×「内容指纹不等（真实修改）」 | **过期副本 ×12** | 12 路径在 master 树全部实有（ls-tree 逐一证实，master 侧为新 blob）；qk 侧为旧版未提交副本（祖先构造 + 携带 change `extract-verification-pipeline-contract` 等 4 个全部 `reconciled`：21/21、13/13、32/32、23/23） |
| `quiet-knight` | 4 ×「master 无此 blob（新增内容）」 | **死路径残影 ×4** | 4 路径在 master 工作树均不存在：`and-design-system-audit`（master 现名 `and-design-audit`）、`and-openspec-upstream-audit`（master 现名 `and-upstream-audit`）、`and-implementation-audit/references/audit-criteria.md`（master 该目录无此文件）——skill 改名遗留，与正式轮 ① 人工定谳（「4 个『master 无此 blob』实为死路径改名残影」）一致 |

**分类汇总**：冲突标记 20 / 过期副本 56 / 死路径残影 5 / 真未知 0（合计 81）。

**收敛声明**：待人工确认区 = **空**。正式轮 ①② 两条「E4 × 真实修改信号并立」冲突，本轮经 L2.5 预消化后全部落 E4 行的 L2.5 结论列（冲突标记 / 过期副本均有定谳证据），不再构成双结论并立；活跃不可得 0（全部站点/分支/change 行 `last_activity` 非空）；判据冲突 0。残影 / 过期副本类定谳证据均已在表内留指针供人工覆核；分类未触发任何处置动作（只读红线）。

## 四、待人工确认区

**空（0 条）**——L2.5 预消化后仅真未知上送，本轮真未知为 0；这是对 design「证据悬崖」修复的现场实证：正式轮同址产出 2 条待确认（quiet-knight 61 处不等、add-host 卡死合并整包甩给人类），本轮同址 0 条，81 处 mismatch 全部带证据定谳入对账行。

## 五、载体三分与头条语义核对（任务 5.2 判据）

- **A 现场承载 ✓**：本 change（master 执行入口站点，登记与实施同站——5.2 预言的活体标本命中）+ 3 个 feature 现场携带 change（`quiet-knight` 4、`add-host-clean-skill` 5、`rebind-andops-machine-115` 1，均经核销转对账）。站点行的在途表达核对通过：master 站点行 `dirty=true` + `changes_tasks` 11/13 + la = session（本轮会话 12:21）。
- **B 分支承载无现场**：无自然实例（4 条 feature 分支全部有现场 checkout）。分支挂点现场命中 ×4（`feature_branches[].last_activity` 全部为 committerdate，source=`branch`）；`branch_tasks` 三态（有副本 / 缺文件 / 失败存疑）由 1.2 单元 fixture 覆盖；本 change 无关联分支 → `branch_tasks=null`「无关联分支」路径现场命中。
- **C master 登记未开工**：registry 挂点活体命中——本 change 自身 `changes_registry[].last_activity.source=registered-uncommitted`（新生，`stale_days=0`），C 挂点数据流当轮验证；载体级 C（无现场携带）无自然实例，机械覆盖归 1.1 单元 fixture（历史实例 `pin-host-baseline-and-gate-provision`：起草时未提交、实施前已归档，快瞬态不可依赖）。
- **活跃三挂点现场命中**：per-site 双源都出现——master / quiet-knight / rebind = `session` 源（会话时间胜出 committerdate），`add-host-clean-skill` / `stellar-meadow` = `branch` 源；per-branch ×4 = committerdate；per-change ×1 = `registered-uncommitted`。
- **零在途头条语义核对**：本轮非空（1 在途），头条单一句法成立（在途计数先行，对账 16 条未稀释）；零在途场景以正式轮回放对照——当晚 master 侧 active changes=0，按 v0.4 §七该轮应直书「零在途」一行结论，结构位可空成立。

## 版本记录

- 2026-11-07：试运行轮首跑（audit-standards v0.4 五层流水线全量：L0 采集 → L1 排除 → L2 核销与镜像 → L2.5 证据预消化 → L3 在途看板；81 处 feature 现场 mismatch 全部定谳、待人工确认区空；API 面经桌面版 CLI 2.2.6 恢复）。作为 change `recast-worktree-audit-into-inflight-discovery` 任务 5.2 / 5.3 的 e2e 判定载体。

**最后更新**：2026-11-07
**版本**：1.0
**依据**：`skills/and-worktree-audit/references/audit-standards.md` v0.4（§三在途与看板判据 / §四 E 判据 / §5.2 活跃取源映射 / §5.3 L2.5 分类 / §七三块口径 / §八提交义务）
