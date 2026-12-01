# 集成收口报告 20261201-105130

- 时间：2026-12-01 11:05:00
- 应用：aindops
- 执行入口：D:\code\andops（master worktree，checkout 在 `master`）
- 受众面：人读面 = 要点 + 动作小节 + 节尾说明段；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 集成标准版本：`skills/aind-feature-admit/references/integration-standards.md` 3.3
- entry_fingerprint：branch `master` / gitdir `D:/code/andops` / host `LAPTOP-54A5IK37` / session `session-acb93a96-ec6e-4c66-b71d-4ed8a137f808`（宿主会话映射 `N/A（dsh 不支持 会话映射）`）

## 要点（先看这里）

- 本轮合并 2 个分支（add-skill-invocation-discipline / rename-aindops-surface，3 个 change）；未合并 0 个。
- 归档 3 个 change；T1 结构提交 `84723148` 已推送，收口链另含 3 笔随附提交；master 与 `origin/master` 同步于 `0d141836`。
- 需要你处理 / 异常：rename 分支缺准出报告与一致性核对产物（README 状态行亦陈旧）；核心层快照与技能镜像在合并后重生成（见「异常」）。
- T2 集成验证全层通过（指纹 `e367b903`：unit 828+126、systest 29、e2e 1、static rc=0）；证据 21 件已入库，目标机 T2 树已回收。

## 合并门禁与合并

| 分支 | 迭代 | change | 计划表态 | 三件套（`docs_triad`） | 门禁结果 | 合并结果 | 推送 |
|------|------|--------|---------|----------------------|---------|---------|------|
| feature/add-skill-invocation-discipline | 2026.11.30-add-skill-invocation-discipline | add-skill-invocation-discipline | 全 not_needed（unit / systest / e2e，人判 2026-12-01） | R=ok / D=ok / T=ok / 互引=ok | 过 | 已合并(--no-ff, `2c937b6e`，形态 ok) | 成功（远端分支已删） |
| feature/rename-aindops-surface | 2026.11.30-rename-aindops-surface | rename-aindops-surface / restate-product-definition | unit+needed / systest+needed / e2e+needed | R=ok / D=ok / T=ok / 互引=ok | 过 | 已合并(--no-ff, `d7c7ad4e`，形态 ok) | 成功（远端分支已删） |

- 门禁读面：合并前引擎 `--dir` 显式指向两棵 feature worktree，`--branch` 显式；两棵均 `allowed=true`、`reasons=[]`。
- `task_completeness`（只报数）：add-skill `14/14`；rename 两个 change 各 `21/21`，无未完成任务。
- `iteration_binding`：两棵 `status=ok`；add-skill 携带 1 个 change、rename 携带 2 个 change，均与迭代页脚 `**change 清单**` 双向一致（判据 `norms/flow/AGENTS-openspec.md` §六）。
- `docs_triad`：两棵四字段全 `ok`（判据 `norms/core/AGENTS-docs.md` §1.8）。
- `pure_doc`：两棵 `declared=null`、`review=not_declared` → 未走纯文档豁免（add-skill 改动含 `norms/`，亦不在白名单）。
- `eligibility`：两棵 `eligible`；`stray_files` 两棵 `ok`；无台账写产物冲突。
- `machine_pinning`（advisory）：add-skill 0 条；rename 2 条（`dated=false`，均为 design 中的历史 / 约束事实陈述，非「将来时指令」）→ 不阻断，语义判定 pass。
- `program_surface`：add-skill = `ambiguous`（改动面 = `norms/` 1 件 + `articles/` 2 件 + openspec + dev-notes，零代码）；AI 复核判「措辞级 + 零代码」但仍按 `ambiguous` 照旧全跑 T2；rename = `program`。
- `bootstrap`（rename，gate-changing）：`required=true`，`touched` = `skills/_shared/references/evidence-contract.md` / `skills/_shared/references/gate-rubric.md` / `skills/_shared/worktree_merge_check.py` / `skills/aind-feature-qualify/references/verify-standards.md`。双指纹留痕：分支口径 `14676ae7` / master 口径 `e367b903`（scheme `aeba16f6acd1`）；合并后 master 侧复核 = 引擎自测 `test_worktree_merge_check.py` rc=0 + `check_core_snapshot` 重跑复绿（见「异常」）。
- `t2_short_circuit`：`none`（多分支轮，不可短路）→ T2 三层全跑。
- `triad_fingerprint`：两棵均 `no-baseline`（add-skill 准出报告指纹表未被引擎识别；rename 无准出报告）→ 下表按全量语义复判。
- 合并形态：合并前两棵 `pending`；合并后 `worktree_merge_form.py --before` 均 `ok`（第一父 / 第二父与 merge_sha 见上表）。

## 三件套语义对齐（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.30-add-skill-invocation-discipline | 全覆盖：R-1 → D1/D5/D6 → 静态面判据（`check_norms`）；R-2 → D4 → 文章机械规则；R-3 → 判据摘要 → 检查器结果；R-4 → 机械检查 | 对齐 | 四项需求均有可观察判据；三层 `not_needed`（人判 2026-12-01）与 R 面无冲突，验证义务由静态面 + 内容面审计承接（准出报告已判，准入复核一致） |
| 2026.11.30-rename-aindops-surface | 全覆盖：R-1..R-5 → design D1..D6 → unit / systest / e2e 通过标准（`test-plan.md` §覆盖取舍 逐项映射 R 项到层） | 对齐 | 传 5 项需求均挂到层判据或目标机复跑门槛；R-5「活跃面零旧名」由 checker 套件承接，准入轮以 §7.1 更正补齐（见「异常」与「实施发现」） |

## 变更归档

| change | 合并门禁(计划表态) | 归档结果 | spec 合并 | 随 master 提交入库 |
|--------|------------------|----------|-----------|--------------------|
| add-skill-invocation-discipline | 过(全 not_needed) | 已归档（`2026-12-01-add-skill-invocation-discipline`） | 跳过（项目不设 specs，`--skip-specs`，`AGENTS.md` §六.9） | 是（`84723148`） |
| rename-aindops-surface | 过(三层 needed) | 已归档（`2026-12-01-rename-aindops-surface`） | 同上 | 是（`84723148`） |
| restate-product-definition | 过(三层 needed) | 已归档（`2026-12-01-restate-product-definition`） | 同上 | 是（`84723148`） |

- 归档资格在合并**之后**复判：两棵树枝尖以 `worktree_merge_form.py` 历史形态判定均为已合并（`2c937b6e` / `d7c7ad4e` 的第二父），`openspec archive` 3/3 rc=0，原生 validate 未报阻断。
- 台账关闭归口（非门禁）：按 `承接:` 迭代段反查两本台账，无匹配本轮两迭代的行 → 本步不执行（判据 `aind-feature-admit` 标准 §十.2）。

## master 收口提交与发布

| 目录 | commit message | 推送 | 备注 |
|------|----------------|------|------|
| M | `integrate: skill 调用纪律立法与 AINDops 面全量更名两批 master 收口（3 个 change 归档）` | 成功 | T1 结构提交 `84723148`：3 条归档路径随此入库 |
| M | `docs(openspec): 合并后统一 §7.1 skill 族名为 aind-*（语义冲突解法，经人确认）` | 成功 | `4dc57e82`；唯一一处语义冲突的解法（经人授权），见「异常」 |
| M | `chore(snapshot): 合并后重生成核心层快照（check_core_snapshot 复绿）` | 成功 | `eea42d37`；19 件快照头行重生成 |
| M | `chore(skills): 合并后同步 .dsh 技能镜像（23 件）` | 成功 | `0d141836`；`check_skill_copy_sync` 复绿 |
| M | `docs(admit): 集成收口报告骨架 20261201-105130` | 成功 | T1 报告骨架提交：本报告随此入库，T2 只填空与追加 |
| M | `docs(admit): T2 集成验证证据与报告补全 20261201-105130` | 成功 | T2 证据提交 `5b7528ad`（21 件证据）；件数更正 `004cf440` |

- 收口判定：提交仅限本次运行产物（归档产物 + 语义修正 + 快照 / 镜像重生成 + 报告骨架）；`git push origin master` 与提交解耦，推送前 `origin/master` 落后 3 笔、推送后同步 `0d141836`。
- 收口末态：`master` 与 `origin/master` 同步；T1 记录 `0d141836` 为当时快照，后续 T2 证据与报告提交使 HEAD 推进（以 `git log` 为准）。

## master 集成验证结果

| 项 | 状态 | 结果 |
|----|------|------|
| 部署（`--branch`=master） | 已执行 | `build` 幂等成功（零镜像）；`up` 幂等建 ns `aindops-master`；e2e 自闭环 `recycle` ×2 后 ns 消失 |
| unit | 已执行 | unit/aindops 828/828 pass；unit/cli 126/126 pass（2 skipped）；carrier `shared-runner`；指纹 `e367b903` |
| integration（系统内） | 已执行 | systest/aindops 29/29 pass；静态 `bash -n` rc=0（`evidence/checks/shell-syntax.json`） |
| e2e | 已执行 | 部署域全动词演练 + `entry-contract` 1/1 pass；同步执行（入口禁 `--async`） |

- 集成验证在合并 / 归档 / 收口提交与发布之后执行，三层全跑；失败不阻断收口，仅出报告驱动新迭代。
- T2 命令面：`check --json`（`overall=pass`）→ `down` 不可用（记「竞争环境」）→ unit ×2（`--async` + `wait` + `collect`）→ `build` → `up` → `static` → systest → e2e（同步）。`EV_ROOT` = 本轮档案袋 `evidence/`、`EV_LATEST=.` 全程单一证据根；证据 21 件（`runs` 5 组 12 件）回传入库，目标机副本逐件 blob 相等后清理（副本唯一性成立）。

### T2 豁免（独立人工确认）

| 层 | 理由 | 确认人 | 时间 |
|----|------|--------|------|
| （无） | 未申请跳层；按 `delivery` 全跑 | — | — |

### T2 证据门禁

| checker | 结果 | 备注 |
|---------|------|------|
| `check_issue_ledger.py` | rc=0 | 2026-12-01 11:15；`[issue-ledger] OK` |
| `check_norms.py` | rc=0 | 同刻；`errors=0`、`warnings=11`（全既存） |
| `check_core_snapshot.py` | rc=0 | 同刻；19 件权威对拍（合并后已重生成） |
| `check_stray_files.py` | rc=0 | 同刻；证据先 `git add` 再复跑，0 散落 |
| `check_skill_copy_sync.py` | rc=0 | 同刻；0 处不一致 |

## 生命周期对象清单

> C 表按 `skills/_shared/references/lifecycle-object-contract.md` §二 / §三 / §4.2 取值；`state` 用状态闭集，`next_action` 无后续写 `null`。本轮对象端到端收口于 admit；存量载体另记「异常」。

| object_id | object_type | identity_value | lifetime | owner | stage | state | last_action | next_action | evidence | blocked | skip_reason | skip_authority |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| a-src | source | D:/code/andops/.agents/worktrees/add-skill-invocation-discipline | ephemeral | repo | admit | promoted | promote | null | 并入 `2c937b6e`；工作区随 a-wt 回收 | null | null | null |
| a-commit | commit | 03080e146db2aed347594bafae1b5197c1c154c3 | ephemeral | repo | admit | promoted | promote | null | 合并提交 `2c937b6e` 第二父 | null | null | null |
| a-branch | feature-branch | feature/add-skill-invocation-discipline | ephemeral | repo | admit | reclaimed | reclaim | null | `git branch -d` rc=0（先 `--unset-upstream`）；复验分支不存在 | null | null | null |
| a-remote | remote-ref | origin/feature/add-skill-invocation-discipline | ephemeral | repo | admit | reclaimed | reclaim | null | 尖端 `03080e146db2aed347594bafae1b5197c1c154c3`；远端删除不可回滚，SHA 为唯一还原线索 | null | null | null |
| a-change | active-change | add-skill-invocation-discipline | ephemeral | repo | admit | archived | archive | null | `openspec/changes/archive/2026-12-01-add-skill-invocation-discipline/` | null | null | null |
| a-evidence | test-evidence | dev-notes/feature/2026.11.30-add-skill-invocation-discipline/test-reports/ | durable | repo | admit | kept | collect | null | static `shell-syntax` rc=0；三层按计划 `not_needed`（人判 2026-12-01） | null | null | null |
| a-wt | local-worktree | .agents/worktrees/add-skill-invocation-discipline | ephemeral | repo | admit | reclaimed | reclaim | null | `git worktree remove` rc=0；终态：注册无 / 目录不存在 | null | null | null |
| a-session | session | session-eab1b71a-8e3a-457f-838c-bd380596ec36 | ephemeral | host | admit | archived | archive-session | null | `archivedSessionIds` 命中；检出清理 retained（分支始终保留） | null | null | null |
| r-wt | local-worktree | .agents/worktrees/dsh-b04e8bb3-1166 | ephemeral | repo | admit | reclaimed | reclaim | null | `git worktree remove` rc=0（删除前 `status --porcelain -uall` 为空） | null | null | null |
| r-src | source | 仓库根（rename-aindops-surface 的被测树） | ephemeral | repo | admit | promoted | promote | null | 并入 `d7c7ad4e` | null | null | null |
| r-commit | commit | 426c25d31cd6bfc30b684b5f57006cc737af5df8 | ephemeral | repo | admit | promoted | promote | null | 合并提交 `d7c7ad4e` 第二父 | null | null | null |
| r-branch | feature-branch | feature/rename-aindops-surface | ephemeral | repo | admit | reclaimed | reclaim | null | `git branch -d` rc=0（先 `--unset-upstream`） | null | null | null |
| r-remote | remote-ref | origin/feature/rename-aindops-surface | ephemeral | repo | admit | reclaimed | reclaim | null | 尖端 `426c25d31cd6bfc30b684b5f57006cc737af5df8`；SHA 为唯一还原线索 | null | null | null |
| r-twt | target-worktree | 115:~/.aindops/worktrees/andops/feature/rename-aindops-surface | ephemeral | machine | admit | reclaimed | reclaim | null | 通道 2：21 件 dirty 逐件 `same-path-equal`（清单见附录 A）→ `git clean -fd` / `git restore` → `worktree remove` rc=0；终态复核通过 | null | null | null |
| r-tref | feature-branch | 115:/root/.aindops/repos/andops.git:feature/rename-aindops-surface | ephemeral | machine | admit | reclaimed | reclaim | null | bare `master` 先 `fetch origin master:master` 快进 `60d4c07d`→`84723148`；`branch -d` rc=0（尖端 `838bdfc6`） | null | null | null |
| r-ns | k8s-ns | aindops-feature-rename-aindops-surface | ephemeral | machine | admit | reclaimed | recycle | null | `已回收=1 已不存在=0 不应删=0 删除失败=0`；复核 ns 消失 | null | null | null |
| r-img | image-tag | 无（生产镜像清单为空） | released | machine | admit | not_applicable | recycle | null | 零工作负载项目：`build` 幂等不产镜像，`recycle` 无 tag 候选 | null | null | null |
| r-job | job | andops-unit-* / andops-systest-* / andops-static-* | ephemeral | machine | admit | reclaimed | collect | null | 准出侧逐轮「收证即清」；域随 r-ns 连带 GC | null | null | null |
| r-evidence | test-evidence | dev-notes/feature/2026.11.30-rename-aindops-surface/test-reports/ | durable | repo | admit | kept | collect | null | 四层 `summary.json` `status=pass`；指纹 `14676ae7` | null | null | null |
| r-chg1 | active-change | rename-aindops-surface | ephemeral | repo | admit | archived | archive | null | `openspec/changes/archive/2026-12-01-rename-aindops-surface/` | null | null | null |
| r-chg2 | active-change | restate-product-definition | ephemeral | repo | admit | archived | archive | null | `openspec/changes/archive/2026-12-01-restate-product-definition/` | null | null | null |
| r-session | session | session-b04e8bb3-43cb-43f6-b38d-354b0eb84901 | ephemeral | host | admit | archived | archive-session | null | `archivedSessionIds` 命中；检出清理 retained（分支始终保留） | null | null | null |
| m-head | master-commit | 2c937b6e / d7c7ad4e / 84723148 / 4dc57e82 / eea42d37 / 0d141836 | durable | repo | admit | kept | push-master | null | `origin/master = 0d141836`（与本地一致） | null | null | null |
| m-report | report | dev-notes/governance/20261201-105130/report.md | durable | repo | admit | kept | report | null | 本报告；T2 只追加 | null | null | null |
| t2-wt | target-worktree | 115:/root/.aindops/worktrees/andops/master-t2-20261201-105130 | ephemeral | machine | admit | reclaimed | reclaim | null | 建于 `origin/master`（`25d496c1`）；收证后 `git status -uall` = 0 → `worktree remove` rc=0；终态 `worktree list` 仅 bare | null | null | null |
| t2-ns | k8s-ns | aindops-master | ephemeral | machine | admit | reclaimed | recycle | null | e2e 自闭环 `recycle --env test --branch master` ×2；复核 ns 不存在 | null | null | null |
| t2-job | job | andops-unit-* / andops-static-* / andops-systest-* | ephemeral | machine | admit | reclaimed | collect | null | 4 个句柄逐一 `collect` 后即清（TTL 7200s 兜底） | null | null | null |
| t2-evidence | test-evidence | dev-notes/governance/20261201-105130/evidence/ | durable | repo | admit | kept | collect | null | 21 件（`checks` 1 / `unit` 4 / `systest` 2 / `e2e` 2 / `runs` 5 组 12 件）；逐件与目标机 blob 相等后入库 | null | null | null |
| m-head-final | master-commit | 5b7528ad / 004cf440 / 79b43935 / ebda4f87 | durable | repo | admit | kept | push-master | null | T2 至台账补记的提交链；报告提交后 HEAD 与 `origin/master` 同步（以 `git log` 为准） | null | null | null |

### 附录 A：目标机工作树取证清单（`path | blob | proof`）

| path | blob | proof |
|---|---|---|
| `dev-notes/feature/2026.11.30-rename-aindops-surface/test-reports/latest/checks/shell-syntax.json` | `12458c7bf7a117f8d0f48843ae39f2f0dcb87879` | same-path-equal（master blob 逐字节相同；工件 已修改） |
| `dev-notes/feature/2026.11.30-rename-aindops-surface/test-reports/latest/e2e/report.md` | `b30a798ede27e9e10f4c678fe9da6602025e5e98` | same-path-equal（master blob 逐字节相同；工件 已修改） |
| `dev-notes/feature/2026.11.30-rename-aindops-surface/test-reports/latest/e2e/summary.json` | `cf274bf40140831104e818da139db59f012e7c2f` | same-path-equal（master blob 逐字节相同；工件 已修改） |
| `dev-notes/feature/2026.11.30-rename-aindops-surface/test-reports/latest/systest/aindops/report.md` | `950ee8ea0c2ea42645852bb4ebf6e8811db50007` | same-path-equal（master blob 逐字节相同；工件 已修改） |
| `dev-notes/feature/2026.11.30-rename-aindops-surface/test-reports/latest/systest/aindops/summary.json` | `81d207a8ddbf1ffd976dbda082be42acaba893e8` | same-path-equal（master blob 逐字节相同；工件 已修改） |
| `dev-notes/feature/2026.11.30-rename-aindops-surface/test-reports/latest/unit/aindops/report.md` | `0abdfdc940b11c4b6c7035fffe71dbe524a8e2c1` | same-path-equal（master blob 逐字节相同；工件 已修改） |
| `dev-notes/feature/2026.11.30-rename-aindops-surface/test-reports/latest/unit/aindops/summary.json` | `4324e3eb3baf41547d3ad7e70e33a5c0b74b3c22` | same-path-equal（master blob 逐字节相同；工件 已修改） |
| `dev-notes/feature/2026.11.30-rename-aindops-surface/test-reports/latest/unit/cli/report.md` | `ce49c251b5cf7719cfca953196b9fe4140df3123` | same-path-equal（master blob 逐字节相同；工件 已修改） |
| `dev-notes/feature/2026.11.30-rename-aindops-surface/test-reports/latest/unit/cli/summary.json` | `99d82824e903fc339316ab5ea3397e345d4226a1` | same-path-equal（master blob 逐字节相同；工件 已修改） |
| `dev-notes/feature/2026.11.30-rename-aindops-surface/test-reports/runs/20261201-085720-14676ae/unit/aindops/junit.xml` | `d7f7e2316f4fb86befd6ece6146e5f80f7179e8e` | same-path-equal（master blob 逐字节相同；工件 未跟踪） |
| `dev-notes/feature/2026.11.30-rename-aindops-surface/test-reports/runs/20261201-085720-14676ae/unit/aindops/rc.txt` | `178421975c6f5cf5a63972cb8b02f02f7e1d1c57` | same-path-equal（master blob 逐字节相同；工件 未跟踪） |
| `dev-notes/feature/2026.11.30-rename-aindops-surface/test-reports/runs/20261201-085720-14676ae/unit/aindops/summary.json` | `4324e3eb3baf41547d3ad7e70e33a5c0b74b3c22` | same-path-equal（master blob 逐字节相同；工件 未跟踪） |
| `dev-notes/feature/2026.11.30-rename-aindops-surface/test-reports/runs/20261201-085720-14676ae/unit/cli/junit.xml` | `d6c214bbbba33715ad5eb0431c087f043f9b9023` | same-path-equal（master blob 逐字节相同；工件 未跟踪） |
| `dev-notes/feature/2026.11.30-rename-aindops-surface/test-reports/runs/20261201-085720-14676ae/unit/cli/rc.txt` | `178421975c6f5cf5a63972cb8b02f02f7e1d1c57` | same-path-equal（master blob 逐字节相同；工件 未跟踪） |
| `dev-notes/feature/2026.11.30-rename-aindops-surface/test-reports/runs/20261201-085720-14676ae/unit/cli/summary.json` | `99d82824e903fc339316ab5ea3397e345d4226a1` | same-path-equal（master blob 逐字节相同；工件 未跟踪） |
| `dev-notes/feature/2026.11.30-rename-aindops-surface/test-reports/runs/20261201-085810-14676ae/systest/aindops/rc.txt` | `178421975c6f5cf5a63972cb8b02f02f7e1d1c57` | same-path-equal（master blob 逐字节相同；工件 未跟踪） |
| `dev-notes/feature/2026.11.30-rename-aindops-surface/test-reports/runs/20261201-085810-14676ae/systest/aindops/suites.rc` | `9c47997bded5bc28007c4175af1b0e7396dcda76` | same-path-equal（master blob 逐字节相同；工件 未跟踪） |
| `dev-notes/feature/2026.11.30-rename-aindops-surface/test-reports/runs/20261201-085810-14676ae/systest/aindops/summary.json` | `81d207a8ddbf1ffd976dbda082be42acaba893e8` | same-path-equal（master blob 逐字节相同；工件 未跟踪） |
| `dev-notes/feature/2026.11.30-rename-aindops-surface/test-reports/runs/20261201-090031-14676ae/checks/shell-syntax/shell-syntax.json` | `84567a7880b054d5f0d5e8afedef69ccc898532c` | same-path-equal（master blob 逐字节相同；工件 未跟踪） |
| `dev-notes/feature/2026.11.30-rename-aindops-surface/test-reports/runs/20261201-090031-14676ae/checks/shell-syntax/shell-syntax.rc` | `3a7c69ceec6eb9189653e7ef35485183a0568060` | same-path-equal（master blob 逐字节相同；工件 未跟踪） |
| `dev-notes/feature/2026.11.30-rename-aindops-surface/test-reports/runs/20261201-090031-14676ae/e2e/summary.json` | `cf274bf40140831104e818da139db59f012e7c2f` | same-path-equal（master blob 逐字节相同；工件 未跟踪） |

- 清单 21 件（9 件已修改 + 12 件未跟踪）；逐件 `git hash-object` 与 `master` 同路径 blob 全等 → 通道 2「白名单清理」成立，删除无内容损失。
- 忽略件：`git status --porcelain -uall` 无 `!!` 条目；目标机树内无可另判的忽略面。

## 未合并（原因）

| 分支 | 迭代 | change | 计划表态 | 未合并原因 |
|------|------|--------|----------|-----------|
| （无） | — | — | — | 本轮两棵门禁均过；无被拦对象 |

## 内容面审计

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|------|--------|-----------|------|----------|
| 2026.11.30-add-skill-invocation-discipline | mixed | `aind-norm-audit`（八维度）+ `aind-article-validate`（本地规范口径） | norm：pass（0 阻断 / 3 建议）；article：pass（机械 0 错 / 3 缺口人工通过） | `dev-notes/feature/2026.11.30-add-skill-invocation-discipline/test-reports/content-audit.md` |
| 2026.11.30-rename-aindops-surface | code | 无独立审计面 | 不适用（无 audit 面，口径 = `gate-rubric.md` §三 `code` 面） | — |

- add-skill 的内容面审计在准出时刻完成，准入轮内容未变（`test-plan` / 文章 / 规范均无改动）；按 `gate-rubric.md` §三 `content_face`「已跑且结论足够」消费，未重复调用，非「调而不记」。

## 实施发现与去向（台账）

| 发现 | 去向 |
|------|------|
| `norms/flow/AGENTS-openspec.md` §7.1 在合并后含旧名 `and-*`（rename R-5 的活跃面口径被 add-skill 新增文本破坏） | **已闭环**：经用户 2026-12-01 授权改 `aind-*`，随 `4dc57e82` 入库（版本 2.20→2.21） |
| rename 分支缺 `test-reports/qualify-report.md` 与 `consistency-report.md`（准出产物「必达」未达成；迭代 README 状态行仍写「实现中、qualify 证据与推送待办」） | 交 `aind-workitem-register` 登记；补产物由 qualify 侧在下一轮承接（不影响本轮门禁：引擎 `allowed=true`、证据四层 pass） |
| add-skill 准出报告 3 条待登记发现（§二 钩子行引用不存在的「三类任务」、文件命名与触发面错位、`norm_keywords.yaml` 陈旧锚点） | 交 `aind-workitem-register` 登记；承接 change `relocate-workbench-norm`（拟立） |
| 上一轮 3 棵已合并载体（converge-article-docs / inflight-ledger-closeout / norm-gate-hygiene）本地树与分支仍在 | 非本轮对象；交 `aind-feature-discard` 乙档（按已合并载体批量清单 + 一次授权） |
| 目标机 bare 仓无 master 基准工作树（§五.1 的「经基准工作树推进」不可用） | 已按「直推 bare ref 快进」处置（只快进不改写）；标准侧建议后续补基准树或把该情形写入判据 |

## 异常

| 停止点 | 原因 |
|--------|------|
| 合并（语义冲突） | 合并后 `norms/flow/AGENTS-openspec.md` §7.1 出现旧名 `and-*`（add-skill 新增文本 vs rename R-5）；文本可自动合并、无机械冲突 → 按「语义冲突交人」停下并请示，用户授权改 `aind-*` 后随 `4dc57e82` 入库 |
| 门禁（材料） | rename 分支无 `qualify-report.md` / `consistency-report.md`，`triad_fingerprint` 判 `no-baseline`；引擎机械面仍 `allowed=true`，按「AI 语义复判 + 异常留痕」推进，未阻断合并 |
| 核心层快照 | 合并后 `check_core_snapshot` 红（5 件过期、全量 19 件头行哈希随 `norms/core` 重命名变化）→ 重跑 `skills/_shared/sync_core_snapshot.py`，复绿；提交 `eea42d37` |
| 技能副本 | 合并后 `.dsh/skills` 与 `skills/` 23 件不一致（rename 分支未完全同步副本 + 本轮快照重生成）→ 重跑 `skills/_shared/local_copy_sync.py`，`check_skill_copy_sync` rc=0；提交 `0d141836` |
| bootstrap 复核口径 | 分支回收后无法以「master + 分支 ref」重跑原门禁（绑定判定把已归档 change 读成「声明了没做」，属口径自指假红）；master 侧复核改由引擎自测 `test_worktree_merge_check.py` rc=0 + 核心层快照复绿承接 |
| 回收（目标机基线） | 目标机 bare 仓无 master 基准工作树，`--ff-only` 经工作树推进不可达 → 改 `fetch origin master:master` 直推 bare ref（`60d4c07d`→`84723148`，只快进） |
| 回收（ns 命名） | 首次 `recycle --branch rename-aindops-surface` 命中 `aindops-rename-aindops-surface`（已不存在=1，误目标）；改用全 ref `feature/rename-aindops-surface` 后 `已回收=1`，复核 ns 消失 |
| 集成验证（入口） | 入口未暴露 `down` 动词 → 无法做 T2 前的上一轮部署拆除，按标准记「竞争环境」；该轮耗时不作基线 |

## 图例

- M = `D:\code\andops`（master worktree）；完整路径只在此出现一次。
- 目标机 = 机器声明面 `.dsh/machines/active` = `115`（HOST `10.126.126.1`，`SSH_USER=root`）；声明面根 = `.dsh`。
