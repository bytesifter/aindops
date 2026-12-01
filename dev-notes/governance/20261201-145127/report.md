# 集成收口报告 20261201-145127

- 时间：2026-12-01 15:03:00
- 应用：aindops
- 执行入口：D:\code\andops（master worktree，checkout 在 `master`）
- 受众面：人读面 = 要点 + 动作小节 + 节尾说明段；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 集成标准版本：`skills/aind-feature-admit/references/integration-standards.md` 3.3
- entry_fingerprint：branch `master` / gitdir `D:/code/andops` / host `LAPTOP-54A5IK37` / session `session-acb93a96-ec6e-4c66-b71d-4ed8a137f808`（宿主会话映射 `N/A（dsh 不支持 会话映射）`）

## 要点（先看这里）

- 本轮合并 1 个分支（`feature/relocate-workbench-norm`，2 个 change）；未合并 0 个。
- 归档 2 个 change；T1 结构提交 `bef1f4fc` 已推送；master 与 `origin/master` 同步于 `bef1f4fc`（当时快照）。
- 需要你处理 / 异常：目标机旧根分支 ref 未删（`baseline-stale:unrefreshed`）；本地空壳目录节点被进程占用（`blocked-shell`）；工作区另有一处 CLI 生成的 manifest 版本行未纳入本轮。
- 本轮对象来自会话点名 `session-eab1b71a…` → 其分支 `feature/relocate-workbench-norm`（作用范围 = 点名）。
- T2 集成验证全层通过（指纹 `435c647f`：unit 828+126、systest 29、e2e 1、static rc=0）；证据 21 件已入库，目标机 T2 树已回收。

## 合并门禁与合并

| 分支 | 迭代 | change | 计划表态 | 三件套（`docs_triad`） | 门禁结果 | 合并结果 | 推送 |
|------|------|--------|---------|----------------------|---------|---------|------|
| feature/relocate-workbench-norm | 2026.12.01-relocate-workbench-norm | relocate-workbench-norm / rewrite-skill-invocation-article | unit+needed / systest+needed / e2e+needed | R=ok / D=ok / T=ok / 互引=ok | 过 | 已合并(--no-ff, `7bc00bd0`，形态 ok) | 成功（远端分支已删） |

- 门禁读面：合并前引擎 `--dir` 显式指向 feature worktree、`--branch` 显式；`allowed=true`、`reasons=[]`。
- `task_completeness`（只报数）：`relocate-workbench-norm` 19/19、`rewrite-skill-invocation-article` 12/12，无未完成任务。
- `iteration_binding`：`status=ok`，携带集 2 个 change 与迭代页脚 `**change 清单**` 双向一致（判据 `norms/flow/AGENTS-workbench.md` §六）。
- `docs_triad`：四字段全 `ok`；纯文档豁免未声明（`not_declared`）。
- `evidence_source`：unit/aindops、unit/cli、systest/aindops、e2e 四份均取自 `2026.12.01-relocate-workbench-norm`；代码指纹 `c78f17e`。
- `program_surface = program`（命中 `skills/` `norms/` `cli/` `AGENTS.md`）；语义复核：改动为文案 / 指针 / 注释，零行为变更，但仍按 `program` 全跑。
- `machine_pinning`：0 条；`stray_files`：`ok`；`eligibility`：`eligible`。
- `bootstrap`（gate-changing）：`required=true`，`touched` = `skills/_shared/worktree_merge_check.py` / `skills/aind-feature-qualify/references/verify-standards.md`。双指纹：分支口径与 master 口径**相等**（`c78f17e`，scheme `aeba16f6acd1`）——本轮 master 无并行提交，合并结果即分支树；master 侧复核 = 引擎自测 `test_worktree_merge_check.py` rc=0 + 核心层快照重生成复绿。
- `t2_short_circuit`：`none`（本轮对象数 2，仅单分支轮可短路）→ T2 全层。
- `triad_fingerprint`：`no-baseline`（准出报告指纹区未被引擎识别）→ 下表按全量语义复判。
- 合并形态：合并前 `pending`；合并后 `worktree_merge_form.py --before` = `ok`（第一父 `f4f5e867` / 第二父 `9d4d4fdb` / merge_sha `7bc00bd0`）。

## 三件套语义对齐（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.12.01-relocate-workbench-norm | 全覆盖：R-1..R-4 → D1..D4 / D8 → unit + 静态面判据；R-5..R-6 → D5..D7 → 文章机械规则 | 对齐 | 六项需求均有可观察判据；三层 `needed` 已由三层证据兑现（828 + 126/2 skipped + 29 + 1，static rc=0）；准出报告已判，准入复核一致 |

## 变更归档

| change | 合并门禁(计划表态) | 归档结果 | spec 合并 | 随 master 提交入库 |
|--------|------------------|----------|-----------|--------------------|
| relocate-workbench-norm | 过(三层 needed) | 已归档（`2026-12-01-relocate-workbench-norm`） | 跳过（项目不设 specs，`--skip-specs`，`AGENTS.md` §六.9） | 是（`bef1f4fc`） |
| rewrite-skill-invocation-article | 过(三层 needed) | 已归档（`2026-12-01-rewrite-skill-invocation-article`） | 同上 | 是（`bef1f4fc`） |

- 归档资格在合并**之后**复判：树尖以 `worktree_merge_form.py` 历史形态判定为已合并（`7bc00bd0` 第二父 = `9d4d4fdb`）；`openspec archive` 2/2 rc=0。
- 台账关闭归口（非门禁）：按 `承接:` 迭代段反查两本台账，无匹配本迭代的行 → 本步不执行。

## master 收口提交与发布

| 目录 | commit message | 推送 | 备注 |
|------|----------------|------|------|
| M | `integrate: 工作台规范归位与文章重主题两 change master 收口（2 个 change 归档）` | 成功 | T1 结构提交 `bef1f4fc`：2 条归档路径随此入库 |
| M | `chore(snapshot): 合并后重生成核心层快照与镜像（2 件）` | 成功 | `05a97c61`；`closeout-orchestration.md` / `lifecycle-object-contract.md` 头行与 `.dsh` 镜像同步 |
| M | `docs(admit): 集成收口报告骨架 20261201-145127` | 成功 | T1 报告骨架：本报告随此入库，T2 只填空与追加 |
| M | `docs(admit): T2 集成验证证据与报告补全 20261201-145127` | 成功 | T2 证据提交（21 件证据 + 报告补全） |

- 收口判定：提交仅限本次运行产物（归档产物 + 快照 / 镜像重生成 + 报告骨架）；`git push origin master` 与提交解耦，推送前 `origin/master` 落后 2 笔，推送后同步 `bef1f4fc`。
- 收口末态：`master` 与 `origin/master` 同步；T1 记录为当时快照，后续 T2 证据提交使 HEAD 推进（以 `git log` 为准）。

## master 集成验证结果

| 项 | 状态 | 结果 |
|----|------|------|
| 部署（`--branch`=master） | 已执行 | `build` 幂等成功（零镜像）；`up` 幂等建 ns `aindops-master`；e2e 自闭环 `recycle` ×2 后 ns 消失 |
| unit | 已执行 | unit/aindops 828/828 pass；unit/cli 126/126 pass（2 skipped）；carrier `shared-runner`；指纹 `435c647f` |
| integration（系统内） | 已执行 | systest/aindops 29/29 pass；静态 `bash -n` rc=0（`evidence/checks/shell-syntax.json`） |
| e2e | 已执行 | 部署域全动词演练 + `entry-contract` 1/1 pass；同步执行（入口禁 `--async`） |

- 集成验证在合并 / 归档 / 收口提交与发布之后执行，三层全跑；失败不阻断收口，仅出报告驱动新迭代。
- T2 命令面：`check --json`（`overall=pass`）→ `down` 不可用（记「竞争环境」）→ unit ×2（`--async` + `wait` + `collect`）→ `build` → `up` → `static` → systest → e2e（同步）。`EV_ROOT` = 本轮档案袋 `evidence/`、`EV_LATEST=.` 全程单一证据根；证据 21 件（`runs` 5 组 12 件）回传入库，目标机副本逐件 blob 相等后清理（副本唯一性成立）。
- T2 环境树建在新根 `~/.aindops`（`origin/master` = `7ef94945`）；其指纹 `435c647f` 与分支门禁指纹 `c78f17e` 不同属预期——归档把 `openspec/changes/*` 移出非归档面，门禁消费的是分支树、T2 绑定的是合并后 master，两侧 scheme 同值（`aeba16f6acd1`）。

### T2 豁免（独立人工确认）

| 层 | 理由 | 确认人 | 时间 |
|----|------|--------|------|
| （无） | 未申请跳层；按 `delivery` 全跑 | — | — |

### T2 证据门禁

| checker | 结果 | 备注 |
|---------|------|------|
| `check_issue_ledger.py` | rc=0 | 2026-12-01 15:08；`[issue-ledger] OK` |
| `check_norms.py` | rc=0 | 同刻；`errors=0`、`warnings=11`（全既存） |
| `check_core_snapshot.py` | rc=0 | 同刻；19 件权威对拍 |
| `check_stray_files.py` | rc=0 | 同刻；证据先 `git add` 再复跑，0 散落 |
| `check_skill_copy_sync.py` | rc=0 | 同刻；0 处不一致 |

## 生命周期对象清单

> C 表按 `skills/_shared/references/lifecycle-object-contract.md` §二 / §三 / §4.2 取值；`state` 用状态闭集，`next_action` 无后续写 `null`。

| object_id | object_type | identity_value | lifetime | owner | stage | state | last_action | next_action | evidence | blocked | skip_reason | skip_authority |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| rl-src | source | D:/code/andops/.agents/worktrees/relocate-workbench-norm | ephemeral | repo | admit | promoted | promote | null | 并入 `7bc00bd0`；工作区随 rl-wt 回收 | null | null | null |
| rl-commit | commit | 9d4d4fdbd2eb1f271032766f76095394bfdc24ba | ephemeral | repo | admit | promoted | promote | null | 合并提交 `7bc00bd0` 第二父 | null | null | null |
| rl-branch | feature-branch | feature/relocate-workbench-norm | ephemeral | repo | admit | reclaimed | reclaim | null | `git branch -d` rc=0（先 `--unset-upstream`）；复验分支不存在 | null | null | null |
| rl-dup | feature-branch | relocate-workbench-norm（建树残留短名） | ephemeral | repo | admit | reclaimed | reclaim | null | `git branch -d` rc=0（`f4f5e867`，已由 master 包含） | null | null | null |
| rl-remote | remote-ref | origin/feature/relocate-workbench-norm | ephemeral | repo | admit | reclaimed | reclaim | null | 尖端 `9d4d4fdbd2eb1f271032766f76095394bfdc24ba`；远端删除不可回滚，SHA 为唯一还原线索 | null | null | null |
| rl-wt | local-worktree | .agents/worktrees/relocate-workbench-norm | ephemeral | repo | admit | failed | reclaim | delete | `worktree remove`：注册已移除；目录为空（0 件）；节点被进程占用，退避重试 3 次失败（`Permission denied` / being used by another process），持有者 unknown → 终态 `失败(blocked-shell)` | blocked-shell | null | null |
| rl-session | session | session-eab1b71a-8e3a-457f-838c-bd380596ec36 | ephemeral | host | admit | archived | archive-session | null | `archivedSessionIds` 命中；检出清理 retained（分支始终保留） | null | null | null |
| rl-twt | target-worktree | 115:/root/.andops/worktrees/andops/feature/relocate-workbench-norm | ephemeral | machine | admit | reclaimed | reclaim | null | 删除前 `status --porcelain -uall` = 0（通道 1 已干净）→ `worktree remove` rc=0；复验 registration / 目录消失 | null | null | null |
| rl-tref | feature-branch | 115:/root/.andops/repos/andops.git:feature/relocate-workbench-norm | ephemeral | machine | admit | kept | reclaim | delete | `branch -d` 拒（not fully merged）：旧 bare `master` = `1c31ea876`（2026-11-28），且基准工作树 6506 条 staged 删除脏态 → `--ff-only` Abort，`baseline-stale:unrefreshed`；尖端 `92b1e5b4` | blocked-env | null | null |
| rl-ns | k8s-ns | aindops-feature-relocate-workbench-norm | ephemeral | machine | admit | not_applicable | recycle | null | 准出 e2e 自闭环 `recycle`（build → up → check → smoke → recycle ×2）；本轮复核 ns 不存在 | null | null | null |
| rl-img | image-tag | 无（生产镜像清单为空） | released | machine | admit | not_applicable | recycle | null | 零工作负载项目：`build` 幂等不产镜像，无 tag 候选 | null | null | null |
| rl-job | job | andops-unit-* / andops-systest-* / andops-static-* | ephemeral | machine | admit | reclaimed | collect | null | 准出侧逐轮「收证即清」；域随 ns 连带 GC | null | null | null |
| rl-evidence | test-evidence | dev-notes/feature/2026.12.01-relocate-workbench-norm/test-reports/ | durable | repo | admit | kept | collect | null | 四层 `summary.json` `status=pass`；指纹 `c78f17e`；`runs/` 4 组回传 | null | null | null |
| rl-chg1 | active-change | relocate-workbench-norm | ephemeral | repo | admit | archived | archive | null | `openspec/changes/archive/2026-12-01-relocate-workbench-norm/` | null | null | null |
| rl-chg2 | active-change | rewrite-skill-invocation-article | ephemeral | repo | admit | archived | archive | null | `openspec/changes/archive/2026-12-01-rewrite-skill-invocation-article/` | null | null | null |
| rl-head | master-commit | 7bc00bd0 / 05a97c61 / bef1f4fc | durable | repo | admit | kept | push-master | null | `origin/master = bef1f4fc`（T1 当时快照） | null | null | null |
| rl-report | report | dev-notes/governance/20261201-145127/report.md | durable | repo | admit | kept | report | null | 本报告；T2 只追加 | null | null | null |
| rl-t2wt | target-worktree | 115:/root/.aindops/worktrees/andops/master-t2-20261201-145127 | ephemeral | machine | admit | reclaimed | reclaim | null | 建于 `origin/master`（`7ef94945`）；收证后 `git status -uall` = 0 → `worktree remove` rc=0 | null | null | null |
| rl-t2ns | k8s-ns | aindops-master | ephemeral | machine | admit | reclaimed | recycle | null | e2e 自闭环 `recycle --env test --branch master` ×2；复核 ns 不存在 | null | null | null |
| rl-t2job | job | andops-unit-* / andops-static-* / andops-systest-* | ephemeral | machine | admit | reclaimed | collect | null | 4 个句柄逐一 `collect` 后即清（TTL 7200s 兜底） | null | null | null |
| rl-t2ev | test-evidence | dev-notes/governance/20261201-145127/evidence/ | durable | repo | admit | kept | collect | null | 21 件（`checks` 1 / `unit` 4 / `systest` 2 / `e2e` 2 / `runs` 5 组 12 件）；逐件与目标机 blob 相等后入库 | null | null | null |
| rl-head-final | master-commit | 7bc00bd0 / 05a97c61 / bef1f4fc / 7ef94945 / f425cea4 | durable | repo | admit | kept | push-master | null | T2 提交后 HEAD 与 `origin/master` 同步（以 `git log` 为准） | null | null | null |

## 未合并（原因）

| 分支 | 迭代 | change | 计划表态 | 未合并原因 |
|------|------|--------|----------|-----------|
| （无） | — | — | — | 本轮唯一对象门禁过；无被拦对象 |

## 内容面审计

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|------|--------|-----------|------|----------|
| 2026.12.01-relocate-workbench-norm | mixed | `aind-norm-audit`（八维度）+ `aind-article-validate`（本地规范口径） | norm：pass（0 阻断 / 1 建议）；article：pass（机械 0 错 / 3 缺口人工通过） | `dev-notes/feature/2026.12.01-relocate-workbench-norm/test-reports/content-audit.md` |

- 审计在准出时刻完成；准入轮内容未变（代码指纹 `c78f17e` 与准出指纹相等），按 `gate-rubric.md` §三 `content_face`「已跑且结论足够」消费，未重复调用，非「调而不记」。

## 实施发现与去向（台账）

| 发现 | 去向 |
|------|------|
| 目标机旧根 `~/.andops` 与 `~/.aindops` 双根并存；准出按入口默认 `ANDOPS_HOME:-/root/.andops` 把工作树建在旧根，旧 bare `master` 落后 3 天且基准工作树有 6506 条 staged 删除脏态 | 分支 ref 记 `baseline-stale:unrefreshed`，交 `aind-feature-discard` 丙档；双根收敛与入口默认路径交 `aind-workitem-register` 登记（建议承接 change 统一 `ANDOPS_HOME` 默认） |
| 本地空壳目录 `.agents/worktrees/relocate-workbench-norm` 被进程占用 | 终态 `失败(blocked-shell)`；交 `aind-feature-discard`（目录节点锁，退避重试后仍失败）复核持有者并清理 |
| 内容面审计 1 条建议：§七 的机械面交给 D-44 计量 | 交 `aind-workitem-register` 登记（D-44 承接） |
| 工作区 `.dsh/.aindops-manifest.json` 的 `cliVersion` 0.2.0→0.4.0（11:30 由 CLI 生成） | 非本轮产物，未纳入提交；由 `aindops-cli` 侧 `aind update` 后续再生 |

## 异常

| 停止点 | 原因 |
|--------|------|
| 回收（目标机基线） | 旧根 bare `master` = `1c31ea876`（2026-11-28）；基准工作树有 6506 条 staged 删除，`fetch origin master` 后 `merge --ff-only FETCH_HEAD` 直接 Abort → `branch -d` 拒（not fully merged）。按 §五.1 记 `baseline-stale:unrefreshed`，不升级 `-D` |
| 回收（本地载体） | `git worktree remove` 报 `Permission denied`；注册已移除、目录为空但节点被另一进程占用；退避重试 3 次仍失败 → 终态 `失败(blocked-shell)`，不 `--force`、不换载体 |
| 快照 | 合并后 `check_core_snapshot` 报 2 件过期（`closeout-orchestration.md` / `lifecycle-object-contract.md`）→ 重跑 `sync_core_snapshot.py` 与镜像同步，复绿；提交 `05a97c61` |
| 门禁（材料） | `triad_fingerprint` 判 `no-baseline`（准出报告指纹区未被引擎识别）；引擎机械面仍 `allowed=true`，按 AI 语义复判 + 异常留痕推进，未阻断合并 |
| 集成验证（入口） | 入口未暴露 `down` 动词 → 无法做 T2 前的上一轮部署拆除，按标准记「竞争环境」；该轮耗时不作基线。e2e 禁 `--async`，按入口回显同步执行 |

## 图例

- M = `D:\code\andops`（master worktree）；完整路径只在此出现一次。
- 目标机 = 机器声明面 `.dsh/machines/active` = `115`（HOST `10.126.126.1`，`SSH_USER=root`）；本轮目标机对象落在旧根 `~/.andops`（见「异常」）。
