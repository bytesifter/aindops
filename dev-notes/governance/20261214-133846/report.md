# 受控废弃报告 20261214-133846
- 时间：2026-12-14 14:22:32
- 应用：andops（dsh 源链解析；`project_id_source=dsh`）
- 执行入口：M（`D:/code/andops`，master worktree）
- entry_fingerprint：`branch=master` / `worktree=D:/code/andops` / `host=dsh` / `session=1c57ce83-f176-4d39-a9f3-540f4adcc088`
- 候选来源：`dev-notes/governance/20261214-122139/report.md`（头部标识「worktree 环境治理报告」+「环境看管规范版本」命中；目录名排序最新；`inventory_scope=full`，无收窄口径）
- 数据面：dsh；`session_source=dsh`；`worktree_source=git`；`idle_source=file-mtime`
- 受众面：人读面 = 要点 / 候选清单 / 逐个归纳 / 删除结果；交接面 = 候选 / 授权 / 复验·删除表的固定列；机器读面 = 无
- 档位（profile）：apply
- 受控废弃标准版本：`norms/flow/discard-standards.md` 2.2（本 skill 指针 `references/discard-standards.md` 1.0）
- 会话闲置阈值：2 天（取源：`.dsh/aindops.yaml` `skills.aind-env-tidy.idle_days=2`；dsh `idle_source=file-mtime`）
- 执行顺序：总览先落盘 → 人挑选授权 → 逐对象复验 → 受控删除 → 结果补落

## 要点（先看这里）

- 候选：**8 组 / 37 个对象**——乙档批量（5 棵可还原载体 + 3 条已合并孤儿分支 + 21 条已归档会话）/ 甲档逐对象（3 棵含不可还原件载体 + 1 条未合并孤儿分支）/ 丙档（4 个派生 ns）。
- 不处置：3 条幽灵会话（`blocked-host`，会话目录缺失无删除通道）、3 条闲置未过阈会话（保留）、部署基准 `/root/.aindops/worktrees/andops/master`（固定 keep）、容器目录 `~/.aindops/worktrees/andops/feature`（非候选面）。
- 结果：**45 个授权对象已受控删除**（8 棵目标机工作树 + 12 条 bare 分支 + 4 个派生 ns + 21 条已归档会话）；保留 8 个（3 条未过阈会话 / 3 条幽灵会话 / 部署基准 / 容器目录）；失败 0（四态见「删除结果」）。

## 候选清单

| 对象 | 类型 | 主要内容 | 丢失清单 | 是否已被取代 |
|---|---|---|---|---|
| `/root/.aindops/worktrees/andops/2026.12.11-add-project-audit-system` | target-worktree（已合并载体，含不可还原件→甲档） | 迭代载体残留拷贝（分支 `feature/add-project-audit-system`，75M，落后 master 112；工作树内未跟踪件为测试证据 / 缓存 | 未跟踪 12 件中 2 件**不可还原**（逐条见「逐个归纳」）；分支尖端 `b858755a1a3aa7971157ad2d4ef1456730189d34` 已入 master（SHA 留档） | 是（分支尖端已入 master） |
| `/root/.aindops/worktrees/andops/docs-norms-conformance` | target-worktree（已合并载体，乙档） | 迭代载体残留拷贝（分支 `feature/docs-norms-conformance`，72M，落后 master 314；工作树内未跟踪件为测试证据 / 缓存 | 无不可还原内容：未跟踪 0 件逐件 `blob-reachable`忽略件例外 `__pycache__/` 6 件（三条件满足）；分支尖端 `3c3402a0c83c7b255771b8aa458500c263a237b9` 已入 master（SHA 留档） | 是（分支尖端已入 master） |
| `/root/.aindops/worktrees/andops/feature/admission-trigger-signals` | target-worktree（已合并载体，乙档） | 迭代载体残留拷贝（分支 `feature/admission-trigger-signals`，72M，落后 master 312；工作树内未跟踪件为测试证据 / 缓存 | 无不可还原内容：未跟踪 21 件逐件 `blob-reachable`；忽略件例外 `__pycache__/` 6 件（三条件满足）；分支尖端 `e531e95afeda1ef6d003aaf4d282a35b71ed2572` 已入 master（SHA 留档） | 是（分支尖端已入 master） |
| `/root/.aindops/worktrees/andops/feature/checker-consistency` | target-worktree（已合并载体，乙档） | 迭代载体残留拷贝（分支 `feature/checker-consistency`，72M，落后 master 315；工作树内未跟踪件为测试证据 / 缓存 | 无不可还原内容：未跟踪 21 件逐件 `blob-reachable`；忽略件例外 `__pycache__/` 6 件（三条件满足）；分支尖端 `0b3994887155d1a8521a209e726d9de42bef867c` 已入 master（SHA 留档） | 是（分支尖端已入 master） |
| `/root/.aindops/worktrees/andops/feature/clear-open-workitems` | target-worktree（已合并载体，含不可还原件→甲档） | 迭代载体残留拷贝（分支 `feature/clear-open-workitems`，75M，落后 master 165；工作树内未跟踪件为测试证据 / 缓存 | 未跟踪 36 件中 9 件**不可还原**（逐条见「逐个归纳」）；分支尖端 `1019dee8f1cebc830aa27b3467a81dfb5bbf2c14` 已入 master（SHA 留档） | 是（分支尖端已入 master） |
| `/root/.aindops/worktrees/andops/feature/closeout-report-conformance` | target-worktree（已合并载体，乙档） | 迭代载体残留拷贝（分支 `feature/closeout-report-conformance`，72M，落后 master 301；工作树内未跟踪件为测试证据 / 缓存 | 无不可还原内容：未跟踪 0 件逐件 `blob-reachable`忽略件例外 `__pycache__/` 6 件（三条件满足）；分支尖端 `aef1063321b2e323bc6014d22ab8d5b7eb9bac76` 已入 master（SHA 留档） | 是（分支尖端已入 master） |
| `/root/.aindops/worktrees/andops/feature/naming-term-convergence` | target-worktree（已合并载体，含不可还原件→甲档） | 迭代载体残留拷贝（分支 `feature/naming-term-convergence`，72M，落后 master 318；工作树内未跟踪件为测试证据 / 缓存 | 未跟踪 21 件中 4 件**不可还原**（逐条见「逐个归纳」）；分支尖端 `be2d1ca87c44f1bca22a5f26b5d5b406aa2cbba4` 已入 master（SHA 留档） | 是（分支尖端已入 master） |
| `/root/.aindops/worktrees/andops/master-t2-20261210-133105` | target-worktree（已合并载体，乙档） | 迭代载体残留拷贝（分支 `detached`，75M，落后 master -；工作树内未跟踪件为测试证据 / 缓存 | 无不可还原内容：未跟踪 36 件逐件 `blob-reachable`；忽略件例外 `__pycache__/` 6 件（三条件满足）；分支尖端 `ebaa48989128fc5db54b6fde9993226282c693b8` 已入 master（SHA 留档） | 是（分支尖端已入 master） |
| `feature/converge-article-docs`（目标机 bare 仓） | target-branch（已合并孤儿，乙档） | 无工作树承载；尖端主题「docs(lifecycle): C 表证据描述去指纹化（指纹由层证据绑定）」；落后 master 675 | 无（分支全部提交已在 master；尖端 SHA `70d673a88da1a0a7de4dda783b607f355b01afd2` 留档） | 是 |
| `feature/norm-gate-hygiene`（目标机 bare 仓） | target-branch（已合并孤儿，乙档） | 无工作树承载；尖端主题「test(qualify): static/shell-syntax 证据（fp 2f2973c0）」；落后 master 668 | 无（分支全部提交已在 master；尖端 SHA `026d9fd2ebb64b61a2d79b2b6cbcacec8c3d52f0` 留档） | 是 |
| `feature/relocate-workbench-norm`（目标机 bare 仓） | target-branch（已合并孤儿，乙档） | 无工作树承载；尖端主题「qualify-evidence-c78f17e」；落后 master 587 | 无（分支全部提交已在 master；尖端 SHA `92b1e5b4e512cfd4e6e3f8be245c11074987aae2` 留档） | 是 |
| `feature/refine-ledger-typology`（目标机 bare 仓） | target-branch（未合并孤儿，甲档） | 无工作树承载；尖端主题「test(refine-ledger-typology): 收证 unit/aindops + unit/cli + checks/shell-syntax（指纹 09137d1 树）」；13 文件 / +271 行，1 个未入 master 提交 | **未入 master 的提交 1 个**（`8e2dc1894db3d41c0e9cf5741261de22143467f5`）；目标机 bare 仓为唯一已知副本（本地 `origin/feature/refine-ledger-typology` ref 不存在） | 否（测试证据收证提交未合并） |
| `00b0cf41-1219-43d0-8a8a-5b13008e0b67`「简化记忆文章系列规范立项」 | session（已归档，乙档形态） | master 会话；0.26 MB；闲置 9.09 天 | 会话对话记录（宿主状态账）；不含代码（代码工作已入 git） | 不适用 |
| `185b31aa-0b5f-470f-a23f-4a4edee5655c`「/aind-workitem-register ## change 提名」 | session（已归档，乙档形态） | master 会话；0.30 MB；闲置 7.81 天 | 会话对话记录（宿主状态账）；不含代码（代码工作已入 git） | 不适用 |
| `5164af6f-9ee9-42ac-96f0-4ac5f8ec42e3`「hello」 | session（已归档，乙档形态） | master 会话；0.04 MB；闲置 7.75 天 | 会话对话记录（宿主状态账）；不含代码（代码工作已入 git） | 不适用 |
| `3430066f-0400-4cff-b26c-9016347586d7`「交付链与台账」 | session（已归档，乙档形态） | master 会话；2.11 MB；闲置 6.75 天 | 会话对话记录（宿主状态账）；不含代码（代码工作已入 git） | 不适用 |
| `3afb36dc-daae-41a4-94c3-c6938923603c`「Tidy AI Development Environment」 | session（已归档，乙档形态） | master 会话；0.68 MB；闲置 6.74 天 | 会话对话记录（宿主状态账）；不含代码（代码工作已入 git） | 不适用 |
| `17378c7c-9cbc-4781-828a-d8425a491b96`「会话生命周期与声明面」 | session（已归档，乙档形态） | master 会话；3.95 MB；闲置 6.18 天 | 会话对话记录（宿主状态账）；不含代码（代码工作已入 git） | 不适用 |
| `29da8618-04a1-4479-a8dd-bcbf9f0f012f`「/openspec-explore 切换到 session-3359」 | session（已归档，乙档形态） | master 会话；0.19 MB；闲置 5.94 天 | 会话对话记录（宿主状态账）；不含代码（代码工作已入 git） | 不适用 |
| `33592190-84f3-44ac-aa68-f09f29764bf8`「盘点引擎与度量」 | session（已归档，乙档形态） | master 会话；5.65 MB；闲置 5.84 天 | 会话对话记录（宿主状态账）；不含代码（代码工作已入 git） | 不适用 |
| `29310615-d6f9-4099-9c7c-888cdcc4d262`「Feature Admit Command」 | session（已归档，乙档形态） | master 会话；0.90 MB；闲置 5.77 天 | 会话对话记录（宿主状态账）；不含代码（代码工作已入 git） | 不适用 |
| `d734619b-2260-40ba-bc57-5591824d65d6`「推荐三个可并行系列」 | session（已归档，乙档形态） | master 会话；1.80 MB；闲置 4.86 天 | 会话对话记录（宿主状态账）；不含代码（代码工作已入 git） | 不适用 |
| `90858394-9ada-4c52-979d-820b38fc5ded`「AI Feature Admit Session」 | session（已归档，乙档形态） | master 会话；1.47 MB；闲置 4.71 天 | 会话对话记录（宿主状态账）；不含代码（代码工作已入 git） | 不适用 |
| `2007a2a0-1371-4e47-9846-23866cc66d76`「准入判据与触发信号」 | session（已归档，乙档形态） | master 会话；1.85 MB；闲置 4.61 天 | 会话对话记录（宿主状态账）；不含代码（代码工作已入 git） | 不适用 |
| `52a38f85-dca5-40fe-a9d5-468aa8cfe989`「检查器与守卫一致性」 | session（已归档，乙档形态） | master 会话；1.86 MB；闲置 4.61 天 | 会话对话记录（宿主状态账）；不含代码（代码工作已入 git） | 不适用 |
| `dad913a4-dbc1-428d-b49c-adb3dc20b5ba`「文档/规范/defaults 口径收口」 | session（已归档，乙档形态） | master 会话；1.78 MB；闲置 4.61 天 | 会话对话记录（宿主状态账）；不含代码（代码工作已入 git） | 不适用 |
| `f11b2b65-857d-470e-a736-eec0c6124583`「词表与文章条款」 | session（已归档，乙档形态） | master 会话；1.88 MB；闲置 4.61 天 | 会话对话记录（宿主状态账）；不含代码（代码工作已入 git） | 不适用 |
| `51819535-5ca7-4ab3-9204-433cccfe14d0`「测试证据链」 | session（已归档，乙档形态） | master 会话；1.96 MB；闲置 4.19 天 | 会话对话记录（宿主状态账）；不含代码（代码工作已入 git） | 不适用 |
| `61c5bdf7-a60f-4d36-9070-43bfec0594ab`「Feature admit command」 | session（已归档，乙档形态） | master 会话；1.40 MB；闲置 4.15 天 | 会话对话记录（宿主状态账）；不含代码（代码工作已入 git） | 不适用 |
| `b57b9bdb-ab9c-462e-9576-cdae1904d7e5`「未解决需求与问题统计」 | session（已归档，乙档形态） | master 会话；3.25 MB；闲置 3.96 天 | 会话对话记录（宿主状态账）；不含代码（代码工作已入 git） | 不适用 |
| `15a10362-48f3-4935-ac62-df50aa7bc6b7`「探讨aind自动更新与提交」 | session（已归档，乙档形态） | master 会话；0.35 MB；闲置 2.71 天 | 会话对话记录（宿主状态账）；不含代码（代码工作已入 git） | 不适用 |
| `a69a4f58-6d11-4ce0-a16b-cec9cbbc2cb5`「AINd Feature Admit Command」 | session（已归档，乙档形态） | master 会话；0.84 MB；闲置 2.65 天 | 会话对话记录（宿主状态账）；不含代码（代码工作已入 git） | 不适用 |
| `ff9db493-ffe9-4cb6-812a-648a929426cd`「项目审计能力探讨」 | session（已归档，乙档形态） | master 会话；2.54 MB；闲置 2.62 天 | 会话对话记录（宿主状态账）；不含代码（代码工作已入 git） | 不适用 |
| `aindops-feature-checker-consistency`（集群 ns） | k8s-ns（已合并派生残留，丙档） | 归属标注 `andops-ns-owner=feature/checker-consistency`；零工作负载（pods=0 / pvc=0 / jobs=0 / helm release=0） | ns 本身；无数据载体（PVC / release 0） | 是（归属分支已合并） |
| `aindops-feature-clear-open-workitems`（集群 ns） | k8s-ns（已合并派生残留，丙档） | 归属标注 `andops-ns-owner=feature/clear-open-workitems`；零工作负载（pods=0 / pvc=0 / jobs=0 / helm release=0） | ns 本身；无数据载体（PVC / release 0） | 是（归属分支已合并） |
| `aindops-feature-closeout-report-conformance`（集群 ns） | k8s-ns（已合并派生残留，丙档） | 归属标注 `andops-ns-owner=feature/closeout-report-conformance`；零工作负载（pods=0 / pvc=0 / jobs=0 / helm release=0） | ns 本身；无数据载体（PVC / release 0） | 是（归属分支已合并） |
| `aindops-feature-docs-norms-conformance`（集群 ns） | k8s-ns（已合并派生残留，丙档） | 归属标注 `andops-ns-owner=feature/docs-norms-conformance`；零工作负载（pods=0 / pvc=0 / jobs=0 / helm release=0） | ns 本身；无数据载体（PVC / release 0） | 是（归属分支已合并） |

- 乙档 = 已合并且内容可还原（批量清单 + **一次**授权）；甲档 = 含不可还原件或未合并（**逐对象**授权，走通道 3）；丙档 = 已合并派生残留（经标准入口显式指认）。
- 未列入本表：3 条幽灵会话（无目录，删除通道不可用）、3 条未过阈会话（idle < 2 天）、部署基准工作树、容器目录（见「异常 / 保留」）。

## 逐个归纳（主要内容 + 丢失清单 + 是否已被取代）

### 一、乙档 · 可还原已合并载体（5 棵）

| 对象 | 分支 | 尖端 SHA | 落后 master | 未跟踪件 | 判定 |
|---|---|---|---|---|---|
| `/root/.aindops/worktrees/andops/docs-norms-conformance`（72M） | `feature/docs-norms-conformance` | `3c3402a0c83c7b255771b8aa458500c263a237b9` | 314 | 0（仅忽略件） | 通道 2 |
| `/root/.aindops/worktrees/andops/feature/admission-trigger-signals`（72M） | `feature/admission-trigger-signals` | `e531e95afeda1ef6d003aaf4d282a35b71ed2572` | 312 | 21 件（可还原 21） | 通道 2 |
| `/root/.aindops/worktrees/andops/feature/checker-consistency`（72M） | `feature/checker-consistency` | `0b3994887155d1a8521a209e726d9de42bef867c` | 315 | 21 件（可还原 21） | 通道 2 |
| `/root/.aindops/worktrees/andops/feature/closeout-report-conformance`（72M） | `feature/closeout-report-conformance` | `aef1063321b2e323bc6014d22ab8d5b7eb9bac76` | 301 | 0（仅忽略件） | 通道 2 |
| `/root/.aindops/worktrees/andops/master-t2-20261210-133105`（75M） | `-` | `ebaa48989128fc5db54b6fde9993226282c693b8` | - | 36 件（可还原 36） | 通道 2 |

- 逐件取证：忽略件例外：`__pycache__/` 6 件（约 198–203 KB）/ 目录级 `git check-ignore -q -- skills/_shared/__pycache__/` 成立、目录内受跟踪文件 0、工具生成不承载人工改动（`safety-redlines.md` §三 判据① 例外三条件全满足）；非忽略未跟踪件全部命中 `blob-reachable`（同内容已由并分支入 master），**无不可还原内容** → 通道 2。
- 是否已被取代：**是**——三棵 feature 工作树的 checkout 分支尖端均 `merge-base --is-ancestor <分支> master` 成立（目标机 bare 仓实测），detached T2 树 HEAD `ebaa4898` 亦已入 master；内容全部在 master。

### 二、乙档 · 已合并孤儿分支（3 条，目标机 bare 仓）

| 对象 | 尖端 SHA | 落后 master | 尖端主题 | 判定 |
|---|---|---|---|---|
| `feature/converge-article-docs` | `70d673a88da1a0a7de4dda783b607f355b01afd2` | 675 | docs(lifecycle): C 表证据描述去指纹化（指纹由层证据绑定） | 已合并孤儿（无工作树承载）→ 乙档批量 |
| `feature/norm-gate-hygiene` | `026d9fd2ebb64b61a2d79b2b6cbcacec8c3d52f0` | 668 | test(qualify): static/shell-syntax 证据（fp 2f2973c0） | 已合并孤儿（无工作树承载）→ 乙档批量 |
| `feature/relocate-workbench-norm` | `92b1e5b4e512cfd4e6e3f8be245c11074987aae2` | 587 | qualify-evidence-c78f17e | 已合并孤儿（无工作树承载）→ 乙档批量 |

- 丢失清单：无（全部提交已在 master；删除后以尖端 SHA 为还原线索）。
- 是否已被取代：**是**（`merge-base --is-ancestor` 实测成立；均无工作树承载）。

### 三、甲档 · 含不可还原件的已合并载体（3 棵）

| 对象 | 分支 | 尖端 SHA | 落后 master | 未跟踪件 | 判定 |
|---|---|---|---|---|---|
| `/root/.aindops/worktrees/andops/2026.12.11-add-project-audit-system`（75M） | `feature/add-project-audit-system` | `b858755a1a3aa7971157ad2d4ef1456730189d34` | 112 | 12 件（可还原 10）；**不可还原 2 件** | 通道 3 |
| `/root/.aindops/worktrees/andops/feature/clear-open-workitems`（75M） | `feature/clear-open-workitems` | `1019dee8f1cebc830aa27b3467a81dfb5bbf2c14` | 165 | 36 件（可还原 27）；**不可还原 9 件** | 通道 3 |
| `/root/.aindops/worktrees/andops/feature/naming-term-convergence`（72M） | `feature/naming-term-convergence` | `be2d1ca87c44f1bca22a5f26b5d5b406aa2cbba4` | 318 | 21 件（可还原 17）；**不可还原 4 件** | 通道 3 |

- **丢失清单（删除即丢）**：
- **`/root/.aindops/worktrees/andops/2026.12.11-add-project-audit-system`**：2 件不可还原 → 删除即丢（清单）：
  - `dev-notes/feature/2026.12.11-add-project-audit-system/test-reports/latest/runs/20261211-210946-c406419/unit/aindops/junit.xml`（blob `8329bf71574c2b8f3f00d34c2050d9b6a741aee3`）
  - `dev-notes/feature/2026.12.11-add-project-audit-system/test-reports/latest/runs/20261211-210947-c406419/unit/cli/junit.xml`（blob `17e5f73f4ebd88953ff3e057f06614ed6152a136`）
- **`/root/.aindops/worktrees/andops/feature/clear-open-workitems`**：9 件不可还原 → 删除即丢（清单）：
  - `dev-notes/feature/2026.12.10-clear-open-workitems/test-reports/runs/20261210-132245-b5b5437/unit/aindops/junit.xml`（blob `38989fab4f678ea8b4c81092ca46dcee6c0db32d`）
  - `dev-notes/feature/2026.12.10-clear-open-workitems/test-reports/runs/20261210-132245-b5b5437/unit/cli/junit.xml`（blob `512bc0c9d5e6ff98fc7dddc579ef179e73b99073`）
  - `dev-notes/feature/2026.12.10-clear-open-workitems/test-reports/runs/20261210-132356-b5b5437/checks/check-core-snapshot/check-core-snapshot.json`（blob `53f3d3319a630b99ab52e550148b688d79c134b8`）
  - `dev-notes/feature/2026.12.10-clear-open-workitems/test-reports/runs/20261210-132356-b5b5437/checks/check-docs/check-docs.json`（blob `f287f25b96f035981aaffc44b42381aa0ef51ea1`）
  - `dev-notes/feature/2026.12.10-clear-open-workitems/test-reports/runs/20261210-132356-b5b5437/checks/check-norm-map/check-norm-map.json`（blob `5b496190f9b8692f45f57f0210d8faa2f980e605`）
  - `dev-notes/feature/2026.12.10-clear-open-workitems/test-reports/runs/20261210-132356-b5b5437/checks/check-norms/check-norms.json`（blob `54648db4e75a3efc0f8a026f2f1d770937b13091`）
  - `dev-notes/feature/2026.12.10-clear-open-workitems/test-reports/runs/20261210-132356-b5b5437/checks/check-skill-contracts/check-skill-contracts.json`（blob `065487480e93de3d233be39dffd8378765a24202`）
  - `dev-notes/feature/2026.12.10-clear-open-workitems/test-reports/runs/20261210-132356-b5b5437/checks/check-skill-copy-sync/check-skill-copy-sync.json`（blob `5e6e99fc81d7210840f95ead20b175fa16e9aecf`）
  - `dev-notes/feature/2026.12.10-clear-open-workitems/test-reports/runs/20261210-132356-b5b5437/checks/shell-syntax/shell-syntax.json`（blob `e4371a7b4c4d9c882032a179fd980ca0d87f5487`）
- **`/root/.aindops/worktrees/andops/feature/naming-term-convergence`**：4 件不可还原 → 删除即丢（清单）：
  - `dev-notes/feature/2026.12.09-naming-term-convergence/test-reports/runs/20261209-225000-e9b8e8c/unit/aindops/junit.xml`（blob `6c5bebab29860c902164ec57bf905ce569ae8d58`）
  - `dev-notes/feature/2026.12.09-naming-term-convergence/test-reports/runs/20261209-225000-e9b8e8c/unit/cli/junit.xml`（blob `a1d97be77ac2092f4b3536b2f65ac56d34fd9557`）
  - `dev-notes/feature/2026.12.09-naming-term-convergence/test-reports/runs/20261209-225117-e9b8e8c/checks/shell-syntax/shell-syntax.json`（blob `5b135f9eaf323eb85f2c22f8f37bec06d61714dc`）
  - `dev-notes/feature/2026.12.09-naming-term-convergence/test-reports/runs/20261209-225158-e9b8e8c/systest/aindops/suites.rc`（blob `53d568f107c606114d45a9aede60e4eb08d1ef29`）
- 是否已被取代：分支尖端已入 master（内容在主干）；但工作树内仍有**未入 git 的测试证据**（上列不可还原件）→ 不适用乙档，降**逐对象授权**、执行走通道 3（`path=authorized`）。

### 四、甲档 · 未合并孤儿分支（1 条）

- `feature/refine-ledger-typology` @ `8e2dc1894db3d41c0e9cf5741261de22143467f5`（目标机 bare 仓，无工作树承载）：尖端 1 个提交 `8e2dc189`「test(refine-ledger-typology): 收证 unit/aindops + unit/cli + checks/shell-syntax（指纹 09137d1 树）」，13 文件 / +271 行（测试证据收证）。
- 复验：`merge-base --is-ancestor feature/refine-ledger-typology master` **不成立**（未合并）；本地 `refs/remotes/origin/feature/refine-ledger-typology` 不存在 → 目标机 bare 仓为唯一已知副本。
- 丢失清单：**未入 master 的提交 1 个**及其 13 个文件（测试证据）；删除后不可由 git 还原。
- 是否已被取代：**否**（该收证提交未合并；其承载的 change 其余工作已在 master）。

### 五、乙档形态 · 已归档会话（21 条入批；另 3 条未过阈）

| 会话 | 标题 | 大小 | 闲置天数 | 删除结果 |
|---|---|---|---|---|
| `00b0cf41-1219-43d0-8a8a-5b13008e0b67` | 简化记忆文章系列规范立项 | 0.26 MB | 9.09 | 已删 |
| `185b31aa-0b5f-470f-a23f-4a4edee5655c` | /aind-workitem-register ## change 提名 | 0.30 MB | 7.81 | 已删 |
| `5164af6f-9ee9-42ac-96f0-4ac5f8ec42e3` | hello | 0.04 MB | 7.75 | 已删 |
| `3430066f-0400-4cff-b26c-9016347586d7` | 交付链与台账 | 2.11 MB | 6.75 | 已删 |
| `3afb36dc-daae-41a4-94c3-c6938923603c` | Tidy AI Development Environment | 0.68 MB | 6.74 | 已删 |
| `17378c7c-9cbc-4781-828a-d8425a491b96` | 会话生命周期与声明面 | 3.95 MB | 6.18 | 已删 |
| `29da8618-04a1-4479-a8dd-bcbf9f0f012f` | /openspec-explore 切换到 session-3359 | 0.19 MB | 5.94 | 已删 |
| `33592190-84f3-44ac-aa68-f09f29764bf8` | 盘点引擎与度量 | 5.65 MB | 5.84 | 已删 |
| `29310615-d6f9-4099-9c7c-888cdcc4d262` | Feature Admit Command | 0.90 MB | 5.77 | 已删 |
| `d734619b-2260-40ba-bc57-5591824d65d6` | 推荐三个可并行系列 | 1.80 MB | 4.86 | 已删 |
| `90858394-9ada-4c52-979d-820b38fc5ded` | AI Feature Admit Session | 1.47 MB | 4.71 | 已删 |
| `2007a2a0-1371-4e47-9846-23866cc66d76` | 准入判据与触发信号 | 1.85 MB | 4.61 | 已删 |
| `52a38f85-dca5-40fe-a9d5-468aa8cfe989` | 检查器与守卫一致性 | 1.86 MB | 4.61 | 已删 |
| `dad913a4-dbc1-428d-b49c-adb3dc20b5ba` | 文档/规范/defaults 口径收口 | 1.78 MB | 4.61 | 已删 |
| `f11b2b65-857d-470e-a736-eec0c6124583` | 词表与文章条款 | 1.88 MB | 4.61 | 已删 |
| `51819535-5ca7-4ab3-9204-433cccfe14d0` | 测试证据链 | 1.96 MB | 4.19 | 已删 |
| `61c5bdf7-a60f-4d36-9070-43bfec0594ab` | Feature admit command | 1.40 MB | 4.15 | 已删 |
| `b57b9bdb-ab9c-462e-9576-cdae1904d7e5` | 未解决需求与问题统计 | 3.25 MB | 3.96 | 已删 |
| `15a10362-48f3-4935-ac62-df50aa7bc6b7` | 探讨aind自动更新与提交 | 0.35 MB | 2.71 | 已删 |
| `a69a4f58-6d11-4ce0-a16b-cec9cbbc2cb5` | AINd Feature Admit Command | 0.84 MB | 2.65 | 已删 |
| `ff9db493-ffe9-4cb6-812a-648a929426cd` | 项目审计能力探讨 | 2.54 MB | 2.62 | 已删 |
| `d8fda88a-7994-4e76-84a0-14d570059a7f` | 审计能力迭代-v2 | 2.61 MB | 1.60 | 保留（idle < 2 天） |
| `b78033aa-f861-48d4-bf34-4e637f9ba7a9` | AIND Work Item Dispatch Command | 1.69 MB | 1.00 | 保留（idle < 2 天） |
| `1f888de4-9e49-47fd-be3d-2a852b47793f` | 测试数量与审计范围确认 | 2.66 MB | 0.65 | 保留（idle < 2 天） |

- 前置：全部 `archivedSessionIds` 命中且会话目录在场；均为 master 会话，代码工作随 master 提交入库（master 工作区无未入 git 的人工改动）→ 「代码工作已入 git」判定成立；**删除时刻 [必须] 复验实时 `idle` ≥ 2 天**（上表未过阈 3 条不入批，删除时再验一次）。
- 丢失清单：会话对话记录（宿主状态账）；不含代码 / 工作树 / 分支。

### 六、丙档 · 派生 ns（4 个，仅经标准入口）

| ns | 归属分支（`andops-ns-owner`） | 运行态取证 | 判定 |
|---|---|---|---|
| `aindops-feature-checker-consistency` | `feature/checker-consistency` | pods=0 / pvc=0 / jobs=0 / helm release=0（只读 kubectl 实测） | 归属分支已合并且在 bare 仓在场 → 派生残留 |
| `aindops-feature-clear-open-workitems` | `feature/clear-open-workitems` | pods=0 / pvc=0 / jobs=0 / helm release=0（只读 kubectl 实测） | 归属分支已合并且在 bare 仓在场 → 派生残留 |
| `aindops-feature-closeout-report-conformance` | `feature/closeout-report-conformance` | pods=0 / pvc=0 / jobs=0 / helm release=0（只读 kubectl 实测） | 归属分支已合并且在 bare 仓在场 → 派生残留 |
| `aindops-feature-docs-norms-conformance` | `feature/docs-norms-conformance` | pods=0 / pvc=0 / jobs=0 / helm release=0（只读 kubectl 实测） | 归属分支已合并且在 bare 仓在场 → 派生残留 |

- 丢失清单：ns 本身；零数据载体（PVC / helm release / pod 均为 0）。
- 回收形态：`recycle --env test --ns <ns> --branch <归属分支>`（目标机本地执行入口；幂等；[禁止] 直连集群变更）。
- 是否已被取代：**是**（归属分支已并入 master）。

### 七、不处置对象（说明）

- 3 条幽灵会话（`64ddc259` / `7d6abda0` / `7ece9a84`）：会话目录缺失，`delete_session` 无对象可作用 → `blocked-host`，保留（交下轮或宿主侧修复）。
- 3 条未过阈已归档会话（`d8fda88a` 1.6 天 / `b78033aa` 1.0 天 / `1f888de4` 0.6 天）：闲置复核门未过，不入批、不执行。
- 部署基准 `/root/.aindops/worktrees/andops/master`：固定 keep，[禁止] 触碰。
- 容器目录 `/root/.aindops/worktrees/andops/feature`：非注册目录、非六小节候选面（5 棵子工作树回收后将成为空目录，下轮 tidy 观测处置）。

## 人挑选 / 授权

| 对象 | 授权人 | 理由 | 档位 |
|---|---|---|---|
| 乙档 5 棵载体 | 会话用户（本次对话） | 回答「全部回收」——一次性授权本轮全部候选（乙档 5 棵可还原载体 + 3 条已合并孤儿分支 + 21 条已归档会话；甲档 3 棵含不可还原件载体 + 1 条未合并孤儿分支；丙档 4 个派生 ns） | 甲 / 乙 / 丙 |
| 乙档 3 条已合并孤儿分支 | 会话用户（本次对话） | 回答「全部回收」——一次性授权本轮全部候选（乙档 5 棵可还原载体 + 3 条已合并孤儿分支 + 21 条已归档会话；甲档 3 棵含不可还原件载体 + 1 条未合并孤儿分支；丙档 4 个派生 ns） | 甲 / 乙 / 丙 |
| 甲档 3 棵含不可还原件载体 | 会话用户（本次对话） | 回答「全部回收」——一次性授权本轮全部候选（乙档 5 棵可还原载体 + 3 条已合并孤儿分支 + 21 条已归档会话；甲档 3 棵含不可还原件载体 + 1 条未合并孤儿分支；丙档 4 个派生 ns） | 甲 / 乙 / 丙 |
| 甲档 1 条未合并孤儿分支 | 会话用户（本次对话） | 回答「全部回收」——一次性授权本轮全部候选（乙档 5 棵可还原载体 + 3 条已合并孤儿分支 + 21 条已归档会话；甲档 3 棵含不可还原件载体 + 1 条未合并孤儿分支；丙档 4 个派生 ns） | 甲 / 乙 / 丙 |
| 乙档形态 21 条已归档会话 | 会话用户（本次对话） | 回答「全部回收」——一次性授权本轮全部候选（乙档 5 棵可还原载体 + 3 条已合并孤儿分支 + 21 条已归档会话；甲档 3 棵含不可还原件载体 + 1 条未合并孤儿分支；丙档 4 个派生 ns） | 甲 / 乙 / 丙 |
| 丙档 4 个派生 ns | 会话用户（本次对话） | 回答「全部回收」——一次性授权本轮全部候选（乙档 5 棵可还原载体 + 3 条已合并孤儿分支 + 21 条已归档会话；甲档 3 棵含不可还原件载体 + 1 条未合并孤儿分支；丙档 4 个派生 ns） | 甲 / 乙 / 丙 |

- 授权形态：乙档 = 批量清单 + **一次**授权；甲档 = **逐对象**（对象 + 理由）；丙档 = 批量清单 + 一次授权（经入口）。未授权对象 [必须] 保留。

## 逐对象复验

| 对象 | 复验结果 | 结果 | 备注 |
|---|---|---|---|
| 已合并孤儿分支（3 条） | 一致（实时） | 可删 | for-each-ref 存在、尖端 SHA 未变、ancestor 成立、无 upstream |
| 已归档会话（21 条） | 一致（实时） | 可删 | archivedSessionIds 命中 + 目录在场 + 删除时刻 idle ≥ 2 天逐条复验通过；未过阈 3 条拒收 |
| 未合并孤儿分支（1 条） | 一致（实时） | 可删（甲档授权） | refine-ledger-typology NOT-ANCESTOR 复验一致；唯一未合并提交 8e2dc189 |
| 派生 ns（4 个） | 一致（实时） | 可删（经入口） | ns 仍在、andops-ns-owner 标注与报告归属分支一致、零运行态（pods/pvc/jobs/helm=0） |
| 载体（8 棵） | 一致（实时） | 可删 | git worktree list / HEAD / 分支 ref / merge-base --is-ancestor 逐条复验与报告一致；工作树脏面与通道判定一致 |

## 删除结果

| 对象 | 复验结果 | 结果 | 备注 |
|---|---|---|---|
| /root/.aindops/worktrees/andops/2026.12.11-add-project-audit-system | 一致 | 已删 | 四态=已回收；path=authorized；12 件未跟踪（含 2 件不可还原）经授权清理后 worktree remove（无 --force）；分支 feature/add-project-audit-system 同批 -d 已回收 |
| /root/.aindops/worktrees/andops/docs-norms-conformance | 一致 | 已删 | 四态=已回收；path=whitelist（仅 __pycache__/ 6 件忽略件例外）；分支同批 -d 已回收 |
| /root/.aindops/worktrees/andops/feature | 一致 | 保留 | 容器目录（非注册、非六小节候选面）；5 棵子工作树回收后已成为空目录，下轮 tidy 观测处置 |
| /root/.aindops/worktrees/andops/feature/admission-trigger-signals | 一致 | 已删 | 四态=已回收；path=whitelist（21 件 blob-reachable + 忽略件例外）；分支同批 -d 已回收 |
| /root/.aindops/worktrees/andops/feature/checker-consistency | 一致 | 已删 | 四态=已回收；path=whitelist（21 件 blob-reachable）；分支同批 -d 已回收 |
| /root/.aindops/worktrees/andops/feature/clear-open-workitems | 一致 | 已删 | 四态=已回收；path=authorized（36 件含 9 件不可还原）；分支同批 -d 已回收 |
| /root/.aindops/worktrees/andops/feature/closeout-report-conformance | 一致 | 已删 | 四态=已回收；path=whitelist（仅忽略件例外）；分支同批 -d 已回收 |
| /root/.aindops/worktrees/andops/feature/naming-term-convergence | 一致 | 已删 | 四态=已回收；path=authorized（21 件含 4 件不可还原）；分支同批 -d 已回收 |
| /root/.aindops/worktrees/andops/master | 一致 | 保留 | 部署基准（master checkout），固定 keep；[禁止] 触碰 |
| /root/.aindops/worktrees/andops/master-t2-20261210-133105 | 一致 | 已删 | 四态=已回收；path=whitelist（36 件 blob-reachable）；detached 无分支成员 |
| aindops-feature-checker-consistency | 一致 | 已删 | 四态=已回收；入口 recycle 已回收=1；删除并复核消失 |
| aindops-feature-clear-open-workitems | 一致 | 已删 | 四态=已回收；入口 recycle 已回收=1；删除并复核消失 |
| aindops-feature-closeout-report-conformance | 一致 | 已删 | 四态=已回收；入口 recycle 已回收=1；删除并复核消失 |
| aindops-feature-docs-norms-conformance | 一致 | 已删 | 四态=已回收；入口 recycle 已回收=1；删除并复核消失 |
| feature/add-project-audit-system | 一致 | 已删 | 四态=已回收；乙档 -d（无 upstream 误拒）；尖端 b858755a 已入 master |
| feature/admission-trigger-signals | 一致 | 已删 | 四态=已回收；-d；尖端 e531e95a 已入 master |
| feature/checker-consistency | 一致 | 已删 | 四态=已回收；-d；尖端 0b399488 已入 master |
| feature/clear-open-workitems | 一致 | 已删 | 四态=已回收；-d；尖端 1019dee8 已入 master |
| feature/closeout-report-conformance | 一致 | 已删 | 四态=已回收；-d；尖端 aef10633 已入 master |
| feature/converge-article-docs | 一致 | 已删 | 四态=已回收；乙档 -d；尖端 70d673a8 已入 master（SHA 留档） |
| feature/docs-norms-conformance | 一致 | 已删 | 四态=已回收；-d；尖端 3c3402a0 已入 master |
| feature/naming-term-convergence | 一致 | 已删 | 四态=已回收；-d；尖端 be2d1ca8 已入 master |
| feature/norm-gate-hygiene | 一致 | 已删 | 四态=已回收；乙档 -d；尖端 026d9fd2 已入 master |
| feature/refine-ledger-typology | 一致 | 已删 | 四态=已回收；甲档逐对象授权 → -D；尖端 8e2dc189（13 文件 / +271 行）为已授权丢失内容 |
| feature/relocate-workbench-norm | 一致 | 已删 | 四态=已回收；乙档 -d；尖端 92b1e5b4 已入 master |
| session-00b0cf41-1219-43d0-8a8a-5b13008e0b67 | 一致（idle 9.09d） | 已删 | delete_session 回执：directory/cache removed + workspace detached + archive unarchived；idle 复验 ≥ 2 天 |
| session-15a10362-48f3-4935-ac62-df50aa7bc6b7 | 一致（idle 2.71d） | 已删 | delete_session 回执：session-directory/projection-cache removed + workspace-accounting detached + archive unarchived；删除时刻 idle 复验 ≥ 2 天 |
| session-17378c7c-9cbc-4781-828a-d8425a491b96 | 一致（idle 6.18d） | 已删 | delete_session 回执：session-directory/projection-cache removed + workspace-accounting detached + archive unarchived；删除时刻 idle 复验 ≥ 2 天 |
| session-185b31aa-0b5f-470f-a23f-4a4edee5655c | 一致（idle 7.81d） | 已删 | 同上；idle 复验 ≥ 2 天 |
| session-1f888de4-9e49-47fd-be3d-2a852b47793f | 不一致（idle 0.65d < 2） | 保留 | 闲置复核门未过（idle < 2 天）→ 拒收（blocked-human），保留交人判；不计异常 |
| session-2007a2a0-1371-4e47-9846-23866cc66d76 | 一致（idle 4.61d） | 已删 | delete_session 回执：session-directory/projection-cache removed + workspace-accounting detached + archive unarchived；删除时刻 idle 复验 ≥ 2 天 |
| session-29310615-d6f9-4099-9c7c-888cdcc4d262 | 一致（idle 5.77d） | 已删 | delete_session 回执：session-directory/projection-cache removed + workspace-accounting detached + archive unarchived；删除时刻 idle 复验 ≥ 2 天 |
| session-29da8618-04a1-4479-a8dd-bcbf9f0f012f | 一致（idle 5.94d） | 已删 | delete_session 回执：session-directory/projection-cache removed + workspace-accounting detached + archive unarchived；删除时刻 idle 复验 ≥ 2 天 |
| session-33592190-84f3-44ac-aa68-f09f29764bf8 | 一致（idle 5.84d） | 已删 | delete_session 回执：session-directory/projection-cache removed + workspace-accounting detached + archive unarchived；删除时刻 idle 复验 ≥ 2 天 |
| session-3430066f-0400-4cff-b26c-9016347586d7 | 一致（idle 6.75d） | 已删 | delete_session 回执：session-directory/projection-cache removed + workspace-accounting detached + archive unarchived；删除时刻 idle 复验 ≥ 2 天 |
| session-3afb36dc-daae-41a4-94c3-c6938923603c | 一致（idle 6.74d） | 已删 | delete_session 回执：session-directory/projection-cache removed + workspace-accounting detached + archive unarchived；删除时刻 idle 复验 ≥ 2 天 |
| session-5164af6f-9ee9-42ac-96f0-4ac5f8ec42e3 | 一致（idle 7.75d） | 已删 | delete_session 回执：session-directory/projection-cache removed + workspace-accounting detached + archive unarchived；删除时刻 idle 复验 ≥ 2 天 |
| session-51819535-5ca7-4ab3-9204-433cccfe14d0 | 一致（idle 4.19d） | 已删 | delete_session 回执：session-directory/projection-cache removed + workspace-accounting detached + archive unarchived；删除时刻 idle 复验 ≥ 2 天 |
| session-52a38f85-dca5-40fe-a9d5-468aa8cfe989 | 一致（idle 4.61d） | 已删 | delete_session 回执：session-directory/projection-cache removed + workspace-accounting detached + archive unarchived；删除时刻 idle 复验 ≥ 2 天 |
| session-61c5bdf7-a60f-4d36-9070-43bfec0594ab | 一致（idle 4.15d） | 已删 | delete_session 回执：session-directory/projection-cache removed + workspace-accounting detached + archive unarchived；删除时刻 idle 复验 ≥ 2 天 |
| session-64ddc259-1712-483e-907b-68ae9d4cbda4 | 不一致（会话目录缺失） | 保留 | 幽灵会话：无删除通道（blocked-host），保留 |
| session-7d6abda0-75f1-4143-8ffc-e30aca5d8a93 | 不一致（会话目录缺失） | 保留 | 幽灵会话：会话目录缺失（session_dir_present=false）→ 无删除通道（blocked-host），保留交人判 |
| session-7ece9a84-f391-4f7a-a91f-304904c78ea6 | 不一致（会话目录缺失） | 保留 | 幽灵会话：会话目录缺失（session_dir_present=false）→ 无删除通道（blocked-host），保留交人判 |
| session-90858394-9ada-4c52-979d-820b38fc5ded | 一致（idle 4.71d） | 已删 | delete_session 回执：session-directory/projection-cache removed + workspace-accounting detached + archive unarchived；删除时刻 idle 复验 ≥ 2 天 |
| session-a69a4f58-6d11-4ce0-a16b-cec9cbbc2cb5 | 一致（idle 2.65d） | 已删 | delete_session 回执：session-directory/projection-cache removed + workspace-accounting detached + archive unarchived；删除时刻 idle 复验 ≥ 2 天 |
| session-b57b9bdb-ab9c-462e-9576-cdae1904d7e5 | 一致（idle 3.96d） | 已删 | delete_session 回执：session-directory/projection-cache removed + workspace-accounting detached + archive unarchived；删除时刻 idle 复验 ≥ 2 天 |
| session-b78033aa-f861-48d4-bf34-4e637f9ba7a9 | 不一致（idle 1.00d < 2） | 保留 | 闲置复核门未过（idle < 2 天）→ 拒收（blocked-human），保留交人判；不计异常 |
| session-d734619b-2260-40ba-bc57-5591824d65d6 | 一致（idle 4.86d） | 已删 | delete_session 回执：session-directory/projection-cache removed + workspace-accounting detached + archive unarchived；删除时刻 idle 复验 ≥ 2 天 |
| session-d8fda88a-7994-4e76-84a0-14d570059a7f | 不一致（idle 1.60d < 2） | 保留 | 闲置复核门未过 → 拒收（blocked-human），保留交人判；不计异常 |
| session-dad913a4-dbc1-428d-b49c-adb3dc20b5ba | 一致（idle 4.61d） | 已删 | delete_session 回执：session-directory/projection-cache removed + workspace-accounting detached + archive unarchived；删除时刻 idle 复验 ≥ 2 天 |
| session-f11b2b65-857d-470e-a736-eec0c6124583 | 一致（idle 4.61d） | 已删 | delete_session 回执：session-directory/projection-cache removed + workspace-accounting detached + archive unarchived；删除时刻 idle 复验 ≥ 2 天 |
| session-ff9db493-ffe9-4cb6-812a-648a929426cd | 一致（idle 2.62d） | 已删 | delete_session 回执：session-directory/projection-cache removed + workspace-accounting detached + archive unarchived；删除时刻 idle 复验 ≥ 2 天 |

## 异常

| 停止点 | 原因 |
|---|---|
| 幽灵会话（3 条） | 会话目录缺失（`session_dir_present=false`）→ 无删除通道，记 `blocked-host` 保留；不以目录缺失自证会话不存在 |
| 已归档会话闲置门 | `d8fda88a` / `b78033aa` / `1f888de4` 实时 idle < 2 天 → 不入批、拒收（`blocked-human`），保留交人判，不计异常 |
| 容器目录 `feature/` | 非六小节候选面（未被 `git worktree list` 注册）；[禁止] 本 skill 自行扩展候选面，保留待下轮 tidy |
| 目标机 bare 仓 | 无 remote-tracking ref（`origin/*` 不可得）；未合并孤儿的远端副本存在性不可观测 → 按最保守丢失清单记录 |
| stash 候选 | 治理报告 `stashes_source` target 面 `unobserved:git-failed:stash-log` → 本类候选为空（不阻断） |
| 报告体例校验 | `check_report_schema.py --type discard` 对 `档位（profile）=apply` 报「取值非法」（检查器闭集未覆盖 `report-contract.md` §三）→ 假红；7 必填节 / 节序 / 非空面 0 finding；与 tidy 轮同一条，建议并入台账观察项（未在本轮登记） |
| 目标机基线 | bare master `f6faca1a` 落后本地 master `0de6d91b`；本轮全部 ancestor 判定均对 bare master 成立 → 无需先做基线对齐（前后 SHA 留痕于复验节） |

## 证据附录（逐件取证清单 · 通道 2 / 3）

> 取证方式：目标机 `git -C <worktree> hash-object` 逐件取 blob → 本地 master 对象库 `git rev-list --objects --all` 对拍（read-only）。`proof` 取值闭集 `same-path-equal` / `blob-reachable`；本表全部为 `blob-reachable`；忽略件按 `safety-redlines.md` §三 判据① 例外记。

### `/root/.aindops/worktrees/andops/2026.12.11-add-project-audit-system`（通道 3）

| path | blob | proof | 可达 |
|---|---|---|---|
| `dev-notes/feature/2026.12.11-add-project-audit-system/test-reports/latest/latest/unit/aindops/.handle` | `e69de29bb2d1d6434b8b29ae775ad8c2e48c5391` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.11-add-project-audit-system/test-reports/latest/latest/unit/aindops/report.md` | `2591b7fd667cccf4c4b223d5732aac5b9e01df14` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.11-add-project-audit-system/test-reports/latest/latest/unit/aindops/summary.json` | `1d91a9872b0d1e66c4032c04d0c3e5103f8ed4ed` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.11-add-project-audit-system/test-reports/latest/latest/unit/cli/.handle` | `e69de29bb2d1d6434b8b29ae775ad8c2e48c5391` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.11-add-project-audit-system/test-reports/latest/latest/unit/cli/report.md` | `0604f6cec8bac93b52d8eaa789db52a9fb79241c` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.11-add-project-audit-system/test-reports/latest/latest/unit/cli/summary.json` | `0e6277fcfe67b982ae17072b1f8ce3f86952bb6d` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.11-add-project-audit-system/test-reports/latest/runs/20261211-210946-c406419/unit/aindops/junit.xml` | `8329bf71574c2b8f3f00d34c2050d9b6a741aee3` | 不可还原 | 否 |
| `dev-notes/feature/2026.12.11-add-project-audit-system/test-reports/latest/runs/20261211-210946-c406419/unit/aindops/rc.txt` | `178421975c6f5cf5a63972cb8b02f02f7e1d1c57` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.11-add-project-audit-system/test-reports/latest/runs/20261211-210946-c406419/unit/aindops/summary.json` | `1d91a9872b0d1e66c4032c04d0c3e5103f8ed4ed` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.11-add-project-audit-system/test-reports/latest/runs/20261211-210947-c406419/unit/cli/junit.xml` | `17e5f73f4ebd88953ff3e057f06614ed6152a136` | 不可还原 | 否 |
| `dev-notes/feature/2026.12.11-add-project-audit-system/test-reports/latest/runs/20261211-210947-c406419/unit/cli/rc.txt` | `178421975c6f5cf5a63972cb8b02f02f7e1d1c57` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.11-add-project-audit-system/test-reports/latest/runs/20261211-210947-c406419/unit/cli/summary.json` | `0e6277fcfe67b982ae17072b1f8ce3f86952bb6d` | blob-reachable | 是 |
| `skills/_shared/__pycache__/data_plane.cpython-314.pyc` | `e0955b08f08c069e0bcd1c74b1dc6109ba211d1f` | 忽略件（例外） | —（例外） |
| `skills/_shared/__pycache__/declaration_root.cpython-314.pyc` | `8ce5cce4768e08741e2d26291de8c2255c300e28` | 忽略件（例外） | —（例外） |
| `skills/_shared/__pycache__/repo_root.cpython-314.pyc` | `fef0bb38049a1393e6c3bbdd9df107f535871107` | 忽略件（例外） | —（例外） |
| `skills/_shared/__pycache__/dev_notes_layout.cpython-314.pyc` | `925d1c3fe519e168e4ca11d6308b59cdf626c2fe` | 忽略件（例外） | —（例外） |
| `skills/_shared/__pycache__/worktree_branch_changes.cpython-314.pyc` | `8aa1ec5033c5f782b0b3a68649a22dd912bd2af1` | 忽略件（例外） | —（例外） |
| `skills/_shared/__pycache__/worktree_merge_check.cpython-314.pyc` | `43d92275e74cec5c0dbed5961eb43ea532504280` | 忽略件（例外） | —（例外） |

### `/root/.aindops/worktrees/andops/docs-norms-conformance`（通道 2）

| path | blob | proof | 可达 |
|---|---|---|---|
| `skills/_shared/__pycache__/data_plane.cpython-314.pyc` | `bebdcb043f0dd2d65ef612dc6d9253fcd830f8a8` | 忽略件（例外） | —（例外） |
| `skills/_shared/__pycache__/declaration_root.cpython-314.pyc` | `ffbf048e9b76b8762051e49849a36c4473b0eb4c` | 忽略件（例外） | —（例外） |
| `skills/_shared/__pycache__/repo_root.cpython-314.pyc` | `a366327f94d26b61cb613a35a3fe064f8aaa511a` | 忽略件（例外） | —（例外） |
| `skills/_shared/__pycache__/dev_notes_layout.cpython-314.pyc` | `ab205614ab296a56c6e100b4472c45b4c80e3ccc` | 忽略件（例外） | —（例外） |
| `skills/_shared/__pycache__/worktree_branch_changes.cpython-314.pyc` | `bdbb339a4c37f2679ff0972f9d4dcbe66d5a6f69` | 忽略件（例外） | —（例外） |
| `skills/_shared/__pycache__/worktree_merge_check.cpython-314.pyc` | `f65a02aa71a89d35f7f5036c8b74ff15646ed91b` | 忽略件（例外） | —（例外） |

### `/root/.aindops/worktrees/andops/feature/admission-trigger-signals`（通道 2）

| path | blob | proof | 可达 |
|---|---|---|---|
| `dev-notes/feature/2026.12.09-admission-trigger-signals/test-reports/latest/checks/shell-syntax.json` | `ffdd17583a1af802753e708aa7f8fc190229f35c` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.09-admission-trigger-signals/test-reports/latest/e2e/report.md` | `02520a9c9c3f7d613818aac5fa7a5a925a1fb632` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.09-admission-trigger-signals/test-reports/latest/e2e/summary.json` | `3541fe428f3af86c3e5a9787f299030751e5ff63` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.09-admission-trigger-signals/test-reports/latest/systest/aindops/report.md` | `5cec1e0f511e97d6dac74c9964febef0673d34c1` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.09-admission-trigger-signals/test-reports/latest/systest/aindops/summary.json` | `fea8a06175ce4c9e185b0355b05a4c406940f876` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.09-admission-trigger-signals/test-reports/latest/unit/aindops/report.md` | `e439f9854fc44cc04bcc180662ec66e9a867eb77` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.09-admission-trigger-signals/test-reports/latest/unit/aindops/summary.json` | `98d832d278edcb563cafe4dc9d48a5f764261088` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.09-admission-trigger-signals/test-reports/latest/unit/cli/report.md` | `913a09c5f2db4c30c0708f3dd0274831eb3d339a` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.09-admission-trigger-signals/test-reports/latest/unit/cli/summary.json` | `58f6fa5c7bba5de2bd7aa0fa7a9fa9acafe0f4cf` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.09-admission-trigger-signals/test-reports/runs/20261209-224724-b776831/unit/aindops/junit.xml` | `9e4a3983f9094d9acba01910698a81def71ea034` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.09-admission-trigger-signals/test-reports/runs/20261209-224724-b776831/unit/aindops/rc.txt` | `178421975c6f5cf5a63972cb8b02f02f7e1d1c57` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.09-admission-trigger-signals/test-reports/runs/20261209-224724-b776831/unit/aindops/summary.json` | `98d832d278edcb563cafe4dc9d48a5f764261088` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.09-admission-trigger-signals/test-reports/runs/20261209-224724-b776831/unit/cli/junit.xml` | `d4a459217a8795ad9f35c41bdb073d515317723d` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.09-admission-trigger-signals/test-reports/runs/20261209-224724-b776831/unit/cli/rc.txt` | `178421975c6f5cf5a63972cb8b02f02f7e1d1c57` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.09-admission-trigger-signals/test-reports/runs/20261209-224724-b776831/unit/cli/summary.json` | `58f6fa5c7bba5de2bd7aa0fa7a9fa9acafe0f4cf` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.09-admission-trigger-signals/test-reports/runs/20261209-224853-b776831/checks/shell-syntax/shell-syntax.json` | `b0ef4768b112c954bcf00a69c25dd1006a2383c9` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.09-admission-trigger-signals/test-reports/runs/20261209-224853-b776831/checks/shell-syntax/shell-syntax.rc` | `3a7c69ceec6eb9189653e7ef35485183a0568060` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.09-admission-trigger-signals/test-reports/runs/20261209-224959-b776831/systest/aindops/rc.txt` | `178421975c6f5cf5a63972cb8b02f02f7e1d1c57` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.09-admission-trigger-signals/test-reports/runs/20261209-224959-b776831/systest/aindops/suites.rc` | `406b9beb800857c8968428ab9412de18578e1d11` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.09-admission-trigger-signals/test-reports/runs/20261209-224959-b776831/systest/aindops/summary.json` | `fea8a06175ce4c9e185b0355b05a4c406940f876` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.09-admission-trigger-signals/test-reports/runs/20261209-225251-b776831/e2e/summary.json` | `3541fe428f3af86c3e5a9787f299030751e5ff63` | blob-reachable | 是 |
| `skills/_shared/__pycache__/data_plane.cpython-314.pyc` | `3bca51f6968fef191048f2d293803b176bdda164` | 忽略件（例外） | —（例外） |
| `skills/_shared/__pycache__/declaration_root.cpython-314.pyc` | `c26125b3dc2233902ad3d31ef084f2b92ab898d3` | 忽略件（例外） | —（例外） |
| `skills/_shared/__pycache__/repo_root.cpython-314.pyc` | `0cab35bc7f20ba935173a0091abd1a6fc0d4d1cf` | 忽略件（例外） | —（例外） |
| `skills/_shared/__pycache__/dev_notes_layout.cpython-314.pyc` | `28f059a67275a3a65e2378e275a25450530b83d3` | 忽略件（例外） | —（例外） |
| `skills/_shared/__pycache__/worktree_branch_changes.cpython-314.pyc` | `3a895c7ad06f7a84238d26860897a1276db7a1f1` | 忽略件（例外） | —（例外） |
| `skills/_shared/__pycache__/worktree_merge_check.cpython-314.pyc` | `ae9750755e75c97a6aaf5f86807d417f69c53a7e` | 忽略件（例外） | —（例外） |

### `/root/.aindops/worktrees/andops/feature/checker-consistency`（通道 2）

| path | blob | proof | 可达 |
|---|---|---|---|
| `dev-notes/feature/2026.12.09-checker-consistency/test-reports/latest/checks/shell-syntax.json` | `b095bb7bbaaf686b1bfe7d611283ee8c7eb9e035` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.09-checker-consistency/test-reports/latest/systest/aindops/report.md` | `87f80d7e0a715b0b9e75c0d81028b5323329220d` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.09-checker-consistency/test-reports/latest/systest/aindops/summary.json` | `65ac261a5c89a62731b8e1bc1dcfe85ee3cfa738` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.09-checker-consistency/test-reports/latest/unit/aindops/report.md` | `70470a05717a5f3f3a655c87d2aae016b5d71493` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.09-checker-consistency/test-reports/latest/unit/aindops/summary.json` | `b4197eaac1e0dda887357f69b9ed1c076220cd94` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.09-checker-consistency/test-reports/latest/unit/cli/report.md` | `01ab27fe2e670e42b456d6eb9495284f0451135c` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.09-checker-consistency/test-reports/latest/unit/cli/summary.json` | `6f7fca84939efc51116b5ca5a46ca456a35a1acb` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.09-checker-consistency/test-reports/runs/20261209-223712-3371e71/unit/aindops/junit.xml` | `2d2a269d1979953c43a451fe9b2ad37b7894d38f` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.09-checker-consistency/test-reports/runs/20261209-223712-3371e71/unit/aindops/rc.txt` | `ae1886afbdff96cde14e9d6b8b067510c0948f2f` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.09-checker-consistency/test-reports/runs/20261209-223712-3371e71/unit/aindops/summary.json` | `06b9544267001e12afdfd90eea168e7d19d5607c` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.09-checker-consistency/test-reports/runs/20261209-224310-3bfec0a/unit/aindops/junit.xml` | `4915bb9457c9c05f5b04fae1697d2fc0bceb1371` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.09-checker-consistency/test-reports/runs/20261209-224310-3bfec0a/unit/aindops/rc.txt` | `178421975c6f5cf5a63972cb8b02f02f7e1d1c57` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.09-checker-consistency/test-reports/runs/20261209-224310-3bfec0a/unit/aindops/summary.json` | `b4197eaac1e0dda887357f69b9ed1c076220cd94` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.09-checker-consistency/test-reports/runs/20261209-224428-3bfec0a/checks/shell-syntax/shell-syntax.json` | `5871a4e7a1af639d8121108031d879f80f658a1f` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.09-checker-consistency/test-reports/runs/20261209-224428-3bfec0a/checks/shell-syntax/shell-syntax.rc` | `3a7c69ceec6eb9189653e7ef35485183a0568060` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.09-checker-consistency/test-reports/runs/20261209-224437-3bfec0a/systest/aindops/rc.txt` | `178421975c6f5cf5a63972cb8b02f02f7e1d1c57` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.09-checker-consistency/test-reports/runs/20261209-224437-3bfec0a/systest/aindops/suites.rc` | `af91efd6a1c03a8e82372913662872e2ad6ff1ae` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.09-checker-consistency/test-reports/runs/20261209-224437-3bfec0a/systest/aindops/summary.json` | `65ac261a5c89a62731b8e1bc1dcfe85ee3cfa738` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.09-checker-consistency/test-reports/runs/20261209-224725-3bfec0a/unit/cli/junit.xml` | `05131898150dcfc22b4e4e38bc85a2abc61d67f3` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.09-checker-consistency/test-reports/runs/20261209-224725-3bfec0a/unit/cli/rc.txt` | `178421975c6f5cf5a63972cb8b02f02f7e1d1c57` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.09-checker-consistency/test-reports/runs/20261209-224725-3bfec0a/unit/cli/summary.json` | `6f7fca84939efc51116b5ca5a46ca456a35a1acb` | blob-reachable | 是 |
| `skills/_shared/__pycache__/data_plane.cpython-314.pyc` | `a0788ca9e84f01c93eceae6c42d05f6b9c6091f5` | 忽略件（例外） | —（例外） |
| `skills/_shared/__pycache__/declaration_root.cpython-314.pyc` | `2f62a0bea5948d6320c32762b6b81cb0d7b71185` | 忽略件（例外） | —（例外） |
| `skills/_shared/__pycache__/repo_root.cpython-314.pyc` | `1ed2f3da5b91cd11dce40e555b4073edd5d64866` | 忽略件（例外） | —（例外） |
| `skills/_shared/__pycache__/dev_notes_layout.cpython-314.pyc` | `61606d3c6927f6cdd45caee6caf7dedccb523c1b` | 忽略件（例外） | —（例外） |
| `skills/_shared/__pycache__/worktree_branch_changes.cpython-314.pyc` | `84235414d1e4ec059a7fcce34acbad55b81e6159` | 忽略件（例外） | —（例外） |
| `skills/_shared/__pycache__/worktree_merge_check.cpython-314.pyc` | `fcb76532753a15f217910fb50fc4c2bffb1242a0` | 忽略件（例外） | —（例外） |

### `/root/.aindops/worktrees/andops/feature/clear-open-workitems`（通道 3）

| path | blob | proof | 可达 |
|---|---|---|---|
| `dev-notes/feature/2026.12.10-clear-open-workitems/test-reports/latest/checks/check-core-snapshot.json` | `b0f3dfc542abcebcb3dc1bf89c0cacbc5744bd54` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.10-clear-open-workitems/test-reports/latest/checks/check-docs.json` | `316d96aa776966360f7288e917e02d938fa1b0ad` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.10-clear-open-workitems/test-reports/latest/checks/check-norm-map.json` | `de193ed7d53d65edbf200701c1d50efa25662594` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.10-clear-open-workitems/test-reports/latest/checks/check-norms.json` | `ad50cb3f3be0225322ef4a5ef979ccf0e98f4e3f` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.10-clear-open-workitems/test-reports/latest/checks/check-skill-contracts.json` | `2e055513b6177e78b3fb253c1cde302b68aa40c4` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.10-clear-open-workitems/test-reports/latest/checks/check-skill-copy-sync.json` | `a85d12f5f9b0bbbf0fbaa9cf63220a22ccc7ce6c` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.10-clear-open-workitems/test-reports/latest/checks/shell-syntax.json` | `2f03ea2ba711ce71e7d77eb3901033c83e00d8a9` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.10-clear-open-workitems/test-reports/latest/systest/aindops/report.md` | `962605e0797500a474260ce52024dfd1011d9636` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.10-clear-open-workitems/test-reports/latest/systest/aindops/summary.json` | `61f464b9aee1679e9a009739a4c198f836a63b55` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.10-clear-open-workitems/test-reports/latest/unit/aindops/report.md` | `d671247210c888ed359f004531228da1b114ed3c` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.10-clear-open-workitems/test-reports/latest/unit/aindops/summary.json` | `80caab6411f51e98ec43dc96970ef5bd3850ec1e` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.10-clear-open-workitems/test-reports/latest/unit/cli/report.md` | `e373a2c13e0bdb05ad44998b9c6b365246940b91` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.10-clear-open-workitems/test-reports/latest/unit/cli/summary.json` | `74b83108e3969db289994c168335f9c537e2ab2f` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.10-clear-open-workitems/test-reports/runs/20261210-132245-b5b5437/unit/aindops/junit.xml` | `38989fab4f678ea8b4c81092ca46dcee6c0db32d` | 不可还原 | 否 |
| `dev-notes/feature/2026.12.10-clear-open-workitems/test-reports/runs/20261210-132245-b5b5437/unit/aindops/rc.txt` | `178421975c6f5cf5a63972cb8b02f02f7e1d1c57` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.10-clear-open-workitems/test-reports/runs/20261210-132245-b5b5437/unit/aindops/summary.json` | `80caab6411f51e98ec43dc96970ef5bd3850ec1e` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.10-clear-open-workitems/test-reports/runs/20261210-132245-b5b5437/unit/cli/junit.xml` | `512bc0c9d5e6ff98fc7dddc579ef179e73b99073` | 不可还原 | 否 |
| `dev-notes/feature/2026.12.10-clear-open-workitems/test-reports/runs/20261210-132245-b5b5437/unit/cli/rc.txt` | `178421975c6f5cf5a63972cb8b02f02f7e1d1c57` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.10-clear-open-workitems/test-reports/runs/20261210-132245-b5b5437/unit/cli/summary.json` | `74b83108e3969db289994c168335f9c537e2ab2f` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.10-clear-open-workitems/test-reports/runs/20261210-132339-b5b5437/systest/aindops/rc.txt` | `178421975c6f5cf5a63972cb8b02f02f7e1d1c57` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.10-clear-open-workitems/test-reports/runs/20261210-132339-b5b5437/systest/aindops/suites.rc` | `2f273dfa564f16a84f37d3d3d144b4ef6d8af687` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.10-clear-open-workitems/test-reports/runs/20261210-132339-b5b5437/systest/aindops/summary.json` | `61f464b9aee1679e9a009739a4c198f836a63b55` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.10-clear-open-workitems/test-reports/runs/20261210-132356-b5b5437/checks/check-core-snapshot/check-core-snapshot.json` | `53f3d3319a630b99ab52e550148b688d79c134b8` | 不可还原 | 否 |
| `dev-notes/feature/2026.12.10-clear-open-workitems/test-reports/runs/20261210-132356-b5b5437/checks/check-core-snapshot/check-core-snapshot.rc` | `3a7c69ceec6eb9189653e7ef35485183a0568060` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.10-clear-open-workitems/test-reports/runs/20261210-132356-b5b5437/checks/check-docs/check-docs.json` | `f287f25b96f035981aaffc44b42381aa0ef51ea1` | 不可还原 | 否 |
| `dev-notes/feature/2026.12.10-clear-open-workitems/test-reports/runs/20261210-132356-b5b5437/checks/check-docs/check-docs.rc` | `3a7c69ceec6eb9189653e7ef35485183a0568060` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.10-clear-open-workitems/test-reports/runs/20261210-132356-b5b5437/checks/check-norm-map/check-norm-map.json` | `5b496190f9b8692f45f57f0210d8faa2f980e605` | 不可还原 | 否 |
| `dev-notes/feature/2026.12.10-clear-open-workitems/test-reports/runs/20261210-132356-b5b5437/checks/check-norm-map/check-norm-map.rc` | `3a7c69ceec6eb9189653e7ef35485183a0568060` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.10-clear-open-workitems/test-reports/runs/20261210-132356-b5b5437/checks/check-norms/check-norms.json` | `54648db4e75a3efc0f8a026f2f1d770937b13091` | 不可还原 | 否 |
| `dev-notes/feature/2026.12.10-clear-open-workitems/test-reports/runs/20261210-132356-b5b5437/checks/check-norms/check-norms.rc` | `3a7c69ceec6eb9189653e7ef35485183a0568060` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.10-clear-open-workitems/test-reports/runs/20261210-132356-b5b5437/checks/check-skill-contracts/check-skill-contracts.json` | `065487480e93de3d233be39dffd8378765a24202` | 不可还原 | 否 |
| `dev-notes/feature/2026.12.10-clear-open-workitems/test-reports/runs/20261210-132356-b5b5437/checks/check-skill-contracts/check-skill-contracts.rc` | `3a7c69ceec6eb9189653e7ef35485183a0568060` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.10-clear-open-workitems/test-reports/runs/20261210-132356-b5b5437/checks/check-skill-copy-sync/check-skill-copy-sync.json` | `5e6e99fc81d7210840f95ead20b175fa16e9aecf` | 不可还原 | 否 |
| `dev-notes/feature/2026.12.10-clear-open-workitems/test-reports/runs/20261210-132356-b5b5437/checks/check-skill-copy-sync/check-skill-copy-sync.rc` | `3a7c69ceec6eb9189653e7ef35485183a0568060` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.10-clear-open-workitems/test-reports/runs/20261210-132356-b5b5437/checks/shell-syntax/shell-syntax.json` | `e4371a7b4c4d9c882032a179fd980ca0d87f5487` | 不可还原 | 否 |
| `dev-notes/feature/2026.12.10-clear-open-workitems/test-reports/runs/20261210-132356-b5b5437/checks/shell-syntax/shell-syntax.rc` | `3a7c69ceec6eb9189653e7ef35485183a0568060` | blob-reachable | 是 |
| `skills/_shared/__pycache__/data_plane.cpython-314.pyc` | `1bacb8ec28fbb1938c486d328198f4ae4c5b77bd` | 忽略件（例外） | —（例外） |
| `skills/_shared/__pycache__/declaration_root.cpython-314.pyc` | `c68f7928170fb9c5fd8ee9853fa6c17bb3e5e3c8` | 忽略件（例外） | —（例外） |
| `skills/_shared/__pycache__/repo_root.cpython-314.pyc` | `a8a09719fcc08ee457e34704179ebebd089a6368` | 忽略件（例外） | —（例外） |
| `skills/_shared/__pycache__/dev_notes_layout.cpython-314.pyc` | `d802c6d0fb57e811211bbe1c01c80c321bbc2ab5` | 忽略件（例外） | —（例外） |
| `skills/_shared/__pycache__/worktree_branch_changes.cpython-314.pyc` | `aef7ad2e6fd38036b107ae70fa136644e3cbe305` | 忽略件（例外） | —（例外） |
| `skills/_shared/__pycache__/worktree_merge_check.cpython-314.pyc` | `d0e55a9bebecc3c352b8355d5364af43c6844ba6` | 忽略件（例外） | —（例外） |

### `/root/.aindops/worktrees/andops/feature/closeout-report-conformance`（通道 2）

| path | blob | proof | 可达 |
|---|---|---|---|
| `skills/_shared/__pycache__/data_plane.cpython-314.pyc` | `cf0b24d433a7040b75abdb03567456b1f3727514` | 忽略件（例外） | —（例外） |
| `skills/_shared/__pycache__/declaration_root.cpython-314.pyc` | `98e02d4cb56e2fb8539da6df44e9e7b23ef0b192` | 忽略件（例外） | —（例外） |
| `skills/_shared/__pycache__/repo_root.cpython-314.pyc` | `3eb8dd2831a7c1d4d54f76dd5ec8b0fcff94b96b` | 忽略件（例外） | —（例外） |
| `skills/_shared/__pycache__/dev_notes_layout.cpython-314.pyc` | `9117746aedd23d4301bcf4e7890cdbaa743ad2e4` | 忽略件（例外） | —（例外） |
| `skills/_shared/__pycache__/worktree_branch_changes.cpython-314.pyc` | `7ab7123a286215835ddf5ea7fcc26f7eb9e91b15` | 忽略件（例外） | —（例外） |
| `skills/_shared/__pycache__/worktree_merge_check.cpython-314.pyc` | `a483151c1e23201e5683384e41792c270ddfb0c0` | 忽略件（例外） | —（例外） |

### `/root/.aindops/worktrees/andops/feature/naming-term-convergence`（通道 3）

| path | blob | proof | 可达 |
|---|---|---|---|
| `dev-notes/feature/2026.12.09-naming-term-convergence/test-reports/latest/checks/shell-syntax.json` | `1f95c7511905693b2db34c25da47933b26d5d845` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.09-naming-term-convergence/test-reports/latest/e2e/report.md` | `456564f4393f247d5f080e2181110b1ffb9987dc` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.09-naming-term-convergence/test-reports/latest/e2e/summary.json` | `31e273fdc96d77915e41f9f641c0205976e31824` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.09-naming-term-convergence/test-reports/latest/systest/aindops/report.md` | `f9afbed84d7b1d99c3ad09321dbac821540a32ae` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.09-naming-term-convergence/test-reports/latest/systest/aindops/summary.json` | `b281a92913652c81fece6f5673dab616051b84ec` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.09-naming-term-convergence/test-reports/latest/unit/aindops/report.md` | `a96d27f34757270c31498f9ea5c3fe4f5cc6fcfe` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.09-naming-term-convergence/test-reports/latest/unit/aindops/summary.json` | `cebcaab5a25518321898ffb2d4d5a8801e75e726` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.09-naming-term-convergence/test-reports/latest/unit/cli/report.md` | `48a69d48bacfb6504bda18f266e8cadbfee9dab3` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.09-naming-term-convergence/test-reports/latest/unit/cli/summary.json` | `417c8fc2156538debafa004cf66d2f87381d7818` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.09-naming-term-convergence/test-reports/runs/20261209-225000-e9b8e8c/unit/aindops/junit.xml` | `6c5bebab29860c902164ec57bf905ce569ae8d58` | 不可还原 | 否 |
| `dev-notes/feature/2026.12.09-naming-term-convergence/test-reports/runs/20261209-225000-e9b8e8c/unit/aindops/rc.txt` | `178421975c6f5cf5a63972cb8b02f02f7e1d1c57` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.09-naming-term-convergence/test-reports/runs/20261209-225000-e9b8e8c/unit/aindops/summary.json` | `cebcaab5a25518321898ffb2d4d5a8801e75e726` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.09-naming-term-convergence/test-reports/runs/20261209-225000-e9b8e8c/unit/cli/junit.xml` | `a1d97be77ac2092f4b3536b2f65ac56d34fd9557` | 不可还原 | 否 |
| `dev-notes/feature/2026.12.09-naming-term-convergence/test-reports/runs/20261209-225000-e9b8e8c/unit/cli/rc.txt` | `178421975c6f5cf5a63972cb8b02f02f7e1d1c57` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.09-naming-term-convergence/test-reports/runs/20261209-225000-e9b8e8c/unit/cli/summary.json` | `417c8fc2156538debafa004cf66d2f87381d7818` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.09-naming-term-convergence/test-reports/runs/20261209-225117-e9b8e8c/checks/shell-syntax/shell-syntax.json` | `5b135f9eaf323eb85f2c22f8f37bec06d61714dc` | 不可还原 | 否 |
| `dev-notes/feature/2026.12.09-naming-term-convergence/test-reports/runs/20261209-225117-e9b8e8c/checks/shell-syntax/shell-syntax.rc` | `3a7c69ceec6eb9189653e7ef35485183a0568060` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.09-naming-term-convergence/test-reports/runs/20261209-225158-e9b8e8c/systest/aindops/rc.txt` | `178421975c6f5cf5a63972cb8b02f02f7e1d1c57` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.09-naming-term-convergence/test-reports/runs/20261209-225158-e9b8e8c/systest/aindops/suites.rc` | `53d568f107c606114d45a9aede60e4eb08d1ef29` | 不可还原 | 否 |
| `dev-notes/feature/2026.12.09-naming-term-convergence/test-reports/runs/20261209-225158-e9b8e8c/systest/aindops/summary.json` | `b281a92913652c81fece6f5673dab616051b84ec` | blob-reachable | 是 |
| `dev-notes/feature/2026.12.09-naming-term-convergence/test-reports/runs/20261209-225452-e9b8e8c/e2e/summary.json` | `31e273fdc96d77915e41f9f641c0205976e31824` | blob-reachable | 是 |
| `skills/_shared/__pycache__/data_plane.cpython-314.pyc` | `8e93392937f758c15ea689d2143d2ee58c742bbe` | 忽略件（例外） | —（例外） |
| `skills/_shared/__pycache__/declaration_root.cpython-314.pyc` | `02653bc714e8b08198057ecf340aaf22ff333db0` | 忽略件（例外） | —（例外） |
| `skills/_shared/__pycache__/repo_root.cpython-314.pyc` | `34be5c663c606e70a72acf5b7c27272f6da55480` | 忽略件（例外） | —（例外） |
| `skills/_shared/__pycache__/dev_notes_layout.cpython-314.pyc` | `9b6c01acd6e8acc0f4c8f0dea0f093ea8a835792` | 忽略件（例外） | —（例外） |
| `skills/_shared/__pycache__/worktree_branch_changes.cpython-314.pyc` | `1c39b9bb7ea1a971c34b9cf3c53ba40688300794` | 忽略件（例外） | —（例外） |
| `skills/_shared/__pycache__/worktree_merge_check.cpython-314.pyc` | `aaebd360f17034d7b760b28ad5af00a3cb99aec1` | 忽略件（例外） | —（例外） |

### `/root/.aindops/worktrees/andops/master-t2-20261210-133105`（通道 2）

| path | blob | proof | 可达 |
|---|---|---|---|
| `dev-notes/governance/T2-20261210-133105/evidence/checks/check-core-snapshot.json` | `a8fca7f5f29960aa616f8fe8f0263d7979403812` | blob-reachable | 是 |
| `dev-notes/governance/T2-20261210-133105/evidence/checks/check-docs.json` | `1e1396705f84ca24239807b3d15681ccd336b7f0` | blob-reachable | 是 |
| `dev-notes/governance/T2-20261210-133105/evidence/checks/check-norm-map.json` | `b38a8e9feb58e8fb8e4d4aa1c689279483cb2a1f` | blob-reachable | 是 |
| `dev-notes/governance/T2-20261210-133105/evidence/checks/check-norms.json` | `43491cefd640a63264a86e16e365347e940d5b33` | blob-reachable | 是 |
| `dev-notes/governance/T2-20261210-133105/evidence/checks/check-skill-contracts.json` | `4e734e7f265d0ea7aa7b7a3bc26e4025aeaec3ff` | blob-reachable | 是 |
| `dev-notes/governance/T2-20261210-133105/evidence/checks/check-skill-copy-sync.json` | `3cbea8538190d39b58e7d57676d1b94bdbb847d8` | blob-reachable | 是 |
| `dev-notes/governance/T2-20261210-133105/evidence/checks/shell-syntax.json` | `749c6d8229b8e3780becef012f38dcca716c1cc9` | blob-reachable | 是 |
| `dev-notes/governance/T2-20261210-133105/evidence/runs/20261210-133106-0fdb658/unit/aindops/junit.xml` | `ffae9faee7711295c5108e264d7e798e95ff63d4` | blob-reachable | 是 |
| `dev-notes/governance/T2-20261210-133105/evidence/runs/20261210-133106-0fdb658/unit/aindops/rc.txt` | `178421975c6f5cf5a63972cb8b02f02f7e1d1c57` | blob-reachable | 是 |
| `dev-notes/governance/T2-20261210-133105/evidence/runs/20261210-133106-0fdb658/unit/aindops/summary.json` | `fa210ea2bed984f75273ba68ee53809fd19a0538` | blob-reachable | 是 |
| `dev-notes/governance/T2-20261210-133105/evidence/runs/20261210-133106-0fdb658/unit/cli/junit.xml` | `d5d1bb2d4c6304484880a381d188a3c9f18d9d1e` | blob-reachable | 是 |
| `dev-notes/governance/T2-20261210-133105/evidence/runs/20261210-133106-0fdb658/unit/cli/rc.txt` | `178421975c6f5cf5a63972cb8b02f02f7e1d1c57` | blob-reachable | 是 |
| `dev-notes/governance/T2-20261210-133105/evidence/runs/20261210-133106-0fdb658/unit/cli/summary.json` | `875099d67d0dae40a5aed277053aa6515eb44c46` | blob-reachable | 是 |
| `dev-notes/governance/T2-20261210-133105/evidence/runs/20261210-133159-0fdb658/systest/aindops/rc.txt` | `178421975c6f5cf5a63972cb8b02f02f7e1d1c57` | blob-reachable | 是 |
| `dev-notes/governance/T2-20261210-133105/evidence/runs/20261210-133159-0fdb658/systest/aindops/suites.rc` | `b25003fd96f1c018c2dc9ee17ed71c3354868e5b` | blob-reachable | 是 |
| `dev-notes/governance/T2-20261210-133105/evidence/runs/20261210-133159-0fdb658/systest/aindops/summary.json` | `d348b81292841db1e64c97349217ce302d020992` | blob-reachable | 是 |
| `dev-notes/governance/T2-20261210-133105/evidence/runs/20261210-133230-0fdb658/checks/check-core-snapshot/check-core-snapshot.json` | `c39bd178e243b0b2c7bec5bf95affe4f77feda4c` | blob-reachable | 是 |
| `dev-notes/governance/T2-20261210-133105/evidence/runs/20261210-133230-0fdb658/checks/check-core-snapshot/check-core-snapshot.rc` | `3a7c69ceec6eb9189653e7ef35485183a0568060` | blob-reachable | 是 |
| `dev-notes/governance/T2-20261210-133105/evidence/runs/20261210-133230-0fdb658/checks/check-docs/check-docs.json` | `03eecb1e95ce65837c16491d627eb3df626ef219` | blob-reachable | 是 |
| `dev-notes/governance/T2-20261210-133105/evidence/runs/20261210-133230-0fdb658/checks/check-docs/check-docs.rc` | `3a7c69ceec6eb9189653e7ef35485183a0568060` | blob-reachable | 是 |
| `dev-notes/governance/T2-20261210-133105/evidence/runs/20261210-133230-0fdb658/checks/check-norm-map/check-norm-map.json` | `df7e3133b0dc67f3078e2b1a0e4591848d3f4021` | blob-reachable | 是 |
| `dev-notes/governance/T2-20261210-133105/evidence/runs/20261210-133230-0fdb658/checks/check-norm-map/check-norm-map.rc` | `3a7c69ceec6eb9189653e7ef35485183a0568060` | blob-reachable | 是 |
| `dev-notes/governance/T2-20261210-133105/evidence/runs/20261210-133230-0fdb658/checks/check-norms/check-norms.json` | `3d4090b32dc634466db053c9cb7e43d13a6a835e` | blob-reachable | 是 |
| `dev-notes/governance/T2-20261210-133105/evidence/runs/20261210-133230-0fdb658/checks/check-norms/check-norms.rc` | `3a7c69ceec6eb9189653e7ef35485183a0568060` | blob-reachable | 是 |
| `dev-notes/governance/T2-20261210-133105/evidence/runs/20261210-133230-0fdb658/checks/check-skill-contracts/check-skill-contracts.json` | `ae51163c05fa25b18d8d4a12a9d403d24ecc0cc2` | blob-reachable | 是 |
| `dev-notes/governance/T2-20261210-133105/evidence/runs/20261210-133230-0fdb658/checks/check-skill-contracts/check-skill-contracts.rc` | `3a7c69ceec6eb9189653e7ef35485183a0568060` | blob-reachable | 是 |
| `dev-notes/governance/T2-20261210-133105/evidence/runs/20261210-133230-0fdb658/checks/check-skill-copy-sync/check-skill-copy-sync.json` | `c49236ea30456aff31dc30dc46944e28bfc425f6` | blob-reachable | 是 |
| `dev-notes/governance/T2-20261210-133105/evidence/runs/20261210-133230-0fdb658/checks/check-skill-copy-sync/check-skill-copy-sync.rc` | `3a7c69ceec6eb9189653e7ef35485183a0568060` | blob-reachable | 是 |
| `dev-notes/governance/T2-20261210-133105/evidence/runs/20261210-133230-0fdb658/checks/shell-syntax/shell-syntax.json` | `6347f55d8a02c4e17e2766b9361e2ce9a52de496` | blob-reachable | 是 |
| `dev-notes/governance/T2-20261210-133105/evidence/runs/20261210-133230-0fdb658/checks/shell-syntax/shell-syntax.rc` | `3a7c69ceec6eb9189653e7ef35485183a0568060` | blob-reachable | 是 |
| `dev-notes/governance/T2-20261210-133105/evidence/systest/aindops/report.md` | `2abe2f4981be6666e33ec9d8f73dbab671a3f477` | blob-reachable | 是 |
| `dev-notes/governance/T2-20261210-133105/evidence/systest/aindops/summary.json` | `d348b81292841db1e64c97349217ce302d020992` | blob-reachable | 是 |
| `dev-notes/governance/T2-20261210-133105/evidence/unit/aindops/report.md` | `723e7aae9c12f943aba18ef301e930e77bdd0ab6` | blob-reachable | 是 |
| `dev-notes/governance/T2-20261210-133105/evidence/unit/aindops/summary.json` | `fa210ea2bed984f75273ba68ee53809fd19a0538` | blob-reachable | 是 |
| `dev-notes/governance/T2-20261210-133105/evidence/unit/cli/report.md` | `b74407e4f8d2d3b7b3ef76932ca8782978134910` | blob-reachable | 是 |
| `dev-notes/governance/T2-20261210-133105/evidence/unit/cli/summary.json` | `875099d67d0dae40a5aed277053aa6515eb44c46` | blob-reachable | 是 |
| `skills/_shared/__pycache__/data_plane.cpython-314.pyc` | `90fd4bc98fe2c933c31a2fdf65354b30a3b962bf` | 忽略件（例外） | —（例外） |
| `skills/_shared/__pycache__/declaration_root.cpython-314.pyc` | `93181494c5b5a625b6784aac850ac7df5fef179b` | 忽略件（例外） | —（例外） |
| `skills/_shared/__pycache__/repo_root.cpython-314.pyc` | `6cc4714bdb37ce8e2bd0db53ac26dc5e5c8ff779` | 忽略件（例外） | —（例外） |
| `skills/_shared/__pycache__/dev_notes_layout.cpython-314.pyc` | `44f68c23754052fb15130c0717bbc28eabdd9a68` | 忽略件（例外） | —（例外） |
| `skills/_shared/__pycache__/worktree_branch_changes.cpython-314.pyc` | `8c2e14d5e7e1b22af3fb9943b5adb126a5370982` | 忽略件（例外） | —（例外） |
| `skills/_shared/__pycache__/worktree_merge_check.cpython-314.pyc` | `9810ad2e14fc463eb0d2592fcab680062d4496d8` | 忽略件（例外） | —（例外） |


## 口径与记因

- 候选取源优先级：治理报告六稳定小节 → `## 已合并载体残留（无主）`（乙/甲档）、`## 目标机分支残留（无主）`（乙/甲档）、`## 派生残留（无主）`（丙档）、`## 已归档会话（可删候选）`（乙档形态）；`## 候选对象（未合并）` 本轮为空集（本地 feature 分支 0）。
- 报告 = 菜单，非通行证：本轮对每个候选做了实时复验（目标机 `git worktree list` / `for-each-ref` / `merge-base` / `status --ignored=matching -uall` / `kubectl get`；本地 `git rev-list --objects --all` 对拍与 `workspace.json` 归档态）。
- 通道判定：无非忽略未跟踪件（或全部 `blob-reachable`）+ 忽略件例外 → 通道 2；任一非忽略件不可还原 → 通道 3（甲档逐对象，`path=authorized`）。
- 执行入口：乙档载体 `git worktree remove`（目标机 ssh 直驱，[禁止] `--force`），工作树释放后再 `branch -d`；分支先探 `%(upstream)`（有 upstream 且已合并即直接 `-d`，无 upstream 回到 HEAD 基线判据）。
- 删除结果四态闭集：`已回收` / `已不存在` / `不应删（附因）` / `失败`；`path` ∈ `clean` / `whitelist` / `authorized`；`proof` ∈ `same-path-equal` / `blob-reachable` / `null`（`reclaim-contract.md` §三）。
- 目标机基线：bare `master` = `f6faca1af3d39aa18d8c4b0839cd7b6fb569dea6`（落后本地 `0de6d91b`）；分支可删性判据按 bare `master` 实测成立（`reclaim-contract.md` §二），故未执行基线对齐。
- C 实例表只读：本轮不写 `dev-notes/governance/20261214-122139/lifecycle.json`（tidy 轮产物）；删除结果按 §4.3 由 owner（discard）记账于本报告「删除结果」。

