# 2026-11-08 worktree 在途盘点（and-worktree-audit skill，0.6 口径）

按 `skills/and-worktree-audit/references/audit-standards.md`（v0.6）两面口径产出：结论页 5 秒扫读 + 证据附录覆核，`#` 编号为两面唯一桥。本轮为 0.6 双层看板口径首轮正式运行。

- 盘点时刻：2026-11-08 15:47:28 开始（+08:00），落盘前复核 master tip 未移动
- master tip 指纹：`a1d01e7`（`git -C D:/code/andops rev-parse master` = `a1d01e702703c3c116a304c131d112779f688df1`）
- 执行入口：`D:/code/andops`（master worktree，Step 0 入口检查通过；会话原在游离态 worktree `crisp-squid`，经用户确认后 `session_move` 迁入入口执行）
- 数据面：会话 46 条（master 目录 28、附着 4、游离 14）；已保存 worktree 记录 17 条（git 现场 7 + 幽灵注册 10）；活跃 change 0（全部已归档）；feature 分支 2
- 口径与指纹：audit-standards v0.6；`opencode --version` 1.19.5；元数据 db 一审全成，命中表 `project` / `session_v2` / `worktree`

## 结论页

**头条计数**：1 个在途，已完成待落地 0 / 实施中 1 / 探讨中 0｜残留 19 条｜待人工确认 1 条｜tip a1d01e7

**只读声明**：本轮对全部被盘对象零写操作，仅本报告在执行入口侧落盘与提交，属 §八产物必达。

### 双层看板·主表（现场行）

| 现场（会话标题） | 在做什么 | change / 进度 | 活跃 | 建议下一步 |
|------|------|------|------|------|
| 执行 and-worktree-audit skill 审计，master 入口，目录 28 会话 | 2 处命令入口描述文案同步未提交，内容与随包 skill 现行口径一致 | 载体A 无 change，载体未提交工作 | 今天，本会话活跃中 | 推进，#1 |

附表（B 分支承载 / C master 登记）：零在途，不设节。两条 feature 分支均已检出现场且内容全部并入 master；master 登记型 change 为零。

### 动词要点

推进组：

- 推进「执行 and-worktree-audit skill 审计」现场，2 处命令描述同步未提交，实施中，#1

待确认组：

- 待确认入口那 2 处命令描述同步提交还是还原，#6

残留组：

- 可弃 2 个已核销现场，change 全部归档且差异经预消化定谳为非新工作，人工点头，#2
- 需固化 4 个 detached 空壳现场，无未提交内容且 master 全可达，#3
- 可回收 10 条幽灵注册记录，含 11 条游离会话，#4
- 可回收 3 条纯游离会话，无注册记录无现场，#5

### 残留清单

| # | 对象 | 它是什么 | 处置 | 交谁 |
|---|------|---------|------|------|
| #2 | 已核销现场 ×2 | 主机治理域 5 个 change 与验证管线域 4 个 change 全部归档核销，分支均已并入 master 并推送；残留分别为卡死的 master 合并残局与实施期旧版工作副本，经预消化定谳为非新工作 | 可弃 | 人工点头 → and-feature-discard / and-env-tidy |
| #3 | detached 空壳现场 ×4 | 四个 detached 现场停留在旧收口提交或 11-06 正式盘点轮报告提交上，内容已全部并入 master，无未提交内容；会话最近活动 11-07 至 11-08 | 需固化 | and-feature-qualify 或 and-env-tidy |
| #4 | 幽灵注册记录 ×10 | 注册表有、git 无的 worktree 记录，目录全为已收口现场名，全部带游离会话共 11 条 | 可回收 | and-env-tidy |
| #5 | 纯游离会话 ×3 | 会话记录指向既无 git 现场也无注册记录的目录，三题分别为部署前数据清理探讨、监控面板数据为空、密钥管理页面 | 可回收 | and-env-tidy |
| #6 | 入口未提交修改 2 处 | 命令描述文案同步，内容与随包 skill 现行 frontmatter 一致，无关联 change | 待确认 | 人工 |

## 证据附录

### 逐对象

**#1 master 入口（在途行）**

- 判据：在途信号 3（dirty ∧ mirror not-mirror，非残影类）；载体A
- 对象：`D:/code/andops`（master @ `a1d01e7`，is_master）
- 字段投影：`dirty=true`、`in_merge=false`、`ahead_master=0 / behind_master=0`、`merged_to_master=true`；mirror `verdict=not-mirror`，dirty 2 / compared 2 / equal 0 / mismatched 2（`.opencode/commands/and-feature-admit.md`、`.opencode/commands/and-worktree-audit.md`，均「内容指纹不等（真实修改）」）；diff 实测各 1 行 description 更新（admit 消费「迭代三件套」表述、audit 双层看板表述）；`changes_tasks=[]`、`changes_source=cli`；`last_activity` session 2026-11-08 15:48:01，`stale_days=0`；会话亲缘：master 目录 28 会话，主会话「执行 and-worktree-audit skill 审计」（本轮会话，idle 无值=活跃中）；HEAD 主题「docs(governance): 环境治理报告 20261108-151952（孤儿空壳 purge ×2、入口 recycle ns 兜底 ×1、目标机 bare 全量对账 111 分支；悬挂分支/ref ×7 与 contract ns ×61 入契约节待人工/废弃链裁决）」；无领先提交且无 change，按 §5.1 属信号弱场景，行内容以 mirror mismatch 字段 + diff 直读合成
- 复核：`git -C D:/code/andops status --porcelain`；`git -C D:/code/andops diff -- .opencode/commands/and-feature-admit.md .opencode/commands/and-worktree-audit.md`；`python skills/_shared/worktree_mirror_check.py --dir D:/code/andops --master-dir D:/code/andops`

**#2.1 已核销现场一（主机治理域，卡死合并）**

- 判据：E4 第二臂（L2 核销 5/5 `reconciled`）；L2.5 冲突标记定谳
- 对象：`C:/Users/nixgn/.local/share/opencode/worktree/338194/add-host-clean-skill`（feature/add-host-clean-skill @ `02dca6c`，无会话，HEAD 主题兜底）
- 字段投影：`dirty=true`、`in_merge=true`（MERGE_HEAD `809cce9`「test(admit): master 集成验证证据与收口报告 T2 20261101-190006」，合并方向 master→feature，UU 冲突 8 文件 4 组路径：`worktree_merge_check.py` 及其测试、and-feature-admit SKILL 与 integration-standards、`norms/AGENTS-openspec.md`，各含 `.opencode` 与根两份副本）；`merged_to_master=true`、`ahead_master=0 / behind 304`、origin 同步 `0/0`；mirror `verdict=not-mirror`，dirty 107 / compared 107 / equal 87 / mismatched 20；reconcile ×5 全勾：add-host-clean-file-sweep 28/28（归档 2026-11-02）、add-host-govern-skill 38/38（2026-11-02）、add-owner-gate-for-environment-destructive-ops 13/13（2026-11-03，worktree 侧 12/13 为滞后副本）、rekey-test-evidence-and-retire-tier 20/20（2026-11-02）、tune-host-govern-thresholds 20/20（2026-11-02）；HEAD 主题「test(qualify): add-host-clean-skill 分层测试证据（指纹 5c4b800）与门禁自证」；proposal Why 摘句：「本地 Windows 开发主机的磁盘空间与布局长期无主……写一套机制闭集 + 按 OS 分域声明的主机治理能力」；`last_activity` branch 2026-11-01 16:57:38，`stale_days=6`；L2.5：in_merge=true 现场级命中冲突标记类，20 处不等均为合并残局组成部分（UU 8 + 已暂存合并产物 12），无真未知
- 复核：`git -C <对象目录> status --porcelain`；`git -C <对象目录> log -1 --format="%h %s" MERGE_HEAD`；`python skills/_shared/worktree_mirror_check.py --dir <对象目录> --master-dir D:/code/andops`；`python skills/_shared/worktree_archive_reconcile.py --master-dir D:/code/andops --change add-host-clean-file-sweep --change add-host-govern-skill --change add-owner-gate-for-environment-destructive-ops --change rekey-test-evidence-and-retire-tier --change tune-host-govern-thresholds`

**#2.2 已核销现场二（验证管线域，旧版工作副本）**

- 判据：E4 第二臂（L2 核销 4/4 `reconciled`）；L2.5 死路径残影 4 + 过期副本 58 定谳
- 对象：`C:/Users/nixgn/.local/share/opencode/worktree/338194/quiet-knight`（feature/extract-verification-pipeline-contract @ `749c0a0`，会话「废弃——之前修改了哪些 skill 规范」）
- 字段投影：`dirty=true`、`in_merge=false`、`merged_to_master=true`、`ahead_master=0 / behind 513`、origin 同步 `0/0`；mirror `verdict=not-mirror`，dirty 66 / compared 21 / equal 4 / mismatched 62；reconcile ×4 全勾：extract-verification-pipeline-contract 21/21（归档 2026-10-20）、fix-qualify-completeness-gate-determinacy 13/13（2026-10-21）、recast-and-machine-into-ai-native-capability 32/32（2026-10-21）、upgrade-buildkit-and-realign-gc-policy 23/23（2026-10-24，worktree 侧 0/23 为滞后副本，E4 校准锚点原样复现）；HEAD 主题「test(verification): 记录合并与冲突结果」；proposal Why 摘句：「验证执行顺序目前有四个陈述点，产出三种行为……两个真正执行顺序的 skill 都在构建之后才跑单元测试，与规范的必须相反」；`last_activity` session 2026-11-07 17:11:31，`stale_days=0`；L2.5 分类：死路径残影 4——`and-openspec-upstream-audit` 目录不存在（master 现名 `and-upstream-audit`）、`and-design-system-audit` 目录不存在（现名 `and-design-audit`）、`and-implementation-audit/references/audit-criteria.md` 文件级改名（目录在，references 仅存 `audit-standards.md`，体系性命名统一）；过期副本 58——and-machine-manage 副本面整组删除 45（master 侧全部存在且现行保留）+ 真实修改 13（master 侧同路径均有演进版）；定谳证据：mismatch 文件 mtime 集中 2026-10-20/21（与 4 个归档 change 实施期吻合，如 safety-redlines.md 2026-10-21 9:06、check_skill_contracts.py 2026-10-20 23:05）、`check_skill_contracts.py` master 版为演进超集（+156/−51）、4 change 全部 reconciled；无真未知
- 复核：`git -C <对象目录> status --porcelain`；`python skills/_shared/worktree_mirror_check.py --dir <对象目录> --master-dir D:/code/andops`；`python skills/_shared/worktree_archive_reconcile.py --master-dir D:/code/andops --change extract-verification-pipeline-contract --change fix-qualify-completeness-gate-determinacy --change recast-and-machine-into-ai-native-capability --change upgrade-buildkit-and-realign-gc-policy`；`git -C D:/code/andops diff --stat --no-index <对象目录>/.opencode/skills/_shared/tests/check_skill_contracts.py D:/code/andops/.opencode/skills/_shared/tests/check_skill_contracts.py`

**#3.1 detached 空壳（归档收口提交）**

- 判据：E2（detached ∧ master 可达 ∧ 无未提交内容）
- 对象：`C:/Users/nixgn/.local/share/opencode/worktree/338194/calm-eagle` @ `df68af9`，会话「文档change免三方案与dev-notes目录问题」
- 字段投影：`detached=true`、`dirty=false`、`ahead_master=0 / behind 1`；HEAD 主题「chore(openspec): 归档 admit-legacy-branches-and-migrate-dev-notes-layout（30/30 收口完成）」；`last_activity` session 2026-11-08 15:16:41，`stale_days=0`
- 复核：`git -C <对象目录> status --porcelain`；`git -C D:/code/andops merge-base --is-ancestor df68af9 master && echo reachable`

**#3.2 detached 空壳（归档收口提交）**

- 判据：E2
- 对象：`C:/Users/nixgn/.local/share/opencode/worktree/338194/change-dev` @ `f36a04c`，会话「and-machine-manage 查 31.115 卡住」
- 字段投影：`detached=true`、`dirty=false`、`ahead_master=0 / behind 91`；HEAD 主题「chore(archive): 归档 change recast-worktree-audit-into-inflight-discovery（13/13 任务、4 份证据、e2e pass）」；`last_activity` session 2026-11-07 16:51:25，`stale_days=0`
- 复核：`git -C <对象目录> status --porcelain`；`git -C D:/code/andops merge-base --is-ancestor f36a04c master && echo reachable`

**#3.3 detached 空壳（master tip 同点）**

- 判据：E2
- 对象：`C:/Users/nixgn/.local/share/opencode/worktree/338194/crisp-squid` @ `a1d01e7`（= master tip），无会话（本轮会话迁出后无挂靠）
- 字段投影：`detached=true`、`dirty=false`、`ahead_master=0 / behind 0`；HEAD 主题「docs(governance): 环境治理报告 20261108-151952……」；`last_activity` branch 2026-11-08 15:32:27，`stale_days=0`
- 复核：`git -C <对象目录> status --porcelain`；`git -C <对象目录> rev-parse HEAD`（应等于 master tip）

**#3.4 detached 空壳（0.4 正式轮报告提交）**

- 判据：E2
- 对象：`C:/Users/nixgn/.local/share/opencode/worktree/338194/misty-cactus` @ `5b25120`，会话「把 and-worktree-audit 改成认读」
- 字段投影：`detached=true`、`dirty=false`、`ahead_master=0 / behind 90`；HEAD 主题「docs(audit): worktree 在途盘点正式轮（0.4 判据，零在途 / 81 处 mismatch 定谳 / 待人工确认 0）」；`last_activity` session 2026-11-07 17:30:48，`stale_days=0`
- 复核：`git -C <对象目录> status --porcelain`；`git -C D:/code/andops merge-base --is-ancestor 5b25120 master && echo reachable`

**#4.1–#4.10 幽灵注册记录（E3，双孤儿）**

- 判据：E3 表差集——`worktree` 表有、`git worktree` 无（`orphan_records`）；反向差集 `unregistered_worktrees=[]`（`worktree_source=db`，可信）
- 对象（10 条，strategy 均为 git，全部带游离会话共 11 条；括号内为关联游离会话标题与最后空闲）：
  1. `.../338194/add-async-test-verbs`（Deploy 异步方案探讨，2026-11-08 03:41:47）
  2. `.../338194/add-capability-unit-selection`（执行 and-feature-admit 工作流，2026-11-06 18:49:47）
  3. `.../338194/add-runner-go-image`（and-machine-manage 修复任务，2026-11-06 18:23:47；用 and-env-ready 检查 192.168.31.115，2026-11-06 18:33:21）
  4. `.../338194/add-worktree-audit-skill`（andops 未完成会话分析，2026-11-06 21:44:15）
  5. `.../338194/allow-verification-mutations`（API密钥管理页面：sk记录与复制，2026-11-08 03:20:48）
  6. `.../338194/audit-qualify-admit-materials`（qualify 缺测试计划校验，2026-11-06 18:03:52）
  7. `.../338194/crisp-eagle`（Human-readable and-worktree-audit reports，2026-11-08 04:22:44）
  8. `.../338194/fix-anchor-line-pairing`（andops runner-go 供给链缺失，2026-11-06 18:32:46）
  9. `.../338194/kind-lagoon`（部署是否应清空存量数据，2026-11-07 19:24:52）
  10. `.../338194/misty-mountain`（Dashboard naming and data display in 101/105，2026-11-08 02:39:17）
- 处置对账语义（空壳 / 被引用 / 非空）指针：`skills/and-env-tidy/references/governance-standards.md`（[禁止] 本报告复述）
- 复核：`opencode db "select project_id, directory, strategy from worktree where project_id = '3381949a6a784e6d7ad92b28025c45963eec03d0'" --format json` 对照 `git -C D:/code/andops worktree list --porcelain`

**#5.1–#5.3 纯游离会话（无注册记录、无 git 现场）**

- 判据：inventory `sessions[].category=orphan` 且目录不在 `orphan_records`（会话治理对象，非 E 编号判据）
- 对象：
  1. `.../338194/brave-panda`——「nginx 1.28.3 代理 mynewapi 域名」，idle 2026-11-07 20:14:40
  2. `.../338194/fix-deploy-wait-predicate`——「盲区总账清单解读」，idle 2026-11-07 21:56:37
  3. `.../338194/glowing-rocket`——「Buildkit Grafana 面板数据为空」，idle 2026-11-08 02:24:10
- 复核：`opencode db "select id, directory, title, time_idle from session_v2 where project_id = '3381949a6a784e6d7ad92b28025c45963eec03d0'" --format json`

### 待人工确认

| # | 对象 | 存疑点（脚本 reason 原文） | 双方证据 | 建议问法 |
|---|------|--------------------------|---------|---------|
| #6 | master 入口 2 处未提交修改 | mirror `not-mirror`：「内容指纹不等（真实修改）」×2 | 一方：内容为命令描述文案同步，与随包 skill 现行 frontmatter 一致（audit 双层看板表述、admit 迭代三件套表述），无关联 change，ahead 0；另一方：属入口侧未提交状态，机器不应代为决定提交 | 「入口这 2 处命令描述同步要不要现在提交固化？」

### 口径与记因

- 取数原值：`project_id_source=resolved`（Q1 按 `project.worktree` 精确匹配）；`session_source=db`；`worktree_source=db`；`changes_source=cli`（master 侧活跃 change 0，全部已归档）；`source_reasons={}`（无回退）；`db_probe={opencode_version: 1.19.5, tables: [project, session_v2, worktree], queries: 3 条全部 ok（639/801/635 ms）}`
- 入口记因：Step 0 发现会话处于游离态 worktree（detached @ master tip 同点），按 skill 停止纪律本应停止；经用户裁决 `session_move` 迁入 master worktree 后执行，入口检查复跑通过
- L2 覆盖记因：master 入口自身为 dirty 现场，mirror check 照跑（`--dir` 与 `--master-dir` 同目录），verdict `not-mirror` 机械成立；reconcile 对两 feature 现场携带的全部 9 个 change 执行，9/9 `reconciled`
- L2.5 口径注记：§3.1 信号 3 的「非 L2.5 残影类」按广义执行——冲突标记 / 过期副本 / 死路径残影三类（§5.3 定谳类）均不构成「未提交真实工作」，仅真未知构成；依据 = §5.3「残影 / 过期副本类」并提 + §5.3 锚点「add-host-clean-skill 卡死合并……经分类即定谳可安全废弃」。0.3 口径历史轮曾将 #2 两现场按 §四冲突条款入待人工确认，0.4 起新增 L2.5 层后锚点明确此两例分类即定谳，本轮不再上送
- 时间戳口径：游离会话 idle 为毫秒原值，报告内换算为 +08:00 本地时刻；`last_activity` / `stale_days` 全部取 inventory 原值
- 只读边界：未执行 `git fetch`，origin 对比基于本地远端跟踪引用；全程对被盘对象零写操作
- 关联伪影记因：master 侧 0 活跃 change → `change_to_branch` 为空、`orphans.branches` 2 条为关联伪影（两分支实际均有现场承载），不作 E 判据
- 历史轮对照：`dev-notes/analysis/20261107-worktree-audit-twoface-rerun.md` 等 11-07 三轮 + `20261106-worktree-audit-full-run.md`（0.3 口径首轮）；E3 幽灵记录 11-06 为 12 条 → 11-08 治理报告 `20261108-151952` purge ×2 后余 10 条
- 工具指纹：`skills/_shared/worktree_inventory.py` / `worktree_archive_reconcile.py` / `worktree_mirror_check.py`（master 入口版，git 全程 `-C` 显式锁定）

## 版本记录

- 2026-11-08：0.6 口径首轮（双层看板主表 1 行 + 附表零行；E 对账 19 条 = E2×4 + E3×10 + E4×2 + 纯游离会话×3；L2.5 定谳覆盖历史轮待确认①②；待人工确认 1 条为入口 2 处文案处置）

**最后更新**：2026-11-08
**版本**：1.0
**依据**：`skills/and-worktree-audit/references/audit-standards.md` v0.6（§3.2 双层看板 / §四 E 判据 / §5.3 预消化 / §七两面口径 / §八提交义务）
