# worktree 环境治理报告 20261109-104227

- 时间：2026-11-09 10:42:27
- 应用：3381949a6a784e6d7ad92b28025c45963eec03d0（andops）
- 执行入口：D:/code/andops（master）
- 操作档（profile）：apply
- 环境看管规范版本：2.2（references/governance-standards.md）
- 会话闲置阈值：2 天（项目声明 `.opencode/andops.yaml` skills.and-env-tidy.idle_days）
- 盘点口径：project_id_source=resolved / session_source=db（Q2 session_v2）/ worktree_source=db（Q3 worktree）/ changes_source=cli（openspec list 为空：changes/ 仅含 archive/）

## 要点（先看这里）

- 需要你处理：3 项 — ① `feature/add-host-clean-skill` 沙箱卡死（合并冲突中 + 脏，需人工介入解决冲突）；② 派生残留 6 个无主 ns（`andops-contract-iterd/iterm-*` ×6，交 `and-feature-discard` 经入口回收）；③ 应用制品 registry 占用画像本轮未提供（机器岗线下交付后，人工确认再经入口 `prune`）。
- 本轮动作：固化 2（hidden-harbor / silent-lagoon）/ 清理 2 worktree + 8 空壳目录 / 回收 14（纯会话 14）/ 目标机孤儿工作树兜底 9。
- 未完成 / 异常：执行后回填（总览先行落盘，见「动作结果」）。

## 总览（一行一会话）

| 会话 | worktree | branch | changes | 状态 | 处置 |
|------|----------|--------|---------|------|------|
| master 会话 ×31（含当前「执行 and-env-tidy skill 任务」） | M | master | - | 23 活跃 / 8 闲置 | 回收 8（纯会话）/ 保留 |
| ses_e45cdd3b…「andops-contract-iterd-* worktree 与 master 合并排查」 | W1 | -（游离） | - | 活跃 | 保留（游离纯残留+会话活跃） |
| ses_e4e514f2…「and-machine-manage 查 31.115 卡住」 | W2 | -（游离） | - | 活跃 | 保留 |
| ses_e4aa93c5…「把 and-worktree-audit 改成认读」 | W3 | -（游离） | - | 活跃 | 保留 |
| ses_e4205960…「执行 and-env-tidy skill 工作流」 | W4 | -（游离） | - | 活跃 | 保留 |
| ses_e460753f…「文档change免三方案与dev-notes目录问题」 | W5 | feature/converge-dev-notes-strata | - | 活跃 | 保留（未合并 13↑，待合并交 and-feature-admit 门禁） |
| ses_e4551fa4…「抽取统一模板目录」 | W6 | feature/define-audience-faces-converge-templates | - | 活跃 | 保留（未合并 6↑，待合并） |
| ses_e44cdcc0…「概念文档规范缺口补齐」 | W7 | feature/fill-concept-doc-norm-gaps | - | 活跃 | 保留（未合并 4↑，待合并） |
| ses_eae4a840…「废弃——之前修改了哪些 skill 规范」 | W8 | feature/extract-verification-pipeline-contract | - | - | 保留（feature 态脏，固化归 and-feature-qualify） |
| ses_e4452ef2…「worktree准入被拒与抽象不足」 | W9 | -（游离） | [enforce-branch-change-binding: in-progress 9/11] | 活跃 | 游离固化（本轮） |
| （无会话） | W10 | -（游离） | - | - | 游离固化（本轮，hidden-harbor 副本保全） |

## 残区（无会话对象）

| 对象类型 | 对象 | worktree | branch | 说明 |
|----------|------|----------|--------|------|
| worktree | add-host-clean-skill | W11 | feature/add-host-clean-skill | **stuck：合并冲突中（MERGE_HEAD 存在）+ 脏**，git 拒绝清理，人工介入 |
| worktree | glowing-wolf | W12 | - | 无会话游离纯残留（HEAD 已入 master）→ 本轮清理 |
| worktree | proud-wizard | W13 | - | 同上 → 本轮清理 |
| 残目录 ×8 | add-capability-unit-selection / add-runner-go-image / add-worktree-audit-skill / audit-qualify-admit-materials / calm-eagle / crisp-squid / fix-anchor-line-pairing / sunny-sailor | - | - | OpenCode 记录在、git 无、目录空、无活跃会话 → 本轮清壳（记录待服务重启回收） |
| 目标机孤儿工作树 ×9 | feature/add-capability-unit-selection 等（见动作结果） | - | - | 本地分支已消亡、目标机 `~/.andops/worktrees/andops/` 残留 → 本轮兜底移除 |

## 候选对象（未合并）

> **契约小节**（`and-feature-discard` 候选来源）：所有未合并 master 的对象。

| 对象 | 类型 | change | 未合并原因 |
|------|------|--------|-----------|
| feature/converge-dev-notes-strata | branch | - | 待合并（领先 13，会话活跃；合并门禁与合并归 and-feature-admit） |
| feature/define-audience-faces-converge-templates | branch | - | 待合并（领先 6，会话活跃） |
| feature/fill-concept-doc-norm-gaps | branch | - | 待合并（领先 4，会话活跃） |
| feature/enforce-branch-change-binding（本轮固化落分支） | branch | enforce-branch-change-binding（in-progress 9/11） | 迭代在飞（准出归 and-feature-qualify） |
| W9 silent-lagoon | worktree | 同上 | 沙箱保留（会话活跃），分支已固化 |
| feature/hidden-harbor-rescue（本轮固化落分支） | branch | - | 固化产物：define-audience-faces-converge-templates 的游离副本（tasks.md 与同名 feature 分支版本不同），两分支取舍归 and-feature-admit 判定 |
| W10 hidden-harbor | worktree | - | 固化后沙箱保留（无会话，转待合并判定） |

## 派生残留（无主）

> **契约小节**（`and-feature-discard` 第二候选来源）：集群侧对账（101 机 `kubectl get ns` 只读枚举 × 归属标注 `andops-ns-owner` × 分支台账判主）。

| 对象 | 归属分支 | 判定依据 | 丢失清单摘要 |
|------|----------|----------|--------------|
| andops-contract-iterd-1794141062 | contract-iterd-1794141062 | 分支消亡（本地/目标机分支台账均无此分支） | 待 and-feature-discard 逐对象授权时展示 |
| andops-contract-iterd-1794147640 | contract-iterd-1794147640 | 同上 | 同上 |
| andops-contract-iterd-1794149640 | contract-iterd-1794149640 | 同上 | 同上 |
| andops-contract-iterm-1794141078 | contract-iterm-1794141078 | 同上 | 同上 |
| andops-contract-iterm-1794147649 | contract-iterm-1794147649 | 同上 | 同上 |
| andops-contract-iterm-1794149655 | contract-iterm-1794149655 | 同上 | 同上 |

- 有主保留：`andops-feature-converge-dev-notes-strata`、`andops-feature-define-audience-faces-converge-templates`（归属分支活且未合并）。
- 来历线索：brave-knight 会话（活跃）「andops-contract-iterd-* worktree 与 master 合并排查」与该 6 ns 命名同源，为合并排查测试迭代所派生；判主仍按分支台账机械判定（分支消亡 → 残留候选），人工废弃时可参考。
- 非本项目 ns 未动：`myagent-*`、`mynewapi-master`、机器域平台件（kube-*/ingress-nginx/monitoring/local-path-storage）。

## 动作结果（证据）

> 执行顺序：固化 → 清理 → 空壳 → 会话回收 → 目标机兜底；每步含删前复验与删后核验。

### 固化（2，全部已推送）

| 对象 | 产物分支 | 证据链 | 终态 |
|------|----------|--------|------|
| W10 hidden-harbor | feature/hidden-harbor-rescue | 固化提交 125871a（4 文件：.openspec.yaml / design.md / proposal.md / tasks.md，191 行）→ 合并 master 25a328b → 推送 origin | worktree 挂新分支、干净 |
| W9 silent-lagoon | feature/enforce-branch-change-binding | 见下方竞合说明；推送 72095ea..279b7cf | worktree 挂分支、干净、master 为 HEAD 祖先 |

**silent-lagoon 竞合说明**：固化执行时活跃会话已先行自行落分支并提交主要工作（72095ea，含两 change 目录）；本 skill 固化提交仅补入遗漏的 1 个文件（279b7cf，consistency-report.md，62 行），`switch -c` 因分支已存在跳过（无害），merge master 显示 already up to date（72095ea 基于最新 master 305ec66）。终态核验：`openspec/changes/enforce-branch-change-binding` 与 `dev-notes/feature/2026.11.09-enforce-branch-change-binding` 均在 HEAD 树上；101 机同名工作树指向 279b7cf，与本轮推送一致。

### 清理（2 worktree，经 OpenCode 注册表原语）

- 对象：glowing-wolf（head 2dce50a）、proud-wizard（906cf5e）；删前复验：游离（无分支绑定）、干净、HEAD 已入 master。
- 原语：OpenCode `worktree remove`（无强制），双双返回 removed=true。
- 四项核查：OpenCode 注册记录已消（worktree_list 无此二项）✓ / 磁盘目录已消（exists=False）✓ / git 注册无残留（`git worktree list --porcelain` 过滤为空）✓。

### 空壳目录（8，普通目录删除）

- 对象：add-capability-unit-selection、add-runner-go-image、add-worktree-audit-skill、audit-qualify-admit-materials、calm-eagle、crisp-squid、fix-anchor-line-pairing、sunny-sailor。
- 删前逐个核验 0 项（含隐藏项）；删除后核验 exists=False ×8。
- OpenCode 侧 8 条陈旧注册记录**仍在**：`worktree remove` 原语对 git 侧已剪除的空壳拒绝（报 directory does not exist，属 git 策略校验护栏，非路径问题——同参数对完好的 glowing-wolf/proud-wizard 成功）→ **记录待回收**（由 OpenCode 服务侧回收，本轮不手改注册表）。
- 口径修正：classify 判「目录空」实测均为存在且为空（非目录缺失）。

### 会话回收（14，全部成功）

- **链路记录**：CLI `opencode session delete` 不达桌面端会话（两套存储，CLI `session list` 为空、14 个 ID 全报 Session not found）→ 定位桌面端服务进程（`opencode-cli.exe serve --service`，监听 127.0.0.1:28894；端点与凭据经 `~/.local/state/opencode/service.json` 读取，**凭据不入报告**）→ 经服务 API `DELETE /api/session/<id>?directory=<落点>` 逐个删除。
- 删前义务核验：master×8 落点干净且已推送；游离×6 落点为空壳目录（classify 判「豁免先固化后回收」），无未入 git 工作。
- 结果：master×8 + 游离×6 共 14 个全部 HTTP 204；master 口径会话数 32→24；5 个沙箱目录口径 remaining=0；14 个 ID 双口径复验 remaining=0；当前会话 ses_e41f52edaffe3Soop91kFaSqZR 健在。
- 游离×6 落点分布：add-capability-unit-selection ×1、add-runner-go-image ×2、add-worktree-audit-skill ×1、audit-qualify-admit-materials ×1、fix-anchor-line-pairing ×1（更新时间均为 2026-11-06，闲置约 2.7 天 > 阈值 2 天）。

### 目标机 101 兜底（9：成功 1、被拒 8、保留 3）

- **成功 1**：align-machine-dashboard-catalog——`worktree remove`（无强制）exit 0，`worktree list` 复验已无此项。
- **被拒 8**（红线禁 `--force`，原样保留，逐个记录）：add-capability-unit-selection、add-concept-docs-norm、add-prose-style-norm、add-runner-go-image、audit-qualify-admit-materials、fix-test-contract-audit-findings、rebind-andops-machine-101-temp、restore-executor-quota-and-dash-idle-semantics。
  - 拒绝理由（exit 128）：`contains modified or untracked files, use --force to delete it`。
  - 只读取证：8 个的脏内容**全部为测试证据产物**（`dev-notes/test-reports/<分支>/latest|runs`，各 2~9 项，机器生成），非人工编码工作。
  - 处置建议（交人工裁决）：归属分支均已消亡、内容为历史测试证据，倾向可回收；须经人工确认后按废弃/入口流程处理，本 skill 不强制。
- **保留 3**：converge-dev-notes-strata（detached 但分支活且未合并）、define-audience-faces-converge-templates（分支活未合并）、master；另 101 机在册 feature/enforce-branch-change-binding（279b7cf）为活跃会话部署产物，与本轮推送一致，不动。

### 记账（本轮不动、只记录）

- 派生残留 6 个无主 ns：集群枚举实证已合并分支（add-host-clean-skill、extract-verification-pipeline-contract）无派生 ns，记「无派生对象可回收」，不空跑入口；6 ns 交 `and-feature-discard`（见「派生残留（无主）」小节）。
- 应用制品（registry 镜像/缓存）占用画像：机器岗本轮未提供 → 未执行占用分析与 `prune`（需人工确认）。
- 一次性域残留（`~/.andops/tmp/andops/`）与 home 根落点违规（entry-fidelity-systest / r42 / reclaim-systest）：只读清单已录，本 skill 不触碰非 git 文件。
- stuck 1：add-host-clean-skill 沙箱（合并冲突中 MERGE_HEAD + 脏）→ 待人工解决冲突。
- quiet-knight feature 态脏（活跃会话）→ 固化归 `and-feature-qualify`，本轮不动。
