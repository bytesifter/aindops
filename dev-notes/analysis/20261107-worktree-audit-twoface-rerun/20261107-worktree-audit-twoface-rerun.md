# and-worktree-audit 盘点报告：20261107 二跑（0.5 两面口径）

- 盘点时刻：2026-11-07 20:08 +08:00
- master tip：`e119a7e`（盘点期间未移动）
- 执行入口：`D:/code/andops`，checkout 在 master
- 数据面：git 现场 6 个、feature 分支 2 条；OpenCode 会话面与已存 worktree 记录面不可得，按契约 skip 语义记因（见「口径与记因」）

---

## 结论页

**头条**：1 个在途，已完成待落地 0 / 实施中 1 / 探讨中 0｜残留 3 条｜待人工确认 1 条｜tip `e119a7e`

**只读声明**：本轮对被盘对象零写操作，报告落盘与提交属本 skill 产物必达。

**动词要点**

在途：

- 推进 windows-nginx-frontdoor，进度 26/26，实施中，载体为 detached 现场且未固化分支，#2

残留：

- 可弃 add-host-clean-skill 现场，5 个 change 已被 master 归档核销，卡死合并内容定谳为冲突标记与过期副本，#4
- 可弃 quiet-knight 现场，4 个 change 已被 master 归档核销，61 处未提交内容定谳为过期副本与死路径残影，#5
- 需固化 change-dev、misty-cactus 共 2 个现场，master 可达提交上的干净 detached 检出，无独有内容，#6

待确认：

- 待确认 brave-panda 载体形态归类，载体三分判据机械字段全部不命中，#3

**残留清单**

| # | 对象 | 它是什么 | 处置 | 交谁 |
|---|------|----------|------|------|
| #4 | add-host-clean-skill 现场 | 分支已整体并入 master 的卡死合并现场，5 个 change 全部归档核销，未提交内容为 11-01 旧 master 侧的合并暂存与冲突文件 | 可弃 | 人工点头 → and-feature-discard / and-env-tidy |
| #5 | quiet-knight 现场 | 已并入 master 的滞后工作区现场，4 个 change 全部归档核销，未提交内容为被归档 change 取代的旧工作副本与 skill 改名残影，距上次活动 18 天 | 可弃 | 人工点头 → and-feature-discard / and-env-tidy |
| #6 | change-dev、misty-cactus 共 2 个 | master 可达提交上的干净 detached 检出，无领先提交无未提交内容，其提交主题均已在 master 历史 | 需固化 | and-feature-qualify 或 and-env-tidy |

---

## 证据附录

### 逐对象判定

**#2 windows-nginx-frontdoor 在途行**（判据：§3.1 在途 = 未完成 × 活跃；§3.3 双轴；载体 detached 现场承载）

- 字段投影：载体 brave-panda，detached HEAD `2ea6822`，ahead_master=0 / behind_master=10，HEAD 为 master 祖先；dirty=true，in_merge=false；勾选比分 26/26 complete，进度来源=worktree 现场副本 openspec cli；reconcile verdict=not-reconciled（master 归档无同名归档，worktree 侧信号成立）；mirror verdict=not-mirror，5 处 master 无此 blob 全为新增内容；last_activity=2026-11-07 17:55 source=branch，stale_days=0；会话亲缘=不可得（会话面缺失）；全仓提交历史 grep frontdoor / nginx 为空，master 领先 10 提交主题均为治理、审计、收口证据类，无取代提交；proposal Why 自述现行宿主 portproxy 致 Host 不改写全部 404，需 nginx 七层前门
- 双轴：值得=是（目标仍成立且无取代证据）；可以=是（in_merge=false、reconcile 未作废、mirror not-mirror 非滞后副本）
- 判定：未收口 × 活跃 → 在途，实施中组；建议下一步=推进，交接 and-feature-qualify 固化为分支后复验收口
- 复核：`git -C C:/Users/nixgn/.local/share/opencode/worktree/338194/brave-panda status --porcelain`；`git -C D:/code/andops log --oneline --all -i --grep frontdoor --grep nginx`；`python .opencode/skills/_shared/worktree_archive_reconcile.py --master-dir D:/code/andops --change windows-nginx-frontdoor`；`python .opencode/skills/_shared/worktree_mirror_check.py --dir C:/Users/nixgn/.local/share/opencode/worktree/338194/brave-panda --master-dir D:/code/andops`；proposal 见 `brave-panda:openspec/changes/windows-nginx-frontdoor/proposal.md`

**#3 待确认：brave-panda 载体形态归类**（判据：§3.2 载体三分 + 存疑纪律）

- 存疑点：载体三分判据机械字段全部不命中，属判据覆盖缺口，非脚本报错
- 双方证据：非 A——`change_to_branch.branch` 为空（无关联分支）；非 B——`feature_branches` 无对应分支；非 C——现场 `changes_tasks` 命中 windows-nginx-frontdoor 26/26（C 要求无现场携带）
- 建议问法：detached 现场承载的 change 在载体三分里应记哪一类，下一版判据是否为其补第四形态？
- 复核：L0 JSON `correlations.change_to_branch`、`correlations.branch_to_worktree`、`git_worktrees[brave-panda].changes_tasks`

**#4 add-host-clean-skill 现场 E4**（判据：§四 E4 第二臂；§5.3 分类；锚点 audit-standards §5.3 add-host-clean-skill 卡死合并）

- 字段投影：分支 feature/add-host-clean-skill，merged_to_master=true，ahead_master=0 / behind_master=225，ahead_origin=0（已推送）；dirty=true，in_merge=true，MERGE_HEAD=`809cce97`（2026-11-01 旧 master tip 的收口证据提交）；reconcile 5/5 reconciled——add-host-clean-file-sweep 28/28、add-host-govern-skill 38/38、add-owner-gate-for-environment-destructive-ops 13/13、rekey-test-evidence-and-retire-tier 20/20、tune-host-govern-thresholds 20/20，均为归档全勾、worktree 侧未完成信号作废为滞后副本；mirror verdict=not-mirror，107 dirty 中 87 处等于 master blob、20 处不等，其中 9 处为 UU 冲突文件、11 处为 MERGE_HEAD 侧旧 master 内容暂存；last_activity=2026-11-01 16:57 source=branch，stale_days=6
- L2.5 分类：9 处冲突标记（in_merge=true 机械命中）+ 11 处过期副本（内容可追至 master 历史可达 blob），无真未知
- 判定：E4 命中（现场 change 全部经 L2 核销为归档已完成）× L2.5 定谳 → 可弃；分支内容已整体在 master，卡死合并目标为旧 master tip，无独有价值
- 复核：`git -C C:/Users/nixgn/.local/share/opencode/worktree/338194/add-host-clean-skill status --porcelain`；`git -C C:/Users/nixgn/.local/share/opencode/worktree/338194/add-host-clean-skill rev-parse -q --verify MERGE_HEAD`；`python .opencode/skills/_shared/worktree_archive_reconcile.py --master-dir D:/code/andops --change add-host-clean-file-sweep --change add-host-govern-skill --change add-owner-gate-for-environment-destructive-ops --change rekey-test-evidence-and-retire-tier --change tune-host-govern-thresholds`；`python .opencode/skills/_shared/worktree_mirror_check.py --dir C:/Users/nixgn/.local/share/opencode/worktree/338194/add-host-clean-skill --master-dir D:/code/andops`

**#5 quiet-knight 现场 E4**（判据：§四 E4；§5.3 分类；锚点 audit-standards §四 upgrade-buildkit 0/23 vs 归档 23/23）

- 字段投影：分支 feature/extract-verification-pipeline-contract，merged_to_master=true，ahead_master=0 / behind_master=434，ahead_origin=0；dirty=true，in_merge=false；reconcile 4/4 reconciled——extract-verification-pipeline-contract 21/21、fix-qualify-completeness-gate-determinacy 13/13、recast-and-machine-into-ai-native-capability 32/32、upgrade-buildkit-and-realign-gc-policy 归档 23/23 对 worktree 0/23；mirror verdict=not-mirror，66 dirty 中 61 处不等，构成=45 处 worktree 侧删除且 master 侧存在 + 12 处内容指纹不等 + 4 处 master 无此 blob；last_activity=2026-10-19 23:42 source=branch，stale_days=18
- L2.5 分类：45 处删除与 12 处修改为过期副本（内容可追至已归档 change——recast 与 extract-verification-pipeline 系均 reconciled；and-machine-manage 在 master 现行存在）；4 处 master 无此 blob 为死路径残影——master 路径存在性断言：`and-design-system-audit/references/audit-criteria.md` 不存在且 `and-design-audit` 存在、`and-openspec-upstream-audit` 不存在且 `and-upstream-audit` 存在、`and-implementation-audit/references/audit-criteria.md` 不存在，与 audit-standards §5.3 锚点同型；无真未知
- 判定：E4 命中 × L2.5 定谳 → 可弃；未完成信号全部作废，无真未知残留
- 复核：`python .opencode/skills/_shared/worktree_archive_reconcile.py --master-dir D:/code/andops --change extract-verification-pipeline-contract --change fix-qualify-completeness-gate-determinacy --change recast-and-machine-into-ai-native-capability --change upgrade-buildkit-and-realign-gc-policy`；`python .opencode/skills/_shared/worktree_mirror_check.py --dir C:/Users/nixgn/.local/share/opencode/worktree/338194/quiet-knight --master-dir D:/code/andops`；`git -C D:/code/andops log --oneline -1 5b25120`

**#6 change-dev、misty-cactus E2**（判据：§四 E2；同质折叠，判据与去向全同）

- 字段投影：两现场均 detached、dirty=false、in_merge=false、ahead_master=0（HEAD 为 master 祖先）、无 changes_tasks、无关联分支；change-dev HEAD=`f36a04c`（chore archive 归档 recast-worktree-audit-into-inflight-discovery 13/13），behind_master=12，last_activity=2026-11-07 12:50 stale_days=0；misty-cactus HEAD=`5b25120`（docs audit 0.4 判据盘点正式轮），behind_master=11，last_activity=2026-11-07 13:22 stale_days=0；两提交主题均在 master 历史可见
- 判定：detached × master 可达 × 干净 → E2 命中 → 需固化
- 复核：`git -C C:/Users/nixgn/.local/share/opencode/worktree/338194/change-dev status --porcelain`；`git -C C:/Users/nixgn/.local/share/opencode/worktree/338194/misty-cactus status --porcelain`；`git -C D:/code/andops log --oneline -1 f36a04c`；`git -C D:/code/andops log --oneline -1 5b25120`

### 口径与记因

- **projectID 解析**：opencode 1.19.5 无 `opencode api` 子命令，脚本 API 包装失效（首轮 `project_id_source=api-failed`，错误内容为 CLI 帮助横幅）；经 `opencode serve` 标准 HTTP API `GET /project` 以 canonical 匹配人工解析完整 id `3381949a6a784e6d7ad92b28025c45963eec03d0` 作回退入参，终值 `project_id_source=arg`（契约允许的回退记因）。首轮曾误传路径前缀 `338194`，脚本按契约正确拒绝采用。
- **会话面双失败**：v1 HTTP API `/api/session` 忽略 `project` 过滤参数，全量 1196 条可见会话按 `location.directory` 匹配 andops 与 `worktree/338194` 均为 0 条；CLI `opencode session list --format json` 无输出。若采纳 API 返回将混入他项目会话污染孤儿区，故按契约 skip 语义跳过，`session_source=cli-failed:invalid-json`。影响：会话亲缘列全部不可得、per-site 活跃按契约自动退化为 branch 源（全部现场 `last_activity.source=branch` 有值，活跃判定不受影响）；E3 孤儿会话面本轮不可判。
- **worktree API 缺失**：v1 无 `/api/worktree` 端点（返回 SPA 页面），`worktrees_api` 与 `orphan_records` 为空，OpenCode 已保存 worktree 幽灵记录面本轮不可判。
- **shim 实验**：为补缺失子命令曾以临时 shim 包装 HTTP API 复跑 L0，`project_id_source` 仍为 arg（v1 项目对象字段为 `worktree` 而非契约的 `canonical`），会话面结论同上；未采纳其会话数据；serve 进程已清理，shim 位于临时目录 `C:/Users/nixgn/Downloads/cache/Temp/opencode/oc-api-shim/`。
- **changes 侧**：`changes_source=cli`，master 无活跃 change 属实——`openspec/changes/` 下仅 `archive/`（203 条归档），`changes_registry` 为空，C 形态无对象，B 形态无对象（2 条 feature 分支均已 checkout 到现场）。
- **执行入口自身 dirty**：`?? dev-notes/tmp/`（未跟踪临时脚本与提交信息草稿），属执行入口杂物，非 E 判据对象，未作分类，留人工处理。
- **工具指纹**：python 3.12.10 / git 2.55.0.windows.5 / opencode 1.19.5 / openspec 1.14.3 / audit-standards 0.5 / SKILL 0.3.0。
- **历史轮对照**：今日 `5b25120` 0.4 判据轮（零在途 / 81 处 mismatch 定谳 / 待人工确认 0，报告 `20261107-worktree-audit-full-run.md`）、`cc17ee6` 0.5 两面口径首跑（1 在途 / 残留 14 条 / 待人工确认 0，tip `1cbddba`，报告 `20261107-worktree-audit-twoface-run.md`）；本轮在途对象与首跑一致（windows-nginx-frontdoor），残留计数差异未做归因，对照以两报告原文为准。
- **E3 对账处置语义**：本轮无 E3 对象；处置判据指针 `../and-env-tidy/references/governance-standards.md`，本报告不复述其正文。
- **校准锚点命中记录**：E4 两锚点双双命中现行环境——add-owner-gate 12/13 vs 归档 13/13（add-host-clean-skill 现场）、upgrade-buildkit 0/23 vs 归档 23/23（quiet-knight 现场）。

---

**最后更新**：2026-11-07
**版本**：1.0
**生成**：and-worktree-audit skill 0.3.0 / audit-standards 0.5 正式轮
