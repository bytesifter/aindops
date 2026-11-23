# worktree 环境治理报告 20261123-091116

- 时间：2026-11-23 09:11:16（Asia/Shanghai）
- 应用：andops（projectID 经 dsh 宿主源链解析；`project_id_source=dsh`）
- 执行入口：M = `D:\code\andops`（master worktree，`git branch --show-current`=master，HEAD=71b6566939e42039100e26158ab4d8b6ab46a3a8）
- entry_fingerprint：branch=master · worktree=`D:\code\andops` · host=Windows 执行机（机器声明面 `.dsh/machines/active`=101）· session=41091d36-ff5b-452e-bbbb-468ca646b2da（当前会话，id 级保护）
- 数据面：dsh 宿主 · `session_source=dsh`（`dsh-projcache`）· `worktree_source=git`（宿主无注册表，E3 记 N/A）· `idle_source=file-mtime` · `target_branches_source=observed` · `stashes_source=git` · `archived_sessions_source=dsh`；`data_plane`：changes=ok · sessions=ok · attribution=ok · target_branches=ok · stashes=ok · worktrees=ok（六源全绿）
- 盘点取源：`inventory_source=self-run:复用候选 dev-notes/analysis/20261116-worktree-audit-closeout-inflight/report.md 时效失效（其 tip 7f94ff98 ≠ 当前 71b6566，报告自声明「tip 推进即结论过期」；且该目录仅含 markdown、无处置引擎所需盘点 JSON）→ 自跑 worktree_inventory.py，全量口径（无 filter，`inventory_scope`=全量）`
- 受众面：人读面 = 要点/总览/残区/图例；交接面 = 候选对象（未合并）+ 派生残留（无主）+ 已合并载体残留（无主）+ 目标机分支残留（无主）+ 已归档会话（可删候选）+ stash 残留；机器读面 = 无
- 操作档（profile）：apply
- 环境看管规范版本：governance-standards 2.6
- 会话闲置阈值：2 天（取源：`.dsh/andops.yaml` `skills.and-env-tidy.idle_days=2`；dsh `idle_source=file-mtime`）

## 要点（先看这里）

- 需要你处理：1 项——已合并残留候选 5 条（本地分支 1 + 目标机孤儿分支 3 + blocked 目标机工作树 1）已入契约小节，待 `and-feature-discard` 乙档批量授权回收（本 skill 无代码对象删除权）。
- 本轮动作：固化 0 / 清理 0（只读交办）/ 回收 18——闲置顶层会话归档 14、已归档会话经授权删除 4；孤儿子代理 13 条通道不可达记 blocked-host 保留。
- 未完成 / 异常：`runs` 超线 16.1%（F-137 已按复议条款转待修）；子代理回收通道缺口与盘点漏扫分别归 F-138 / F-157（本轮登记）；机器岗 registry 画像未取得（占用面未采）。

## 总览（一行一会话）

| 会话 | worktree | branch | changes | 状态 | 处置 |
|------|----------|--------|---------|------|------|
| master 会话 ×63（顶层 30 + 子代理 33，锚 M） | M | master | 无（changes=[]，全部已归档） | 活跃 29 / 闲置超阈值 34 | 保留 29（含当前会话 41091d36）/ 纯会话回收 34（顶层 14 归档 + 子代理随父） |

- 引擎处置面（worktree_classify，`--idle-days 2`）：34 条 recycle 均为「master 会话，闲置超阈值，纯会话回收（豁免先固化后回收）」；29 条 keep 均为「master 会话，会话活跃，保留」；master worktree 对象 keep（执行入口自保护）。
- 引擎盘点面之外宿主可见 1 条：`663e6b84`（子代理，`identity.cwd`=已删 worktree reclaim-and-fingerprint-scope，mtime 2026-11-20 23:43，闲置 2.4 天 > 2 天）→ 一并纳入归档批次尝试。
- 本地无 detached worktree、无 feature 分支、无在飞 change（`changes=[]`）→ 游离态固化无对象。

## 残区（无会话对象）

| 对象类型 | 对象 | worktree | branch | 说明 |
|----------|------|----------|--------|------|
| branch（本地） | align-skill-capability-surface | - | align-skill-capability-surface | 已合并 master（`merge-base --is-ancestor` exit 0，尖端 a98a3134），无工作树占用、无活跃会话（其会话 42b072e7 已归档）；主回收未执行 → 交 and-feature-discard 乙档 |
| target-worktree | /root/.andops/worktrees/andops/feature/docs-restructure | 101 目标机 | feature/docs-restructure | 上轮 admit 回收被 git 拒绝（C 表 target-worktree-1 blocked）；本轮复核仍在（2 修改件 cli/dist/*.js〔工具生成〕+ 未跟踪证据目录）；交 and-feature-discard 乙档 |
| branch（目标机） ×3 | feature/align-skill-capability-surface / feature/reclaim-and-fingerprint-scope / feature/skill-evidence-engine | - | 见「目标机分支残留（无主）」 | bare 仓无工作树承载的已合并孤儿 |
| 残目录 | 101:/root/.andops/worktrees/andops/dev-notes/（0 文件空壳） | - | - | 非工作树形态的取证残留目录，见「声明落点之外的游离物」 |

## 候选对象（未合并）

> **契约小节**：所有未合并 master 的对象。

| 对象 | 类型 | change | 未合并原因 |
|------|------|--------|-----------|
| -（空集） | - | - | 本地与目标机均无未合并对象；无 in-progress change |

## 派生残留（无主）

> **契约小节**：集群侧对账（只读 `kubectl get ns`，归属标注 `andops-ns-owner` 优先、前缀兜底）。

| 对象 | 归属分支 | 判定依据 | 丢失清单摘要 |
|------|----------|----------|--------------|
| -（本项目派生 ns：空集） | - | 集群 8 个 ns 中无 `andops-` 前缀、无归属标注；上轮 `andops-feature-docs-restructure` 已回收并复核消失（C 表 k8s-ns-1 reclaimed） | - |
| mynewapi-master | -（非本项目） | 无归属标注且前缀不匹配 andops → 未归类保守保留；属同机他项目租户对象，不进本项目对账处置 | - |

## 已合并载体残留（无主）

> **契约小节**：主回收之后仍残留的已合并 git 载体；逐条带尖端 SHA，交 and-feature-discard **乙档**批量授权回收。

| 对象 | 类型 | 尖端 SHA | 未收敛项（附「可由 git 还原」判据结论） |
|------|------|----------|------------------------------------------|
| align-skill-capability-surface（本地分支） | local-branch | a98a3134 | 主回收未执行；干净无工作树占用，判据①（逐件可还原）在 discard 执行前复验 |
| /root/.andops/worktrees/andops/feature/docs-restructure | target-worktree | f4482c30 | 上轮 admit 回收被拒（C 表 target-worktree-1 blocked，`blocked=blocked-human`）；本轮复核状态未变：2 修改件 = `cli/dist/commands.js` / `cli/dist/opencode.js`（`npm run build` 工具生成、不承载人工改动，判据②例外候选）+ 未跟踪 `dev-notes/feature/2026.11.22-docs-restructure/test-reports/{latest,runs}/`（内容已随合并入 master，同路径可还原候选）——逐件证据由 discard 乙档执行时复验 |

## 目标机分支残留（无主）

> **契约小节**：目标机 bare 仓（`/root/.andops/repos/andops.git`）中无工作树承载的分支 ref；`target_branches_source=observed`；**候选 ≠ 授权**。

| 对象（分支名） | 类型 | 尖端 SHA | 未收敛项 |
|---|---|---|---|
| feature/align-skill-capability-surface | orphan-merged | a284f2bb3b2f87f0eefa1b90234a3aefe252f47d | 主回收未执行（behind_master=61，已并入 master） |
| feature/reclaim-and-fingerprint-scope | orphan-merged | c939777ed2a200a311c2e9b5993e1ac1abb9e587 | 主回收未执行（behind_master=85，已并入 master） |
| feature/skill-evidence-engine | orphan-merged | 4321c10dc0a7946ddcda8bf4046d76b5e7f3e6f0 | 主回收未执行（behind_master=59，已并入 master） |

- 被工作树占用的 2 条（`feature/docs-restructure` 见上节；`master` @ `/root/.andops/worktrees/andops/master` 为部署主干工作树，durable 保留）不进本节。

## 已归档会话（可删候选）

> **契约小节**（**批清单 + 一次授权**，含未入 git 内容降逐对象）：`archivedSessionIds ∩ 目录存在`；「可删候选」[禁止] 读作授权。

| 会话 | 标题 | 目录 | 大小 | 闲置天数 |
|---|---|---|---|---|
| 2a57a00e-6632-47a8-874b-1e8943757b7e | AndOps循环与迭代审计 | C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-2a57a00e-6632-47a8-874b-1e8943757b7e | 2.3MB | 0.61 |
| 42b072e7-f474-4420-918d-ad6c39cfd17d | skill 文本 | C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-42b072e7-f474-4420-918d-ad6c39cfd17d | 1.5MB | 0.92 |
| 9b72451e-fc18-40ba-adc3-2d3dc3a67824 | skill 引擎 | C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-9b72451e-fc18-40ba-adc3-2d3dc3a67824 | 2.4MB | 0.86 |
| ab45186e-9ced-47d8-b75e-c47e95a2da4d | Work item dispatch command | C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-ab45186e-9ced-47d8-b75e-c47e95a2da4d | 2.5MB | 1.45 |

- 代码工作已入 git 判定：4 条会话关联的载体（docs-restructure 工作树/分支、align-skill-capability-surface 分支、台账登记）均已并入 master；master 工作区干净、无未合并本地载体、无游离 worktree → 前置满足；删除前逐条 `dry_run` 预览。

## stash 残留

> **契约小节**：`git stash` 堆栈对账；`stashes_source=git`。

| ref | 提交 | 改动文件面 | 可还原 |
|---|---|---|---|
| -（空集） | - | - | - |

## 生命周期对象清单

> C 表只读投影（本轮 tidy 阶段 `audit` 动作；权威 C 文件 = `dev-notes/feature/2026.11.22-docs-restructure/lifecycle.json`，tidy 只读不改）。仅列与本轮处置相关的行：

| object_id | object_type | identity_value | lifetime | owner | stage | state | last_action | next_action | evidence | blocked | skip_reason | skip_authority |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| target-worktree-1 | target-worktree | /root/.andops/worktrees/andops/feature/docs-restructure | ephemeral | machine | admit | blocked | reclaim | delete | 本轮 audit 复核：对象仍在、状态未变（2 修改件 + 未跟踪证据目录） | blocked-human | null | null |
| session-1 | session | session-2a57a00e-6632-47a8-874b-1e8943757b7e | ephemeral | host | admit | deleted | delete-session | - | 本轮 tidy 经授权 `delete_session` 完成（目录 + 投影缓存移除、归档登记解挂、复核消失）；冻结 C 文件不回改，本行为报告只读投影 | null | null | null |

- 本轮 tidy 产出：report（`dev-notes/governance/20261123-091116/report.md`，durable / repo / kept）。
- 未出现「blocked → reclaimed」推进对象：target-worktree-1 复核仍在，按 `lifecycle-object-contract.md` §4.3 不回写。

## 体积预算（测量 · 软监控）

测量器：`skills/_shared/scripts/volume_report.py D:\code\andops`（判据 `norms/agents-defaults.yaml` `volume` 段）；四分项原值：

| 分项 | 字节 | 件数 | 预算字节 | over | 30天净增(行) |
|---|---|---|---|---|---|
| runs | 14605435 | 2039 | 12582912 | **true** | 0 |
| raw_manifest | 16149 | 1 | 1048576 | false | 44 |
| events | 278062 | 1 | 2097152 | false | 245 |
| archive | 5156904 | 1439 | 8388608 | false | 27520 |

- `runs` 超线 16.1%（F-137 在案；其复议触发点「下一轮复测仍 over 或幅度 ≥10%」本轮命中 → 建议按该条款转「待修」立项裁剪；F-142（`relocate-runs-volume`）已在案待修）。登记不阻断，[禁止] 以历史重写冒充瘦身。

## 动作结果（证据）

### 游离态固化（无条件）

| 目录 | 分支 | 提交 hash | 合并 master 同步 | 推送 |
|------|------|-----------|------------------|------|
| -（空集） | - | - | - | - |

- 无游离态对象：`git worktree list` 仅 master（干净、与 origin/master 同步 0/0）、无 detached、无 feature 分支；固化为 not_applicable。

### 清理（代码终端态：已合并+干净+非 in-progress）

| 对象类型 | 标识 | 结果 |
|----------|------|------|
| -（本轮 0 执行） | - | 本 skill [禁止] 代码对象删除；已合并残留候选全部交办 `and-feature-discard`（见「已合并载体残留（无主）」「目标机分支残留（无主）」） |

### 环境回收（目标机分支派生对象）

| 对象 | 分支 | 目标机工作树 | ns | 镜像 tag |
|------|------|-------------|----|---------|
| 本轮 0 执行（只读对账） | - | docs-restructure 残留复核仍在 → 交 discard 乙档 | 空集（无 andops ns） | 空集（零镜像清单） |

- 主回收在 `and-feature-admit`；本 skill 只读枚举 + 出清单；`recycle` / `prune` 未调用（无候选对象）。

### 应用制品 / 缓存占用（建议清理 · 人工确认）

| 命名空间 / 仓库 | tag 数 | 占用 | 活跃分支引用 | 建议 |
|-----------------|-------|------|-------------|------|
| andops/runner-go · runner-node · runner-python | 未采 | 未采 | -（基础镜像，非分支派生） | 保留（基础镜像归入口 `prune` 管辖；机器岗画像未取得，人工确认后经入口执行） |
| andops-regression/myagent-test | 未采 | 未采 | - | 未归类（非本轮分支台账引用面；待机器岗画像线下交付后并入分析） |
| 机器基线仓库（calico / coredns / etcd / ingress-nginx / kube-* / debian / golang / alpine / busybox 等） | 未采 | 未采 | - | 保留（机器域基线，非应用制品） |

- 依据：目标机 registry catalog 只读枚举（`http://127.0.0.1:5000/v2/_catalog`，24 仓库）+ 本 skill 分支台账；**机器岗 registry 占用画像（线下）未取得** → tag 数与占用未采，记因不臆断。
- 零工作负载项目（空镜像清单）→ 无应用镜像 tag 候选；入口 `prune` 的候选判据未落地（F-53 在案待修）→ 本轮无 prune 调用。

### 回收（会话闲置, recycle：回收沙箱会话, 保留分支）

| 对象 | 沙箱 | 会话 | 分支(保留) |
|------|------|------|-----------|
| -（本轮无 worktree/分支载体对象） | - | 顶层闲置 14 条全部归档（见纯会话回收节） | - |

### 纯会话回收（master/游离会话, 仅删会话）

| 类别 | 会话 | 闲置 | 结果 |
|------|------|------|------|
| master 会话（归档批次，14 条） | 000b22dc「article 校验引擎修复」 | 2.4 天 | 已归档（`archivedSessionIds` 复核在册） |
| master 会话（归档批次） | 3e0381ba「skill输入能力与token消耗」 | 2.5 天 | 已归档 |
| master 会话（归档批次） | 44ffb62e「将 deploy 改造为服务的讨论」 | 2.4 天 | 已归档 |
| master 会话（归档批次） | 47ace96e「Feature admit command」 | 2.6 天 | 已归档（子代理 32623bf1 / 96723cf8 随父） |
| master 会话（归档批次） | 7268df9b「Feature admit slash command」 | 2.9 天 | 已归档 |
| master 会话（归档批次） | 7a476e85「迭代循环流程展示」 | 3.0 天 | 已归档 |
| master 会话（归档批次） | 8dd9abae「Observe machine command」 | 2.5 天 | 已归档 |
| master 会话（归档批次） | 92822309「评测」 | 2.6 天 | 已归档 |
| master 会话（归档批次） | 93bd2cfd「文章规范迭代需求记录」 | 2.8 天 | 已归档 |
| master 会话（归档批次） | 961e1fc0「OpenSpec 的 S3 存储方案探讨」 | 2.5 天 | 已归档 |
| master 会话（归档批次） | a32ae626「技能执行分支位置区分」 | 2.6 天 | 已归档 |
| master 会话（归档批次） | b283fc79「应用编译迁移K8s需求登记」 | 2.4 天 | 已归档 |
| master 会话（归档批次） | d6ae6484「【temp】Workitem dispatch command」 | 2.6 天 | 已归档 |
| master 会话（归档批次） | f7f42110「Prometheus监控疑似异常」 | 2.4 天 | 已归档 |
| master 会话（删除批次，经授权 4 条） | 2a57a00e「AndOps循环与迭代审计」 | 0.61 天 | 已删除（目录 + 投影缓存移除、归档登记解挂、复核目录消失；批清单一次授权 2026-11-23） |
| master 会话（删除批次，经授权） | 42b072e7「skill 文本」 | 0.92 天 | 已删除（同上） |
| master 会话（删除批次，经授权） | 9b72451e「skill 引擎」 | 0.86 天 | 已删除（同上） |
| master 会话（删除批次，经授权） | ab45186e「Work item dispatch command」 | 1.45 天 | 已删除（同上） |
| 孤儿子代理（12 条，父会话已不在宿主账） | 04d5451e / 28f3d2d9 / 2c4c8f19 / 36a01313 / 4979ad8f / 4fc3f393 / 927cf4c4 / 9732692b / a906fac2 / cf8b7477 / db56398b / fbff5a8e | 5.7–6.8 天 | 保留（宿主拒绝：`session/not-found`，blocked-host） |
| 子代理（引擎面外） | 663e6b84 | 2.4 天 | 保留（宿主拒绝：`session/not-found`，blocked-host） |

- 归档 14/14 成功；删除 4/4 成功（前置：已归档 + 代码工作已入 git + `dry_run` 预览 + 批清单一次人工授权）；孤儿子代理 13 条通道不可达 → 记 blocked-host 保留（[禁止] 直接删 `~/.dsh/sessions` 文件），现象归 F-138（本轮复核证据已合并入台账）。
- 顶层活跃 16 条保留（含当前会话 41091d36，会话 id 级保护）；活跃父会话 37316b31 的 6 条子代理随父保留（父活跃，随父继承语义）。

### 会话明细（master 会话展开，顶层 30 条）

| 会话 | 状态 | 闲置 | 处置 |
|------|------|------|------|
| 41091d36「Tidy Environment Variables Command」 | 活跃（当前会话） | 0 天 | keep（id 级保护） |
| 234c2d25「Feature admit command」 | 活跃 | 0 天 | keep |
| 43195a7f「探讨项目是否已经过时」 | 活跃 | 0 天 | keep |
| 5ec61de3「机器24小时耗电量估算」 | 活跃 | 0 天 | keep |
| 147c3719「Admit feature command」 | 活跃 | 0.8 天 | keep |
| 408f3865「Feature Admit Slash Command」 | 活跃 | 1.0 天 | keep |
| 89cf1da4「Feature Qualification」 | 活跃 | 0.5 天 | keep |
| 72a9953b「Feature admit command」 | 活跃 | 0.6 天 | keep |
| b17e8428「会话未被回收的原因」 | 活跃 | 0.7 天 | keep |
| bc6b3e7e「探索Agent与训推生态」 | 活跃 | 0.6 天 | keep |
| d4adb952「查询该IP使用的网卡类型」 | 活跃 | 0 天 | keep |
| e4b35d86「高优先级需求与问题分组推进分析」 | 活跃 | 0.6 天 | keep |
| e87f0e4b「探讨5环粒度与缺失skill问题」 | 活跃 | 1.0 天 | keep |
| a2eb9703「Worktree集成确认与优先级规划」 | 活跃 | 0 天 | keep |
| 82b8dac3「andops会话回收与worktree清理」 | 活跃 | 0.9 天 | keep |
| 37316b31「排查workitem-dispatch技能问题」 | 活跃 | 1.0 天 | keep |
| 000b22dc「article 校验引擎修复」 | 闲置 | 2.4 天 | recycle → 已归档 |
| 3e0381ba「skill输入能力与token消耗」 | 闲置 | 2.5 天 | recycle → 已归档 |
| 44ffb62e「将 deploy 改造为服务的讨论」 | 闲置 | 2.4 天 | recycle → 已归档 |
| 47ace96e「Feature admit command」 | 闲置 | 2.6 天 | recycle → 已归档 |
| 7268df9b「Feature admit slash command」 | 闲置 | 2.9 天 | recycle → 已归档 |
| 7a476e85「迭代循环流程展示」 | 闲置 | 3.0 天 | recycle → 已归档 |
| 8dd9abae「Observe machine command」 | 闲置 | 2.5 天 | recycle → 已归档 |
| 92822309「评测」 | 闲置 | 2.6 天 | recycle → 已归档 |
| 93bd2cfd「文章规范迭代需求记录」 | 闲置 | 2.8 天 | recycle → 已归档 |
| 961e1fc0「OpenSpec 的 S3 存储方案探讨」 | 闲置 | 2.5 天 | recycle → 已归档 |
| a32ae626「技能执行分支位置区分」 | 闲置 | 2.6 天 | recycle → 已归档 |
| b283fc79「应用编译迁移K8s需求登记」 | 闲置 | 2.4 天 | recycle → 已归档 |
| d6ae6484「【temp】Workitem dispatch command」 | 闲置 | 2.6 天 | recycle → 已归档 |
| f7f42110「Prometheus监控疑似异常」 | 闲置 | 2.4 天 | recycle → 已归档 |

- 子代理 33 条：随父判定（父归档 2 条随 47ace96e；父活跃保留 6 条属 37316b31；父缺失 blocked-host 13 条；其余 12 条随已归档父会话在归档面）。

### 保留

| 对象 | 原因 |
|------|------|
| M（master worktree） | 执行入口自保护 |
| 顶层活跃会话 ×16 | 会话活跃（阈值内），含当前会话 id 级保护 |
| 子代理 ×6（属 37316b31） | 父会话活跃，随父继承语义（其自身 mtime 闲置 2.4 天，父活跃期不单独归档） |
| /root/.andops/worktrees/andops/master（101） | 部署主干工作树，durable（非分支派生残留） |
| 孤儿子代理会话目录 ×13 | 宿主工具通道 not-found（blocked-host），[禁止] 直接删宿主文件 → F-138 在案 |

### 卡死

| 对象 | 原因 | 建议 |
|------|------|------|
| -（空集） | - | - |

### 异常

| 停止点 | 原因 |
|--------|------|
| 会话归档（子代理批次） | 13 条 `archive_session` 被宿主拒绝（`session/not-found`：子代理不在宿主活跃集与持久化登记）→ blocked-host 保留；现象与 F-138 同源，本轮复核证据已按「合并」入台账 |
| 盘点（会话面） | 引擎漏扫 1 条子代理（663e6b84，静默缺行）→ 已登记 F-157（`fix-dsh-scan-miss-reason` 拟立）；本轮以宿主工具交叉核对兜住 |
| 应用制品 / 缓存占用 | 机器岗 registry 占用画像（线下）未取得 → tag 数与占用未采，记因不臆断；入口 `prune` 候选判据未落地（F-53 在案） |

### 台账登记（本轮治理）

| 编号 | 动作 | 内容 | 提交 |
|---|---|---|---|
| F-157 | 登记（新） | DSH 盘点源漏扫子代理会话且无记因（49 [4,2,1,1,4] / P2 / 待修 / `fix-dsh-scan-miss-reason` 拟立） | docs(ledger): register F-157 |
| F-138 | 合并（update） | 本轮复核证据并入（13 条 not-found，现象持续且面扩大）；状态保持待修 | docs(ledger): update F-138 |
| F-137 | 状态推进（update） | 复议触发点命中（连续 3 轮超线 6.3% → 8.6% → 16.1%，幅度 ≥10%）→ 暂缓转待修 | docs(ledger): update F-137 |

- `runs` 体积超线为已登记事项（F-137 / F-142 在案），本轮复测值已入「体积预算」节与 F-137 证据列，不重复建号。

### 声明落点之外的游离物（物主清理 · 验收）

| 对象 | 位置 | 规模 | owner | 动作 | 验收判据 | 上轮状态 |
|------|------|------|-------|------|----------|----------|
| dev-notes 空壳取证目录 | 101:/root/.andops/worktrees/andops/dev-notes/（含 governance/ 子目录，0 文件） | 0 文件 | 入口 | 入口清理（入口未暴露对应清理动词 → 人处置） | 该路径不再出现在下一轮盘点的本节 | 首次 |

- 依据：目标机只读 `find`（0 文件）+ owner 三分；本 skill [禁止] 自行删除，清理归物主（入口 `prune` / 一次性域用后即清 / 人）。

## 图例

- 短把手：M = `D:\code\andops`（master worktree）
- 会话把手：顶层会话取 id 前 8 位（如 `41091d36`）；子代理同形
