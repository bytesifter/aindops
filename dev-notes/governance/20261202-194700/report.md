# 受控废弃报告 20261202-194700

- 时间：2026-12-02 19:47（总览先落盘）；结果节补落 2026-12-02 20:05
- 应用：aindops
- 执行入口：M（`D:/code/andops`，master worktree，checkout 在 `master`）
- entry_fingerprint：branch `master` / worktree `D:/code/andops` / host `LAPTOP-54A5IK37` / session `session-8b1682ee-bf38-401b-b08d-74156771a481`（宿主会话映射 `N/A（dsh 不支持 会话映射）`）
- 候选来源：`dev-notes/governance/20261202-190900/report.md`（最近一份 `aind-env-tidy` 治理报告，目录名排序最新、头部「worktree 环境治理报告」标识命中）；辅以 `aind-feature-admit` 收口报告未收敛项（`dev-notes/governance/20261201-145127/report.md` rl-tref、`dev-notes/governance/20261129-234032/report.md` mref-*）——报告 = 菜单，非通行证，删除决策经本轮逐对象复验 + 人工授权
- 操作档（profile）：apply
- 会话闲置阈值：2 天（`.dsh/aindops.yaml` `skills.aind-env-tidy.idle_days=2`；删除时刻复验实时 `idle`）
- 受众面：人读面 = 要点/候选/归纳；交接面 = 候选 / 授权 / 复验 / 删除表固定列；机器读面 = 无

## 要点

- 本轮已删：本地 3 单元（树 + 分支）；目标机旧根 9 树 + 7 条 bare ref；已归档会话 19 条实删（dry_run 预览后经宿主工具执行）。**内容零不可控损失**：唯一永久损失 = C2 组显式授权的 12 件不可还原证据件（junit.xml / summary.json / suites.log，时间戳性产物，丢失清单已呈现并经人确认）；其余实件均 blob-reachable 可由 git 还原。
- 保留：目标机 3 条孤儿 ref（`feature/converge-article-docs` `70d673a8`、`feature/norm-gate-hygiene` `026d9fd2`、`feature/relocate-workbench-norm` `92b1e5b4`——均 baseline-stale：已并入现行 master，但旧根 bare master `1c31ea876` 陈旧且基线树 6506 件脏禁碰）；4 条会话（宿主拒 `session-live`：内存驻留，已复查 1 轮）；2 条会话未过闲置门（tidy 报告已排除）。
- 远端：无需远端删除——候选 ref 均无 gitee 远端同名分支（bare 的 upstream 为本地 remote-tracking ref）；远端单独确认步骤空转。
- 需要你处理：3 条目标机孤儿 ref 待基线解堵后删（承接 D-47 双根收敛 / F-187 点位修复）；4 条 `session-live` 会话待宿主卸载后复删。

## 候选清单

| 对象 | 类型 | 主要内容 | 丢失清单 | 是否已被取代 |
|---|---|---|---|---|
| U-L1 `.agents/worktrees/converge-article-docs` + `feature/converge-article-docs` | local-worktree+branch | 2026.11.29 文章收敛迭代，携带 4 个 complete change；tip `3702714a03ea925c7ac88e133cd0de01b2243fb1`，ahead_master=0 | 无（仅白名单忽略物 `__pycache__` ×2） | 是（内容已并入 master，change 已归档） |
| U-L2 `.agents/worktrees/inflight-ledger-closeout` + `feature/inflight-ledger-closeout` | local-worktree+branch | 2026.11.29 在途台账收口迭代，携带 3 个 complete change；tip `d2798b712ed0bc4541ba24d86a776a1aac7953da`，ahead_master=0 | 无（仅白名单忽略物 ×8） | 是 |
| U-L3 `.agents/worktrees/norm-gate-hygiene` + `feature/norm-gate-hygiene` | local-worktree+branch | 2026.11.29 规范门禁卫生迭代，携带 4 个 complete change；tip `75abc067fe46d3bfe2e4a0db974d63577f7a11a7`，ahead_master=0 | 无（仅白名单忽略物 ×5） | 是 |
| U-T1 115:`/root/.andops/worktrees/andops/feature/converge-article-docs` + bare ref | target-worktree+ref | 同 U-L1 迭代目标机树；tip `70d673a88da1a0a7de4dda783b607f355b01afd2`；plain 干净 | 无；ref 预期 `baseline-stale` | 是 |
| U-T2 115:`…/feature/inflight-ledger-closeout` + bare ref | target-worktree+ref | 同 U-L2 迭代目标机树；tip `48b90208a2af806560a1d802fd92c766c73c39cf`；plain 干净 | 无；ref 带 upstream（= tip）可 `-d` | 是 |
| U-T3 115:`…/feature/norm-gate-hygiene` + bare ref | target-worktree+ref | 同 U-L3 迭代目标机树；tip `026d9fd2ebb64b61a2d79b2b6cbcacec8c3d52f0`；plain 干净 | 无；ref 预期 `baseline-stale` | 是 |
| U-T4 115:`…/feature/add-async-test-verbs` + bare ref | target-worktree+ref | 2026.11.07 异步测试动词迭代目标机树；tip `6b293482de6b3af8fa8547cf69e477cc5dd8963d` | 实件 25：19 可还原，**6 件不可还原**（runs `20261108-*` junit.xml ×2 / summary.json ×3 / shell-syntax.json） | 是（11-08 已合并） |
| U-T5 115:`…/feature/add-worktree-audit-skill` + bare ref | target-worktree+ref | 2026.11.06 盘点 skill 迭代目标机树；tip `08c05f6980608a1e09cf739e38f9c1b463efaf91` | 实件 19：18 可还原，**1 件不可还原**（`20261106-212730` systest `suites.log`） | 是 |
| U-T6 115:`…/feature/allow-verification-mutations` + bare ref | target-worktree+ref | 2026.11.08 验证可变动作迭代目标机树；tip `c5fcf00384653f4cf9e32193adf0a94509b41a5a` | 实件 4（3 未跟踪 + 1 可还原忽略件）全部 blob-reachable → 通道 2 | 是 |
| U-T7 115:`…/feature/fix-deploy-wait-predicate` + bare ref | target-worktree+ref | 2026.11.07 部署等待谓词迭代目标机树；tip `9e95e46942e1df9732a30cd12b77382e6a1fe9d5` | 实件 17 全部可还原 → 通道 2 | 是 |
| U-T8 115:`…/feature/rebind-andops-machine-115` + bare ref | target-worktree+ref | 2026.11.06 机器重绑迭代目标机树；tip `62eff6e5fdbf4ffe92a589ccdcfdadaaeef4d686` | 实件 22（9 修改 + 13 未跟踪）：18 可还原，**4 件不可还原**（4 个 runs 的 `suites.log`） | 是 |
| U-T9 115:`…/feature/recast-worktree-audit-report-for-human-reading` + bare ref | target-worktree+ref | 2026.11.07 盘点报告人读化迭代目标机树；tip `b2128a99bffb14702ab9df0c749a8d8c93bf35da` | 实件 12：11 可还原，**1 件不可还原**（`20261107-185800` `suites.log`） | 是 |
| REF-X0 115 bare `feature/relocate-workbench-norm`（无树承载，尖端 `92b1e5b4e512cfd4e6e3f8be245c11074987aae2`） | target-branch ref | 12-01 迭代目标机孤儿 ref（145127 记 kept blocked-env） | ref 本体（已并入 master，内容无损失） | 是；baseline-stale → 本轮不供授权、保留 |
| SES-BATCH 23 条已归档会话 | session | 10 存量 + 15 本轮 tidy 新归档的 master 会话；代码工作均已入 git（master 会话工作面 = master 提交） | 会话对话记录（删除不可逆；约 40MB） | 是（对应工作均已收口入库） |

- 排除项：`b04e8bb3-43cb-43f6-b38d-354b0eb84901`（idle 1.41d）与 `eab1b71a-8e3a-457f-838c-bd380596ec36`（idle 1.17d）未过闲置复核门（① 入批门）→ 不入批；执行线（旧根 bare）的部署基准 `master` 与基线树 `~/.andops/worktrees/andops/master`（6506 件脏）[禁止] 触碰，本轮实删后复核未触碰；执行入口不在候选面（F-86）。
- 白名单目录取证（判据① 例外，两档探针全过）：23 个目录（`.pytest_cache/` 内部件 / `__pycache__/` / `cli/node_modules/`）`check_ignore=OK`、tracked=0，文件数 1–248/目录，exempt 文件不计丢失清单。

## 逐个归纳（主要内容 + 丢失清单 + 是否已被取代）

- **通道判定方法**：目标机 6 旧树实件逐件 `git hash-object` → blob 与本地现行 master `rev-list --objects --exclude=refs/stash --all` 可达集（34,376 对象）比对（blob-reachable）；白名单族目录按判据① 例外免逐件证据（两档探针 + tracked=0 断言）。取证 TSV 133 件文件级条目 + 23 白名单目录条目。
- **U-L1 / U-L2 / U-L3（本地 3 单元）**：迭代内容已全部并入 master（`ahead_master=0`、`merge-base --is-ancestor` rc=0），4+3+4 个 change 全部 complete 且已归档；工作区零实件（plain porcelain 空），忽略物全为白名单族 → 删除无任何内容损失。删除后本地 feature 面清零（终态复核：`for-each-ref refs/heads/feature` 空、worktree 仅 master）。
- **U-T1 / U-T2 / U-T3（目标机 11-29 三树）**：树 plain 干净、忽略物仅 `skills/_shared/__pycache__/`（白名单）→ 树可无损删；tip 均已并入现行 master。ref 差异：U-T2 带 upstream（`origin/feature/inflight-ledger-closeout` = tip `48b90208`）→ `-d` 按 upstream 判通过；U-T1 / U-T3 无 upstream → 判据回退 bare HEAD（`1c31ea876` 陈旧）→ 预期并实测假拒 → ref 保留（orphan-after-removal）。
- **U-T6 / U-T7（通道 2）**：实件 4 / 17 全部 blob-reachable（证据件内容已随合并入库，同 blob 可达）→ `git clean -fd -- <逐件路径>` 白名单清理后 plain remove，零损失。
- **U-T4 / U-T5 / U-T8 / U-T9（通道 3，C2 授权）**：实件中各有不可还原件（时间戳性产物，blob 不在任何可达集）共 12 件：U-T4 6 件（runs `20261108-112221` junit ×2 + summary ×3、runs `20261108-112534` shell-syntax.json）、U-T5 1 件（`20261106-212730` suites.log）、U-T8 4 件（4 个 runs 的 suites.log）、U-T9 1 件（`20261107-185800` suites.log）。丢失清单已呈现，人显式授权通道 3 强删（path=authorized）；其余实件均可还原。净损失 = 12 件。
- **SES-BATCH（会话批）**：23 条均 master 会话（工作面 = master 提交，已入 git）、`archivedSessionIds` 命中、删除时刻实时 idle 2.43–5.88d 全过线；`dry_run` 预览五段计划一致（session-directory / projection-cache would-remove、workspace-accounting would-detach、archive-registration would-unarchive、pin none）。

## 人挑选 / 授权

| 对象 | 授权人 | 理由 | 档位 |
|---|---|---|---|
| U-L1 / U-L2 / U-L3（本地 3 单元） | 人（会话内多选授权，2026-12-02 19:38） | 已合并载体残留清场；内容可还原（仅白名单忽略物），零内容损失 | 乙 |
| U-T1 / U-T2 / U-T3（目标机 11-29 三单元） | 人（同上） | 同上；converge / norm-gate ref 预期基线假拒自动保留 | 乙 |
| U-T6 / U-T7（目标机全可还原 2 单元） | 人（同上） | 通道 2：实件全部 blob-reachable，白名单清理后删 | 乙 |
| U-T4 / U-T5 / U-T8 / U-T9（目标机含不可还原件 4 单元） | 人（同上，显式勾选 C2） | 通道 3（F-38 处置形态，path=authorized）：丢失清单 12 件不可还原证据件已呈现并经人确认 | 甲档形态（已合并载体 + 逐对象授权） |
| SES-BATCH 23 条已归档会话 | 人（同上，显式勾选 D） | 批清单 + 一次授权；dry_run 预览后实删；2 条未过闲置门已排除 | 乙档形态 |
| REF-X0（relocate-workbench-norm 孤儿 ref） | —（未供授权） | baseline-stale，基线解堵后下轮处置 | 保留 |

## 逐对象复验

| 对象 | 复验结果 | 结果 | 备注 |
|---|---|---|---|
| U-L1 | 分支在 ✓ tip 一致 ✓ ancestor rc=0 ✓ 树 plain 空 ✓ 白名单 2 目录探针过 ✓ | 一致 | 删前实测 `3702714a` |
| U-L2 | 同上（白名单 8 目录） | 一致 | `d2798b71` |
| U-L3 | 同上（白名单 5 目录） | 一致 | `75abc067` |
| U-T1 | bare ref/tip 一致 ✓ 树 plain 0 ✓ | 一致 | `70d673a8` |
| U-T2 | 同上 + upstream=tip | 一致 | `48b90208` |
| U-T3 | 同上 | 一致 | `026d9fd2` |
| U-T6 | bare ref/tip 一致 ✓ 实件 4 全可还原 | 一致 | `c5fcf003` |
| U-T7 | 同上，实件 17 全可还原 | 一致 | `9e95e469` |
| U-T4 | 同上，实件 25（19 + 6 不可还原） | 一致 | `6b293482` |
| U-T5 | 同上，实件 19（18 + 1） | 一致 | `08c05f69` |
| U-T8 | 同上，实件 22（18 + 4） | 一致 | `62eff6e5` |
| U-T9 | 同上，实件 12（11 + 1） | 一致 | `b2128a99` |
| SES ×23 | 归档态 ✓（`archivedSessionIds` 命中）+ 实时 idle 2.43–5.88d ≥ 2 ✓ + dry_run 预览一致 | 一致（19）/ 删除时宿主拒（4） | 4 条 `session-live` 见「异常」 |

## 删除结果

| 对象 | 复验结果 | 结果 | 备注 |
|---|---|---|---|
| U-L1 | 一致 | 已删（树 `worktree remove` plain + 分支 `--unset-upstream` 后 `-d`） | path=whitelist-exception；proof=白名单两档探针；终态：注册无 / 目录无 / 分支无（tip `3702714a` 留痕） |
| U-L2 | 一致 | 已删（同序列） | 同上（tip `d2798b71`） |
| U-L3 | 一致 | 已删（同序列） | 同上（tip `75abc067`） |
| U-T1 | 一致 | 部分已删：树已删（plain）/ ref 保留 | ref `-d` 拒（not fully merged）→ 归因 `baseline-stale`（本地 ancestor 对现行 master 成立）；orphan-after-removal（tip `70d673a8` 留痕） |
| U-T2 | 一致 | 已删（树 plain + ref `-d` 经 upstream 判过） | 终态 0/0（tip `48b90208` 留痕） |
| U-T3 | 一致 | 部分已删：树已删 / ref 保留 | 同 U-T1（tip `026d9fd2` 留痕） |
| U-T6 | 一致 | 已删（`clean -fd` 4 件 → 树 plain remove → ref `-d`） | path=clean；proof=blob-reachable ×4；终态 0/0（`c5fcf003`） |
| U-T7 | 一致 | 已删（`clean -fd` 17 件 → plain remove → `-d`） | path=clean；proof=blob-reachable ×17；终态 0/0（`9e95e469`） |
| U-T4 | 一致 | 已删（授权强删：`--force`） | path=authorized；损失 = 6 件不可还原件 + 白名单忽略物（已授权）；ref `-d` 过（bare master 祖先）；终态 0/0（`6b293482`） |
| U-T5 | 一致 | 已删（授权强删） | path=authorized；损失 1 件；终态 0/0（`08c05f69`） |
| U-T8 | 一致 | 已删（授权强删） | path=authorized；损失 4 件；终态 0/0（`62eff6e5`） |
| U-T9 | 一致 | 已删（授权强删） | path=authorized；损失 1 件；终态 0/0（`b2128a99`） |
| SES 19 条 | 过闸 + 预览一致 | 已删 | 四态=已回收；逐条五段（目录 / 投影 / workspace detach / 归档注销 / pin none）；合计释放约 31MB |
| SES 4 条（`1822abc1` / `3b3f8ecc` / `5e2683e8` / `c2f90f34`） | 过闸 + 预览被拒 | 保留 | `blocked-host`（`session-live`：宿主内存驻留，等卸载后复删）；**已复查 1 轮** |
| SES 2 条（`b04e8bb3` / `eab1b71a`） | 闲置门未过（1.41d / 1.17d） | 保留 | 不入批（② 删除时刻复验判据），交人判 |
| REF-X0 | 未授权 | 保留 | baseline-stale，下轮候选 |

- 终态复核（删除后）：本地 `worktree list` 仅 master、`refs/heads/feature` 空；目标机旧根 `worktree list` 仅 bare + 基线 master 树、`~/.andops/worktrees/andops/feature/` 空、bare 剩 `master` + 3 条孤儿 ref（U-T1 / U-T3 / REF-X0）。

## 异常

| 停止点 | 原因 |
|---|---|
| C2 组执行顺序偏差 | 预设「先白名单清理可还原件再强删」因脚本取证键错位未执行，`--force` 直删整树；净损失仍 = 已呈报 12 件（其余实件 blob-reachable 可由 git 还原），授权面未超范围；流程偏差留痕 |
| C1 组首轮未执行 | 同一取证键错位致清理路径表为空 → 树删除被 git 拒（含未跟踪件）、ref `-d` 被拒（checkout 占用）→ 修正取证后重跑，clean → plain remove → `-d` 全过 |
| 4 条会话删除被拒 | 宿主拒 `session-live`（仍加载在宿主内存中）→ `blocked-host` 保留，已复查 1 轮，下轮复删 |
| 目标机基线陈旧 | 旧根 bare master `1c31ea876`（11-28）落后现行 master，基线树 6506 件脏且属部署基准（禁碰）→ 2 条无 upstream 的 ref 假拒保留；基线收敛归 D-47 / F-187 修复线 |
| F-187 点位错位补偿 | 治理报告目标机分支面记「未观测」；本轮 discard 侧逐对象复验以 ssh git 实读取数（树注册 / ref / tip 逐条实测），未以报告 0 行当空集 |
| 悬空检出记录 | `session-10cef650` 删除时提示检出 `rebind-machine-115-entry-address`（磁盘路径已不存在）——宿主侧悬空记录，如实记录 |
