# worktree 环境治理报告 20261214-122139

- 时间：2026-12-14 12:39:32
- 应用：andops（dsh 源链解析；`project_id_source=dsh`）
- 执行入口：M（`D:/code/andops`，master worktree）
- entry_fingerprint：`branch=master` / `worktree=D:/code/andops` / `host=dsh` / `session=1c57ce83-f176-4d39-a9f3-540f4adcc088`
- 数据面：dsh；`session_source=dsh`；`worktree_source=git`；`idle_source=file-mtime`；`data_plane={"changes":{"status":"ok","reason":"cli"},"sessions":{"status":"ok","reason":"dsh"},"attribution":{"status":"ok","reason":"ok"},"target_branches":{"status":"ok","reason":"observed"},"stashes":{"status":"unobserved:git-failed:stash-log","reason":"local=git; target=unobserved:git-failed:stash-log"},"worktrees":{"status":"ok","reason":"git"}}`
- 盘点范围（inventory_scope）：full（无过滤参数）
- 受众面：人读面 = 要点 / 总览 / 残区 / 图例；交接面 = 候选对象（未合并）+ 派生残留（无主）+ 已合并载体残留（无主）+ 目标机分支残留（无主）+ 已归档会话（可删候选）+ 幽灵会话 + 目标机游离工作树 + stash 残留；机器读面 = `lifecycle.json`（C 表，本报告为只读投影）
- 档位（profile）：apply
- 环境看管规范版本：`norms/flow/governance-standards.md` 3.2（本 skill 指针 `references/governance-standards.md` 1.1）
- 会话闲置阈值：2 天（取源：`.dsh/aindops.yaml` `skills.aind-env-tidy.idle_days=2`；dsh `idle_source=file-mtime`，[禁止] 用目录 mtime）
- 盘点取源（inventory_source）：`self-run:最近一份 worktree-audit 报告为 20261116-worktree-audit-closeout-inflight（2026-11-16，master tip 7f94ff98）`，按 `aind-worktree-audit` 时效纪律核对 tip 已移动（当前 `97d11da6`）且相隔 28 天 → 复用会失真
- 回收触发（`reclaim_trigger`）：**未注册**（`scheduled_trigger` 槽位无本项目会话面增量轮；声明周期 6h ≤ 判定粒度 2 天；记因保留 follow-up）

## 要点（先看这里）

- 需要你处理：5 项 — ① 62 条父会话已从宿主账消失的子会话（`blocked-host`，无归档 / 删除通道）；② 4 个已合并派生 ns；③ 8 棵已合并载体的目标机工作树（含 1 棵 detached T2 树，未跟踪证据 36 件已验证可还原）；④ 4 条目标机无主分支（3 已合并 + 1 未判定）；⑤ 24 条已归档会话待删除授权（12 条既有 + 本轮新归档 12 条）。
- 本轮动作：固化 0 / 清理 0（本 skill 不执行删除）/ 归档 12（会话，可恢复）/ 保留 8 条 top-level。
- 未完成 / 异常：target stash 面未观测；registry 容量画像未提供；master 工作区仅生成物 manifest 脏（归 `aind-feature-admit`）；报告体例检查器 `档位` 枚举错配（假红，见「异常」）。

## 总览（一行一会话）

> 行键＝会话；本仓 20 条 top-level 会话全落在执行入口 M（N:1），按模板折叠为一行，明细见「会话明细」。

| 会话 | worktree | branch | changes | 状态 | 处置 |
|---|---|---|---|---|---|
| master 会话 ×20（明细见「会话明细」） | M | master | —（`openspec` 活跃 change 0） | 12 闲置 / 8 活跃 | 归档 12（可恢复）/ 保留 8 |

## 残区（无会话对象）

| 对象类型 | 对象 | worktree | branch | 说明 |
|---|---|---|---|---|
| — | — | — | — | 本地不存在「无会话对象」：工作树仅 M（执行入口不参与候选）、feature 分支 0、stash 0；目标机对象见三张契约小节 |

## 清理审计（只读）

- **本地四项目终态核查**：① 本地工作树——仅 M（部署基准）；② 本地分支——`refs/heads` 仅 `master`；③ 远端 `feature` 分支——本地 `origin` 同名 ref 0；④ 宿主工作树记录——`worktree_source=git`（DSH 无注册表）→ 注册表对账记 `N/A（dsh 不支持 工作树注册表）`，`orphan_records=[]`、`unregistered_worktrees=null`。结论：本地主回收（`aind-feature-admit`）无漏项，残留 0。
- **目标机工作树**：`git worktree list --porcelain` 10 条记录——部署基准 `master` 1 棵（固定 keep、不成行）+ 已合并 feature 工作树 7 棵 + detached T2 树 1 棵（未注册条目 1 条为容器目录 `feature/`，见「目标机游离工作树」）。
- **目标机 bare 仓分支**：12 条 ref——被工作树占用 8 条（含部署基准 `master`）、无工作树已合并孤儿 3 条、未判定 1 条；后两类入「目标机分支残留（无主）」。
- **集群 ns**：13 个 ns 中 4 个属本项目（`andops-ns-owner` 标注命中，全部零工作负载）；其余为系统 ns 与他项目（`myagent-master` 标注 `myagent-ns-owner`）→ 不属本项目候选。
- 本 skill 只读枚举，[禁止] 执行任何代码对象删除（`git worktree remove` / `branch -d` / 入口 `recycle`）；清单交 `aind-feature-discard` 乙 / 丙档。

## 候选对象（未合并）

| 对象 | 类型 | change | 未合并原因 |
|---|---|---|---|
| —（无） | — | — | 本轮无未合并对象：本地 feature 分支 0、目标机 orphan-unmerged 0；未判定 1 条（`feature/refine-ledger-typology`）见「目标机分支残留（无主）」 |

## 派生残留（无主）

| 对象 | 归属分支 | 判定依据 | 丢失清单摘要 |
|---|---|---|---|
| `aindops-feature-checker-consistency` | `feature/checker-consistency`（标注 `andops-ns-owner`） | 已合并（`merged_to_master=true`，behind 315）；归属标注优先命中 | 零工作负载：pods=0 / pvc=0 / jobs=0 / helm release=0（仅 ns 本身） |
| `aindops-feature-clear-open-workitems` | `feature/clear-open-workitems`（标注 `andops-ns-owner`） | 已合并（`merged_to_master=true`，behind 165）；归属标注优先命中 | 零工作负载：pods=0 / pvc=0 / jobs=0 / helm release=0（仅 ns 本身） |
| `aindops-feature-closeout-report-conformance` | `feature/closeout-report-conformance`（标注 `andops-ns-owner`） | 已合并（`merged_to_master=true`，behind 301）；归属标注优先命中 | 零工作负载：pods=0 / pvc=0 / jobs=0 / helm release=0（仅 ns 本身） |
| `aindops-feature-docs-norms-conformance` | `feature/docs-norms-conformance`（标注 `andops-ns-owner`） | 已合并（`merged_to_master=true`，behind 314）；归属标注优先命中 | 零工作负载：pods=0 / pvc=0 / jobs=0 / helm release=0（仅 ns 本身） |

## 已合并载体残留（无主）

| 对象 | 类型 | 尖端 SHA | 未收敛项（附「可由 git 还原」判据结论） |
|---|---|---|---|
| `/root/.aindops/worktrees/andops/2026.12.11-add-project-audit-system` | target-worktree | `b858755a1a3aa7971157ad2d4ef1456730189d34` | 归属分支 `feature/add-project-audit-system`（orphan-after-removal，`merged_to_master=true`，behind 112）未回收；分支尖端已入 master（祖先判定成立）；工作树可还原性未逐件取证（盘点 `dirty_files` 未观测）→ discard 删前按 `safety-redlines.md` §三 逐件复核（） |
| `/root/.aindops/worktrees/andops/docs-norms-conformance` | target-worktree | `3c3402a0c83c7b255771b8aa458500c263a237b9` | 归属分支 `feature/docs-norms-conformance`（orphan-after-removal，`merged_to_master=true`，behind 314）未回收；分支尖端已入 master（祖先判定成立）；工作树可还原性未逐件取证（盘点 `dirty_files` 未观测）→ discard 删前按 `safety-redlines.md` §三 逐件复核（） |
| `/root/.aindops/worktrees/andops/feature/admission-trigger-signals` | target-worktree | `e531e95afeda1ef6d003aaf4d282a35b71ed2572` | 归属分支 `feature/admission-trigger-signals`（orphan-after-removal，`merged_to_master=true`，behind 312）未回收；分支尖端已入 master（祖先判定成立）；工作树可还原性未逐件取证（盘点 `dirty_files` 未观测）→ discard 删前按 `safety-redlines.md` §三 逐件复核（） |
| `/root/.aindops/worktrees/andops/feature/checker-consistency` | target-worktree | `0b3994887155d1a8521a209e726d9de42bef867c` | 归属分支 `feature/checker-consistency`（orphan-after-removal，`merged_to_master=true`，behind 315）未回收；分支尖端已入 master（祖先判定成立）；工作树可还原性未逐件取证（盘点 `dirty_files` 未观测）→ discard 删前按 `safety-redlines.md` §三 逐件复核（） |
| `/root/.aindops/worktrees/andops/feature/clear-open-workitems` | target-worktree | `1019dee8f1cebc830aa27b3467a81dfb5bbf2c14` | 归属分支 `feature/clear-open-workitems`（orphan-after-removal，`merged_to_master=true`，behind 165）未回收；分支尖端已入 master（祖先判定成立）；工作树可还原性未逐件取证（盘点 `dirty_files` 未观测）→ discard 删前按 `safety-redlines.md` §三 逐件复核（） |
| `/root/.aindops/worktrees/andops/feature/closeout-report-conformance` | target-worktree | `aef1063321b2e323bc6014d22ab8d5b7eb9bac76` | 归属分支 `feature/closeout-report-conformance`（orphan-after-removal，`merged_to_master=true`，behind 301）未回收；分支尖端已入 master（祖先判定成立）；工作树可还原性未逐件取证（盘点 `dirty_files` 未观测）→ discard 删前按 `safety-redlines.md` §三 逐件复核（） |
| `/root/.aindops/worktrees/andops/feature/naming-term-convergence` | target-worktree | `be2d1ca87c44f1bca22a5f26b5d5b406aa2cbba4` | 归属分支 `feature/naming-term-convergence`（orphan-after-removal，`merged_to_master=true`，behind 318）未回收；分支尖端已入 master（祖先判定成立）；工作树可还原性未逐件取证（盘点 `dirty_files` 未观测）→ discard 删前按 `safety-redlines.md` §三 逐件复核（） |
| `/root/.aindops/worktrees/andops/master-t2-20261210-133105` | target-worktree | `ebaa48989128fc5db54b6fde9993226282c693b8` | detached 树（HEAD 已入 master）；未跟踪件 36 件 / 284K 全部 blob-reachable（同内容在 master `dev-notes/governance/20261210-133103/evidence/` 已入库）→ 乙档批量授权可删 |

## 目标机分支残留（无主）

| 对象（分支名） | 类型 | 尖端 SHA | 未收敛项 |
|---|---|---|---|
| `feature/converge-article-docs` | orphan-merged | `70d673a88da1a0a7de4dda783b607f355b01afd2` | 主回收未执行（目标机 bare ref；无工作树承载，behind 675） |
| `feature/norm-gate-hygiene` | orphan-merged | `026d9fd2ebb64b61a2d79b2b6cbcacec8c3d52f0` | 主回收未执行（目标机 bare ref；无工作树承载，behind 668） |
| `feature/refine-ledger-typology` | 未判定 | `8e2dc1894db3d41c0e9cf5741261de22143467f5` | 祖先判定不可得（`object-not-local`，本机缺该对象）→ 未判定，交 discard 删前复验 |
| `feature/relocate-workbench-norm` | orphan-merged | `92b1e5b4e512cfd4e6e3f8be245c11074987aae2` | 主回收未执行（目标机 bare ref；无工作树承载，behind 587） |

## 已归档会话（可删候选）

| 会话 | 标题 | 目录 | 大小 | 闲置天数 |
|---|---|---|---|---|
| `00b0cf41-1219-43d0-8a8a-5b13008e0b67`（本轮新增） | 简化记忆文章系列规范立项 | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-00b0cf41-1219-43d0-8a8a-5b13008e0b67` | 0.26 MB | 9.05 |
| `185b31aa-0b5f-470f-a23f-4a4edee5655c`（本轮新增） | /aind-workitem-register ## change 提名 | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-185b31aa-0b5f-470f-a23f-4a4edee5655c` | 0.30 MB | 7.77 |
| `5164af6f-9ee9-42ac-96f0-4ac5f8ec42e3`（本轮新增） | hello | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-5164af6f-9ee9-42ac-96f0-4ac5f8ec42e3` | 0.04 MB | 7.70 |
| `3afb36dc-daae-41a4-94c3-c6938923603c`（本轮新增） | Tidy AI Development Environment | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-3afb36dc-daae-41a4-94c3-c6938923603c` | 0.68 MB | 6.70 |
| `17378c7c-9cbc-4781-828a-d8425a491b96`（本轮新增） | 会话生命周期与声明面 | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-17378c7c-9cbc-4781-828a-d8425a491b96` | 3.95 MB | 6.14 |
| `29da8618-04a1-4479-a8dd-bcbf9f0f012f`（本轮新增） | /openspec-explore 切换到 session-3359 | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-29da8618-04a1-4479-a8dd-bcbf9f0f012f` | 0.19 MB | 5.90 |
| `29310615-d6f9-4099-9c7c-888cdcc4d262`（本轮新增） | Feature Admit Command | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-29310615-d6f9-4099-9c7c-888cdcc4d262` | 0.90 MB | 5.73 |
| `90858394-9ada-4c52-979d-820b38fc5ded`（本轮新增） | AI Feature Admit Session | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-90858394-9ada-4c52-979d-820b38fc5ded` | 1.47 MB | 4.67 |
| `61c5bdf7-a60f-4d36-9070-43bfec0594ab`（本轮新增） | Feature admit command | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-61c5bdf7-a60f-4d36-9070-43bfec0594ab` | 1.40 MB | 4.11 |
| `b57b9bdb-ab9c-462e-9576-cdae1904d7e5`（本轮新增） | 未解决需求与问题统计 | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-b57b9bdb-ab9c-462e-9576-cdae1904d7e5` | 3.25 MB | 3.91 |
| `15a10362-48f3-4935-ac62-df50aa7bc6b7`（本轮新增） | 探讨aind自动更新与提交 | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-15a10362-48f3-4935-ac62-df50aa7bc6b7` | 0.35 MB | 2.67 |
| `a69a4f58-6d11-4ce0-a16b-cec9cbbc2cb5`（本轮新增） | AINd Feature Admit Command | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-a69a4f58-6d11-4ce0-a16b-cec9cbbc2cb5` | 0.84 MB | 2.61 |
| `3430066f-0400-4cff-b26c-9016347586d7` | 交付链与台账 | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-3430066f-0400-4cff-b26c-9016347586d7` | 2.11 MB | 6.70 |
| `33592190-84f3-44ac-aa68-f09f29764bf8` | 盘点引擎与度量 | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-33592190-84f3-44ac-aa68-f09f29764bf8` | 5.65 MB | 5.78 |
| `d734619b-2260-40ba-bc57-5591824d65d6` | 推荐三个可并行系列 | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-d734619b-2260-40ba-bc57-5591824d65d6` | 1.80 MB | 4.81 |
| `2007a2a0-1371-4e47-9846-23866cc66d76` | 准入判据与触发信号 | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-2007a2a0-1371-4e47-9846-23866cc66d76` | 1.85 MB | 4.56 |
| `52a38f85-dca5-40fe-a9d5-468aa8cfe989` | 检查器与守卫一致性 | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-52a38f85-dca5-40fe-a9d5-468aa8cfe989` | 1.86 MB | 4.56 |
| `dad913a4-dbc1-428d-b49c-adb3dc20b5ba` | 文档/规范/defaults 口径收口 | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-dad913a4-dbc1-428d-b49c-adb3dc20b5ba` | 1.78 MB | 4.56 |
| `f11b2b65-857d-470e-a736-eec0c6124583` | 词表与文章条款 | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-f11b2b65-857d-470e-a736-eec0c6124583` | 1.88 MB | 4.56 |
| `51819535-5ca7-4ab3-9204-433cccfe14d0` | 测试证据链 | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-51819535-5ca7-4ab3-9204-433cccfe14d0` | 1.96 MB | 4.14 |
| `ff9db493-ffe9-4cb6-812a-648a929426cd` | 项目审计能力探讨 | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-ff9db493-ffe9-4cb6-812a-648a929426cd` | 2.54 MB | 2.57 |
| `d8fda88a-7994-4e76-84a0-14d570059a7f` | 审计能力迭代-v2 | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-d8fda88a-7994-4e76-84a0-14d570059a7f` | 2.61 MB | 1.55 |
| `b78033aa-f861-48d4-bf34-4e637f9ba7a9` | AIND Work Item Dispatch Command | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-b78033aa-f861-48d4-bf34-4e637f9ba7a9` | 1.69 MB | 0.95 |
| `1f888de4-9e49-47fd-be3d-2a852b47793f` | 测试数量与审计范围确认 | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-1f888de4-9e49-47fd-be3d-2a852b47793f` | 2.66 MB | 0.60 |

- 「可删候选」[禁止] 读作授权：删除 [必须] 经 `aind-feature-discard` 的批清单 + 一次人工授权（前置 = 已归档 + 代码工作已入 git + `dry_run` 预览；含未入 git 内容降逐对象）。本轮新增 12 条均为 master 会话，其代码工作随 master 提交入库，master 工作区无未入 git 的人工改动（仅生成物修改）→ 判定「已入 git」。

## 幽灵会话（工作树已不在磁盘）

| 会话 | 标题 | 宿主工作树 | 分支 | 会话目录 | 磁盘 | git 注册 | 闲置天数 | 处置 |
|---|---|---|---|---|---|---|---|---|
| `64ddc259-1712-483e-907b-68ae9d4cbda4` | 问题与需求管理 | `D:/code/andops/.agents/worktrees/dsh-c51d59cd-9b35` | `dsh-c51d59cd-9b35` | 无 | 不在 | 未注册 | 28.76 | blocked-host（无归档通道）→ 交 discard |
| `7d6abda0-75f1-4143-8ffc-e30aca5d8a93` | D-07 归档与工作树解耦 | `D:/code/andops/.agents/worktrees/dsh-7d6abda0-796d` | `dsh-7d6abda0-796d` | 无 | 不在 | 未注册 | 28.72 | blocked-host（无归档通道）→ 交 discard |
| `7ece9a84-f391-4f7a-a91f-304904c78ea6` | 回顾前面记录的问题 | `D:/code/andops/.agents/worktrees/dsh-7ece9a84-46de` | `dsh-7ece9a84-46de` | 无 | 不在 | 未注册 | 32.81 | blocked-host（无归档通道）→ 交 discard |

- `ghost_sessions_source=observed`；归档前置 `session_dir_present=true` 全部不满足（`false`）→ 逐条记 `blocked-host`，交 `aind-feature-discard`；本 skill 不实删，[禁止] 以目录缺失自证会话不存在。

## 目标机游离工作树（detached / 非工作树目录）

| 路径 | 形态 | HEAD | dirty | 判定 |
|---|---|---|---|---|
| `/root/.aindops/worktrees/andops/feature` | 非注册目录 | - | - | 容器目录（5 棵已注册 feature 工作树的父目录），本身非工作树 → 随其子工作树回收自然消失；交 discard 乙档 |

- 数据面 `target_worktrees_source=observed`；`target_worktree_summary={attached: 8, detached: 1, unregistered: 1}`。detached T2 树 `master-t2-20261210-133105` 已列「已合并载体残留」（避免重复立目）。`ls` 子面可得，非注册目录已逐项观测。

## stash 残留

| 机器 | ref | 提交 | 改动文件面 | 可还原 |
|---|---|---|---|---|
| local | — | — | 空集（`git stash list` 零命中） | — |
| target | — | — | 未观测（`git-failed:stash-log`；旁证 `for-each-ref refs/stash` 零命中，不作空集结论） | 未判定 |

- `stashes_source={"local":"git","target":"unobserved:git-failed:stash-log"}`；不可还原件一律附因并列入丢失清单，`drop-stash` 归 `aind-feature-discard` 甲档逐对象授权。

## 生命周期对象清单

> C 表（唯一运行清单；权威 = `lifecycle-object-contract.md` §四）。数据源 = 本目录 `lifecycle.json`（`scope=governance`，104 行），本表为只读投影。`object_type` / `last_action` / `next_action` 引用契约 A / B 表；`child-session` 行带 `parent_object_id`（父行同文件；父行缺席仅 `blocked-host` 例外，已在 `evidence` 记父 id + 目录缺失判据）。

| object_id | object_type | identity_value | parent_object_id | lifetime | owner | stage | state | last_action | next_action | evidence | blocked | skip_reason | skip_authority |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ses-00b0cf41 | session | session-00b0cf41-1219-43d0-8a8a-5b13008e0b67 | null | ephemeral | host | tidy | archived | archive-session | delete-session | file-mtime idle=9.05d ≥ 阈值 2d；`archive_session` 回执 ok + `archivedSessionIds` 复核命中 | null | null | null |
| ses-185b31aa | session | session-185b31aa-0b5f-470f-a23f-4a4edee5655c | null | ephemeral | host | tidy | archived | archive-session | delete-session | file-mtime idle=7.77d ≥ 阈值 2d；`archive_session` 回执 ok + `archivedSessionIds` 复核命中 | null | null | null |
| ses-5164af6f | session | session-5164af6f-9ee9-42ac-96f0-4ac5f8ec42e3 | null | ephemeral | host | tidy | archived | archive-session | delete-session | file-mtime idle=7.70d ≥ 阈值 2d；`archive_session` 回执 ok + `archivedSessionIds` 复核命中 | null | null | null |
| ses-3afb36dc | session | session-3afb36dc-daae-41a4-94c3-c6938923603c | null | ephemeral | host | tidy | archived | archive-session | delete-session | file-mtime idle=6.70d ≥ 阈值 2d；`archive_session` 回执 ok + `archivedSessionIds` 复核命中 | null | null | null |
| ses-17378c7c | session | session-17378c7c-9cbc-4781-828a-d8425a491b96 | null | ephemeral | host | tidy | archived | archive-session | delete-session | file-mtime idle=6.14d ≥ 阈值 2d；`archive_session` 回执 ok + `archivedSessionIds` 复核命中 | null | null | null |
| ses-29da8618 | session | session-29da8618-04a1-4479-a8dd-bcbf9f0f012f | null | ephemeral | host | tidy | archived | archive-session | delete-session | file-mtime idle=5.90d ≥ 阈值 2d；`archive_session` 回执 ok + `archivedSessionIds` 复核命中 | null | null | null |
| ses-29310615 | session | session-29310615-d6f9-4099-9c7c-888cdcc4d262 | null | ephemeral | host | tidy | archived | archive-session | delete-session | file-mtime idle=5.73d ≥ 阈值 2d；`archive_session` 回执 ok + `archivedSessionIds` 复核命中 | null | null | null |
| ses-90858394 | session | session-90858394-9ada-4c52-979d-820b38fc5ded | null | ephemeral | host | tidy | archived | archive-session | delete-session | file-mtime idle=4.67d ≥ 阈值 2d；`archive_session` 回执 ok + `archivedSessionIds` 复核命中 | null | null | null |
| ses-61c5bdf7 | session | session-61c5bdf7-a60f-4d36-9070-43bfec0594ab | null | ephemeral | host | tidy | archived | archive-session | delete-session | file-mtime idle=4.11d ≥ 阈值 2d；`archive_session` 回执 ok + `archivedSessionIds` 复核命中 | null | null | null |
| ses-b57b9bdb | session | session-b57b9bdb-ab9c-462e-9576-cdae1904d7e5 | null | ephemeral | host | tidy | archived | archive-session | delete-session | file-mtime idle=3.91d ≥ 阈值 2d；`archive_session` 回执 ok + `archivedSessionIds` 复核命中 | null | null | null |
| ses-15a10362 | session | session-15a10362-48f3-4935-ac62-df50aa7bc6b7 | null | ephemeral | host | tidy | archived | archive-session | delete-session | file-mtime idle=2.67d ≥ 阈值 2d；`archive_session` 回执 ok + `archivedSessionIds` 复核命中 | null | null | null |
| ses-a69a4f58 | session | session-a69a4f58-6d11-4ce0-a16b-cec9cbbc2cb5 | null | ephemeral | host | tidy | archived | archive-session | delete-session | file-mtime idle=2.61d ≥ 阈值 2d；`archive_session` 回执 ok + `archivedSessionIds` 复核命中 | null | null | null |
| ses-1c57ce83 | session | session-1c57ce83-f176-4d39-a9f3-540f4adcc088 | null | ephemeral | host | tidy | kept | audit | null | 当前会话（file-mtime idle=0.01d）；执行入口会话，会话 id 级保护 | null | null | null |
| ses-eed6a9f5 | session | session-eed6a9f5-d9cc-4cea-92a7-f5a933c4804c | null | ephemeral | host | tidy | kept | audit | null | file-mtime idle=0.03d < 阈值 2d（活跃，保留） | null | null | null |
| ses-c09496df | session | session-c09496df-a5a2-4ec1-8e89-47c9e8cd70a6 | null | ephemeral | host | tidy | kept | audit | null | file-mtime idle=0.05d < 阈值 2d（活跃，保留） | null | null | null |
| ses-01740a34 | session | session-01740a34-6d5c-4b88-9cf1-40821afe604f | null | ephemeral | host | tidy | kept | audit | null | file-mtime idle=1.31d < 阈值 2d（活跃，保留） | null | null | null |
| ses-0bf82af0 | session | session-0bf82af0-ad46-4182-ba20-3515f446e204 | null | ephemeral | host | tidy | kept | audit | null | file-mtime idle=1.52d < 阈值 2d（活跃，保留） | null | null | null |
| ses-c5f0614a | session | session-c5f0614a-c1e3-46f6-85e9-e66ad329b03a | null | ephemeral | host | tidy | kept | audit | null | file-mtime idle=1.52d < 阈值 2d（活跃，保留） | null | null | null |
| ses-2ba0fe3c | session | session-2ba0fe3c-97c7-45cf-9437-4cf2d675c290 | null | ephemeral | host | tidy | kept | audit | null | file-mtime idle=1.57d < 阈值 2d（活跃，保留） | null | null | null |
| ses-43968acd | session | session-43968acd-0aa3-4471-a4d0-025c72b5db91 | null | ephemeral | host | tidy | kept | audit | null | file-mtime idle=1.58d < 阈值 2d（活跃，保留） | null | null | null |
| sub-1b023d71 | child-session | 1b023d71-355b-4f52-9bba-6541fcb0129c | ses-61c5bdf7 | ephemeral | host | tidy | archived | cascade | null | 随父归档级联：父 ses-61c5bdf7（session-61c5bdf7-a60f-4d36-9070-43bfec0594ab）本轮 `archive_session` 归档成功；子会话不单列归档动作 | null | null | null |
| sub-a4c804a9 | child-session | a4c804a9-4515-4642-9d0a-99b19ef5d5c1 | ses-61c5bdf7 | ephemeral | host | tidy | archived | cascade | null | 随父归档级联：父 ses-61c5bdf7（session-61c5bdf7-a60f-4d36-9070-43bfec0594ab）本轮 `archive_session` 归档成功；子会话不单列归档动作 | null | null | null |
| sub-d10d764e | child-session | d10d764e-44dd-4ffb-b7eb-b955fecb9a47 | ses-61c5bdf7 | ephemeral | host | tidy | archived | cascade | null | 随父归档级联：父 ses-61c5bdf7（session-61c5bdf7-a60f-4d36-9070-43bfec0594ab）本轮 `archive_session` 归档成功；子会话不单列归档动作 | null | null | null |
| sub-e4bd3747 | child-session | e4bd3747-8253-483d-8cf0-b0da7d5ba80a | ses-61c5bdf7 | ephemeral | host | tidy | archived | cascade | null | 随父归档级联：父 ses-61c5bdf7（session-61c5bdf7-a60f-4d36-9070-43bfec0594ab）本轮 `archive_session` 归档成功；子会话不单列归档动作 | null | null | null |
| sub-ed26eac7 | child-session | ed26eac7-530a-480d-967c-2817debc2476 | ses-61c5bdf7 | ephemeral | host | tidy | archived | cascade | null | 随父归档级联：父 ses-61c5bdf7（session-61c5bdf7-a60f-4d36-9070-43bfec0594ab）本轮 `archive_session` 归档成功；子会话不单列归档动作 | null | null | null |
| sub-304f872f | child-session | 304f872f-5f3d-4a2a-bceb-c0afaabe4051 | ses-a69a4f58 | ephemeral | host | tidy | archived | cascade | null | 随父归档级联：父 ses-a69a4f58（session-a69a4f58-6d11-4ce0-a16b-cec9cbbc2cb5）本轮 `archive_session` 归档成功；子会话不单列归档动作 | null | null | null |
| sub-de2bac20 | child-session | de2bac20-2ba1-4b61-b51d-1d182613b46f | ses-b57b9bdb | ephemeral | host | tidy | archived | cascade | null | 随父归档级联：父 ses-b57b9bdb（session-b57b9bdb-ab9c-462e-9576-cdae1904d7e5）本轮 `archive_session` 归档成功；子会话不单列归档动作 | null | null | null |
| sub-04d5451e | child-session | 04d5451e-bd2f-4927-895f-1a61bed88161 | 0166fc5e-9d80-41cb-a1be-a81559f4d4a5 | ephemeral | host | tidy | blocked | cascade | null | 父会话 0166fc5e-9d80-41cb-a1be-a81559f4d4a5 不在宿主账（`session-0166fc5e-9d80-41cb-a1be-a81559f4d4a5/` 与 `0166fc5e-9d80-41cb-a1be-a81559f4d4a5/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard`；工作树 D:/code/andops/.agents/worktrees/closeout-chain-hardening 不在磁盘 / 未注册（ghost_kind=both） | blocked-host | null | null |
| sub-36a01313 | child-session | 36a01313-5851-4085-9fc5-03d115879655 | 0166fc5e-9d80-41cb-a1be-a81559f4d4a5 | ephemeral | host | tidy | blocked | cascade | null | 父会话 0166fc5e-9d80-41cb-a1be-a81559f4d4a5 不在宿主账（`session-0166fc5e-9d80-41cb-a1be-a81559f4d4a5/` 与 `0166fc5e-9d80-41cb-a1be-a81559f4d4a5/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard`；工作树 D:/code/andops/.agents/worktrees/closeout-chain-hardening 不在磁盘 / 未注册（ghost_kind=both） | blocked-host | null | null |
| sub-4979ad8f | child-session | 4979ad8f-7c56-4e30-95f5-95f2537f3493 | 0166fc5e-9d80-41cb-a1be-a81559f4d4a5 | ephemeral | host | tidy | blocked | cascade | null | 父会话 0166fc5e-9d80-41cb-a1be-a81559f4d4a5 不在宿主账（`session-0166fc5e-9d80-41cb-a1be-a81559f4d4a5/` 与 `0166fc5e-9d80-41cb-a1be-a81559f4d4a5/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard`；工作树 D:/code/andops/.agents/worktrees/closeout-chain-hardening 不在磁盘 / 未注册（ghost_kind=both） | blocked-host | null | null |
| sub-927cf4c4 | child-session | 927cf4c4-242c-4a86-ac81-72c1290bfae3 | 0166fc5e-9d80-41cb-a1be-a81559f4d4a5 | ephemeral | host | tidy | blocked | cascade | null | 父会话 0166fc5e-9d80-41cb-a1be-a81559f4d4a5 不在宿主账（`session-0166fc5e-9d80-41cb-a1be-a81559f4d4a5/` 与 `0166fc5e-9d80-41cb-a1be-a81559f4d4a5/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard` | blocked-host | null | null |
| sub-9732692b | child-session | 9732692b-a30c-4456-9a5e-afe00a253047 | 0166fc5e-9d80-41cb-a1be-a81559f4d4a5 | ephemeral | host | tidy | blocked | cascade | null | 父会话 0166fc5e-9d80-41cb-a1be-a81559f4d4a5 不在宿主账（`session-0166fc5e-9d80-41cb-a1be-a81559f4d4a5/` 与 `0166fc5e-9d80-41cb-a1be-a81559f4d4a5/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard` | blocked-host | null | null |
| sub-cf8b7477 | child-session | cf8b7477-222b-4708-911c-58bb82069786 | 0166fc5e-9d80-41cb-a1be-a81559f4d4a5 | ephemeral | host | tidy | blocked | cascade | null | 父会话 0166fc5e-9d80-41cb-a1be-a81559f4d4a5 不在宿主账（`session-0166fc5e-9d80-41cb-a1be-a81559f4d4a5/` 与 `0166fc5e-9d80-41cb-a1be-a81559f4d4a5/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard` | blocked-host | null | null |
| sub-db56398b | child-session | db56398b-aa01-447a-b4ed-9db7d7661d1d | 0166fc5e-9d80-41cb-a1be-a81559f4d4a5 | ephemeral | host | tidy | blocked | cascade | null | 父会话 0166fc5e-9d80-41cb-a1be-a81559f4d4a5 不在宿主账（`session-0166fc5e-9d80-41cb-a1be-a81559f4d4a5/` 与 `0166fc5e-9d80-41cb-a1be-a81559f4d4a5/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard`；工作树 D:/code/andops/.agents/worktrees/closeout-chain-hardening 不在磁盘 / 未注册（ghost_kind=both） | blocked-host | null | null |
| sub-fbff5a8e | child-session | fbff5a8e-9beb-42e4-9b5c-ff12c90be643 | 0166fc5e-9d80-41cb-a1be-a81559f4d4a5 | ephemeral | host | tidy | blocked | cascade | null | 父会话 0166fc5e-9d80-41cb-a1be-a81559f4d4a5 不在宿主账（`session-0166fc5e-9d80-41cb-a1be-a81559f4d4a5/` 与 `0166fc5e-9d80-41cb-a1be-a81559f4d4a5/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard`；工作树 D:/code/andops/.agents/worktrees/closeout-chain-hardening 不在磁盘 / 未注册（ghost_kind=both） | blocked-host | null | null |
| sub-48ad8820 | child-session | 48ad8820-2663-4a04-9dcc-c47dc3c6ef40 | 0d4006fc-0dae-4564-964e-91e9fb91a76e | ephemeral | host | tidy | blocked | cascade | null | 父会话 0d4006fc-0dae-4564-964e-91e9fb91a76e 不在宿主账（`session-0d4006fc-0dae-4564-964e-91e9fb91a76e/` 与 `0d4006fc-0dae-4564-964e-91e9fb91a76e/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard` | blocked-host | null | null |
| sub-f4d2fc6a | child-session | f4d2fc6a-d7fa-47e4-999e-3369f0e3e747 | 0d4006fc-0dae-4564-964e-91e9fb91a76e | ephemeral | host | tidy | blocked | cascade | null | 父会话 0d4006fc-0dae-4564-964e-91e9fb91a76e 不在宿主账（`session-0d4006fc-0dae-4564-964e-91e9fb91a76e/` 与 `0d4006fc-0dae-4564-964e-91e9fb91a76e/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard` | blocked-host | null | null |
| sub-2c4c8f19 | child-session | 2c4c8f19-0906-41fb-a6b2-abe442761aa4 | 0d7ddc25-e097-4436-82f4-1df99bcd230c | ephemeral | host | tidy | blocked | cascade | null | 父会话 0d7ddc25-e097-4436-82f4-1df99bcd230c 不在宿主账（`session-0d7ddc25-e097-4436-82f4-1df99bcd230c/` 与 `0d7ddc25-e097-4436-82f4-1df99bcd230c/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard` | blocked-host | null | null |
| sub-1ecd41cf | child-session | 1ecd41cf-1b38-458b-9220-84f0c2ab985b | 147c3719-8e2b-4b76-94b0-8481a961af01 | ephemeral | host | tidy | blocked | cascade | null | 父会话 147c3719-8e2b-4b76-94b0-8481a961af01 不在宿主账（`session-147c3719-8e2b-4b76-94b0-8481a961af01/` 与 `147c3719-8e2b-4b76-94b0-8481a961af01/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard` | blocked-host | null | null |
| sub-b657991d | child-session | b657991d-5957-4c14-9d29-1aba520883ff | 147c3719-8e2b-4b76-94b0-8481a961af01 | ephemeral | host | tidy | blocked | cascade | null | 父会话 147c3719-8e2b-4b76-94b0-8481a961af01 不在宿主账（`session-147c3719-8e2b-4b76-94b0-8481a961af01/` 与 `147c3719-8e2b-4b76-94b0-8481a961af01/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard` | blocked-host | null | null |
| sub-f92ed168 | child-session | f92ed168-2aa7-4092-a2a9-2b8451e58c2e | 147c3719-8e2b-4b76-94b0-8481a961af01 | ephemeral | host | tidy | blocked | cascade | null | 父会话 147c3719-8e2b-4b76-94b0-8481a961af01 不在宿主账（`session-147c3719-8e2b-4b76-94b0-8481a961af01/` 与 `147c3719-8e2b-4b76-94b0-8481a961af01/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard` | blocked-host | null | null |
| sub-1122c2c6 | child-session | 1122c2c6-7cf9-4a10-a502-964cde934152 | 234c2d25-5361-4698-8f2e-5896f527b899 | ephemeral | host | tidy | blocked | cascade | null | 父会话 234c2d25-5361-4698-8f2e-5896f527b899 不在宿主账（`session-234c2d25-5361-4698-8f2e-5896f527b899/` 与 `234c2d25-5361-4698-8f2e-5896f527b899/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard` | blocked-host | null | null |
| sub-21dc3c60 | child-session | 21dc3c60-b2dd-4484-8d1d-04a314db1d7b | 234c2d25-5361-4698-8f2e-5896f527b899 | ephemeral | host | tidy | blocked | cascade | null | 父会话 234c2d25-5361-4698-8f2e-5896f527b899 不在宿主账（`session-234c2d25-5361-4698-8f2e-5896f527b899/` 与 `234c2d25-5361-4698-8f2e-5896f527b899/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard` | blocked-host | null | null |
| sub-938a7c90 | child-session | 938a7c90-d900-43f0-adb4-358b44fbc9b0 | 234c2d25-5361-4698-8f2e-5896f527b899 | ephemeral | host | tidy | blocked | cascade | null | 父会话 234c2d25-5361-4698-8f2e-5896f527b899 不在宿主账（`session-234c2d25-5361-4698-8f2e-5896f527b899/` 与 `234c2d25-5361-4698-8f2e-5896f527b899/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard` | blocked-host | null | null |
| sub-b1f2ed01 | child-session | b1f2ed01-ba61-4b41-baf4-1438e489be70 | 234c2d25-5361-4698-8f2e-5896f527b899 | ephemeral | host | tidy | blocked | cascade | null | 父会话 234c2d25-5361-4698-8f2e-5896f527b899 不在宿主账（`session-234c2d25-5361-4698-8f2e-5896f527b899/` 与 `234c2d25-5361-4698-8f2e-5896f527b899/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard` | blocked-host | null | null |
| sub-bf86cb86 | child-session | bf86cb86-bf7e-4487-9778-1a0d85a64363 | 234c2d25-5361-4698-8f2e-5896f527b899 | ephemeral | host | tidy | blocked | cascade | null | 父会话 234c2d25-5361-4698-8f2e-5896f527b899 不在宿主账（`session-234c2d25-5361-4698-8f2e-5896f527b899/` 与 `234c2d25-5361-4698-8f2e-5896f527b899/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard` | blocked-host | null | null |
| sub-b326f11b | child-session | b326f11b-3752-4b56-94fa-e84013327df7 | 26650b34-76cc-4341-b692-d0562ec3719d | ephemeral | host | tidy | blocked | cascade | null | 父会话 26650b34-76cc-4341-b692-d0562ec3719d 不在宿主账（`session-26650b34-76cc-4341-b692-d0562ec3719d/` 与 `26650b34-76cc-4341-b692-d0562ec3719d/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard` | blocked-host | null | null |
| sub-faf6dd38 | child-session | faf6dd38-931e-4650-addb-0a6768e26e5b | 26650b34-76cc-4341-b692-d0562ec3719d | ephemeral | host | tidy | blocked | cascade | null | 父会话 26650b34-76cc-4341-b692-d0562ec3719d 不在宿主账（`session-26650b34-76cc-4341-b692-d0562ec3719d/` 与 `26650b34-76cc-4341-b692-d0562ec3719d/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard` | blocked-host | null | null |
| sub-5d1d2bf8 | child-session | 5d1d2bf8-d86e-43e0-85e2-69c07ce1fb0d | 37316b31-e1c0-4e66-bf5b-37dc3f9430e5 | ephemeral | host | tidy | blocked | cascade | null | 父会话 37316b31-e1c0-4e66-bf5b-37dc3f9430e5 不在宿主账（`session-37316b31-e1c0-4e66-bf5b-37dc3f9430e5/` 与 `37316b31-e1c0-4e66-bf5b-37dc3f9430e5/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard` | blocked-host | null | null |
| sub-662d6284 | child-session | 662d6284-9777-4fd0-9ce5-d0e4216989f8 | 37316b31-e1c0-4e66-bf5b-37dc3f9430e5 | ephemeral | host | tidy | blocked | cascade | null | 父会话 37316b31-e1c0-4e66-bf5b-37dc3f9430e5 不在宿主账（`session-37316b31-e1c0-4e66-bf5b-37dc3f9430e5/` 与 `37316b31-e1c0-4e66-bf5b-37dc3f9430e5/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard` | blocked-host | null | null |
| sub-6b492b11 | child-session | 6b492b11-6198-45cd-86f8-e10f08b4206d | 37316b31-e1c0-4e66-bf5b-37dc3f9430e5 | ephemeral | host | tidy | blocked | cascade | null | 父会话 37316b31-e1c0-4e66-bf5b-37dc3f9430e5 不在宿主账（`session-37316b31-e1c0-4e66-bf5b-37dc3f9430e5/` 与 `37316b31-e1c0-4e66-bf5b-37dc3f9430e5/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard` | blocked-host | null | null |
| sub-a24b5090 | child-session | a24b5090-47fd-4360-a5f2-10b47742fecb | 37316b31-e1c0-4e66-bf5b-37dc3f9430e5 | ephemeral | host | tidy | blocked | cascade | null | 父会话 37316b31-e1c0-4e66-bf5b-37dc3f9430e5 不在宿主账（`session-37316b31-e1c0-4e66-bf5b-37dc3f9430e5/` 与 `37316b31-e1c0-4e66-bf5b-37dc3f9430e5/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard` | blocked-host | null | null |
| sub-bbd57f95 | child-session | bbd57f95-1314-4109-9fc6-634765bbf49d | 37316b31-e1c0-4e66-bf5b-37dc3f9430e5 | ephemeral | host | tidy | blocked | cascade | null | 父会话 37316b31-e1c0-4e66-bf5b-37dc3f9430e5 不在宿主账（`session-37316b31-e1c0-4e66-bf5b-37dc3f9430e5/` 与 `37316b31-e1c0-4e66-bf5b-37dc3f9430e5/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard` | blocked-host | null | null |
| sub-e792ac83 | child-session | e792ac83-f1a0-495c-872f-760358ff7fab | 37316b31-e1c0-4e66-bf5b-37dc3f9430e5 | ephemeral | host | tidy | blocked | cascade | null | 父会话 37316b31-e1c0-4e66-bf5b-37dc3f9430e5 不在宿主账（`session-37316b31-e1c0-4e66-bf5b-37dc3f9430e5/` 与 `37316b31-e1c0-4e66-bf5b-37dc3f9430e5/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard` | blocked-host | null | null |
| sub-32623bf1 | child-session | 32623bf1-cb09-414c-80c2-34afbc6b6b12 | 47ace96e-78cb-47d7-a407-a8c34c6d23c1 | ephemeral | host | tidy | blocked | cascade | null | 父会话 47ace96e-78cb-47d7-a407-a8c34c6d23c1 不在宿主账（`session-47ace96e-78cb-47d7-a407-a8c34c6d23c1/` 与 `47ace96e-78cb-47d7-a407-a8c34c6d23c1/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard` | blocked-host | null | null |
| sub-96723cf8 | child-session | 96723cf8-cda5-4d01-989e-85d277e780fa | 47ace96e-78cb-47d7-a407-a8c34c6d23c1 | ephemeral | host | tidy | blocked | cascade | null | 父会话 47ace96e-78cb-47d7-a407-a8c34c6d23c1 不在宿主账（`session-47ace96e-78cb-47d7-a407-a8c34c6d23c1/` 与 `47ace96e-78cb-47d7-a407-a8c34c6d23c1/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard` | blocked-host | null | null |
| sub-1e948d3b | child-session | 1e948d3b-2697-47be-a786-d7a61a36fe5f | 4fe04082-bb69-46b6-bd92-4d3926986aba | ephemeral | host | tidy | blocked | cascade | null | 父会话 4fe04082-bb69-46b6-bd92-4d3926986aba 不在宿主账（`session-4fe04082-bb69-46b6-bd92-4d3926986aba/` 与 `4fe04082-bb69-46b6-bd92-4d3926986aba/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard` | blocked-host | null | null |
| sub-6dd58906 | child-session | 6dd58906-d1a7-419e-b28a-327c880e53b9 | 4fe04082-bb69-46b6-bd92-4d3926986aba | ephemeral | host | tidy | blocked | cascade | null | 父会话 4fe04082-bb69-46b6-bd92-4d3926986aba 不在宿主账（`session-4fe04082-bb69-46b6-bd92-4d3926986aba/` 与 `4fe04082-bb69-46b6-bd92-4d3926986aba/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard` | blocked-host | null | null |
| sub-c29b1cef | child-session | c29b1cef-e4df-4153-9ff3-a516f1d58ad1 | 4fe04082-bb69-46b6-bd92-4d3926986aba | ephemeral | host | tidy | blocked | cascade | null | 父会话 4fe04082-bb69-46b6-bd92-4d3926986aba 不在宿主账（`session-4fe04082-bb69-46b6-bd92-4d3926986aba/` 与 `4fe04082-bb69-46b6-bd92-4d3926986aba/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard` | blocked-host | null | null |
| sub-0ce80ae8 | child-session | 0ce80ae8-269b-40a6-9e45-f5cc154191df | 518cc668-64c4-4c8f-a44a-dabf362bbf9c | ephemeral | host | tidy | blocked | cascade | null | 父会话 518cc668-64c4-4c8f-a44a-dabf362bbf9c 不在宿主账（`session-518cc668-64c4-4c8f-a44a-dabf362bbf9c/` 与 `518cc668-64c4-4c8f-a44a-dabf362bbf9c/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard` | blocked-host | null | null |
| sub-3f3a7c61 | child-session | 3f3a7c61-aec2-4d62-bd30-42486ea8041f | 518cc668-64c4-4c8f-a44a-dabf362bbf9c | ephemeral | host | tidy | blocked | cascade | null | 父会话 518cc668-64c4-4c8f-a44a-dabf362bbf9c 不在宿主账（`session-518cc668-64c4-4c8f-a44a-dabf362bbf9c/` 与 `518cc668-64c4-4c8f-a44a-dabf362bbf9c/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard` | blocked-host | null | null |
| sub-50498f82 | child-session | 50498f82-933c-4a28-91cf-994f6ef70776 | 518cc668-64c4-4c8f-a44a-dabf362bbf9c | ephemeral | host | tidy | blocked | cascade | null | 父会话 518cc668-64c4-4c8f-a44a-dabf362bbf9c 不在宿主账（`session-518cc668-64c4-4c8f-a44a-dabf362bbf9c/` 与 `518cc668-64c4-4c8f-a44a-dabf362bbf9c/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard` | blocked-host | null | null |
| sub-6d358302 | child-session | 6d358302-d5d3-47e2-b914-9b783790c206 | 518cc668-64c4-4c8f-a44a-dabf362bbf9c | ephemeral | host | tidy | blocked | cascade | null | 父会话 518cc668-64c4-4c8f-a44a-dabf362bbf9c 不在宿主账（`session-518cc668-64c4-4c8f-a44a-dabf362bbf9c/` 与 `518cc668-64c4-4c8f-a44a-dabf362bbf9c/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard` | blocked-host | null | null |
| sub-74955d65 | child-session | 74955d65-d553-4289-b9aa-ba3c95096e12 | 518cc668-64c4-4c8f-a44a-dabf362bbf9c | ephemeral | host | tidy | blocked | cascade | null | 父会话 518cc668-64c4-4c8f-a44a-dabf362bbf9c 不在宿主账（`session-518cc668-64c4-4c8f-a44a-dabf362bbf9c/` 与 `518cc668-64c4-4c8f-a44a-dabf362bbf9c/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard` | blocked-host | null | null |
| sub-17b25656 | child-session | 17b25656-f21f-4aa0-9b8c-e45216aa54eb | 6828e48e-2003-4ec4-8241-6b6944a1d9a8 | ephemeral | host | tidy | blocked | cascade | null | 父会话 6828e48e-2003-4ec4-8241-6b6944a1d9a8 不在宿主账（`session-6828e48e-2003-4ec4-8241-6b6944a1d9a8/` 与 `6828e48e-2003-4ec4-8241-6b6944a1d9a8/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard` | blocked-host | null | null |
| sub-18a78f70 | child-session | 18a78f70-3ad6-4256-9525-16e2e8ca2de9 | 6828e48e-2003-4ec4-8241-6b6944a1d9a8 | ephemeral | host | tidy | blocked | cascade | null | 父会话 6828e48e-2003-4ec4-8241-6b6944a1d9a8 不在宿主账（`session-6828e48e-2003-4ec4-8241-6b6944a1d9a8/` 与 `6828e48e-2003-4ec4-8241-6b6944a1d9a8/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard` | blocked-host | null | null |
| sub-3270bcd0 | child-session | 3270bcd0-6174-4119-895e-42a141482b71 | 72a9953b-3236-4751-8374-bab539af90e1 | ephemeral | host | tidy | blocked | cascade | null | 父会话 72a9953b-3236-4751-8374-bab539af90e1 不在宿主账（`session-72a9953b-3236-4751-8374-bab539af90e1/` 与 `72a9953b-3236-4751-8374-bab539af90e1/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard` | blocked-host | null | null |
| sub-65ae2fe4 | child-session | 65ae2fe4-87dc-43c3-8f01-3b99b658d730 | 72a9953b-3236-4751-8374-bab539af90e1 | ephemeral | host | tidy | blocked | cascade | null | 父会话 72a9953b-3236-4751-8374-bab539af90e1 不在宿主账（`session-72a9953b-3236-4751-8374-bab539af90e1/` 与 `72a9953b-3236-4751-8374-bab539af90e1/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard` | blocked-host | null | null |
| sub-a24fb24a | child-session | a24fb24a-89cf-4e9f-86b5-bfbe3e4e816e | 72a9953b-3236-4751-8374-bab539af90e1 | ephemeral | host | tidy | blocked | cascade | null | 父会话 72a9953b-3236-4751-8374-bab539af90e1 不在宿主账（`session-72a9953b-3236-4751-8374-bab539af90e1/` 与 `72a9953b-3236-4751-8374-bab539af90e1/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard` | blocked-host | null | null |
| sub-e980f9df | child-session | e980f9df-3c1a-484a-bd45-79298d70661d | 72a9953b-3236-4751-8374-bab539af90e1 | ephemeral | host | tidy | blocked | cascade | null | 父会话 72a9953b-3236-4751-8374-bab539af90e1 不在宿主账（`session-72a9953b-3236-4751-8374-bab539af90e1/` 与 `72a9953b-3236-4751-8374-bab539af90e1/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard` | blocked-host | null | null |
| sub-f4b850d3 | child-session | f4b850d3-c4cf-4b92-a6bd-2f8d37e580a0 | 72a9953b-3236-4751-8374-bab539af90e1 | ephemeral | host | tidy | blocked | cascade | null | 父会话 72a9953b-3236-4751-8374-bab539af90e1 不在宿主账（`session-72a9953b-3236-4751-8374-bab539af90e1/` 与 `72a9953b-3236-4751-8374-bab539af90e1/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard` | blocked-host | null | null |
| sub-7de9bcdd | child-session | 7de9bcdd-1c5d-41fe-90b0-586b4de36e12 | 7481613d-6e3a-4967-8091-2dc0a08b11e1 | ephemeral | host | tidy | blocked | cascade | null | 父会话 7481613d-6e3a-4967-8091-2dc0a08b11e1 不在宿主账（`session-7481613d-6e3a-4967-8091-2dc0a08b11e1/` 与 `7481613d-6e3a-4967-8091-2dc0a08b11e1/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard` | blocked-host | null | null |
| sub-ea836e06 | child-session | ea836e06-faf6-48a5-b57b-f3892c1fabff | 7481613d-6e3a-4967-8091-2dc0a08b11e1 | ephemeral | host | tidy | blocked | cascade | null | 父会话 7481613d-6e3a-4967-8091-2dc0a08b11e1 不在宿主账（`session-7481613d-6e3a-4967-8091-2dc0a08b11e1/` 与 `7481613d-6e3a-4967-8091-2dc0a08b11e1/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard` | blocked-host | null | null |
| sub-663e6b84 | child-session | 663e6b84-fbfd-4c29-a0e2-f926dc64f091 | ab45186e-9ced-47d8-b75e-c47e95a2da4d | ephemeral | host | tidy | blocked | cascade | null | 父会话 ab45186e-9ced-47d8-b75e-c47e95a2da4d 不在宿主账（`session-ab45186e-9ced-47d8-b75e-c47e95a2da4d/` 与 `ab45186e-9ced-47d8-b75e-c47e95a2da4d/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard` | blocked-host | null | null |
| sub-0e8b0437 | child-session | 0e8b0437-de93-4a13-8ec2-02ff0101ccc8 | c7f97875-ba27-4509-87f7-51c8ab573499 | ephemeral | host | tidy | blocked | cascade | null | 父会话 c7f97875-ba27-4509-87f7-51c8ab573499 不在宿主账（`session-c7f97875-ba27-4509-87f7-51c8ab573499/` 与 `c7f97875-ba27-4509-87f7-51c8ab573499/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard` | blocked-host | null | null |
| sub-151a2f46 | child-session | 151a2f46-1ea7-4174-b910-60a1b823de42 | c7f97875-ba27-4509-87f7-51c8ab573499 | ephemeral | host | tidy | blocked | cascade | null | 父会话 c7f97875-ba27-4509-87f7-51c8ab573499 不在宿主账（`session-c7f97875-ba27-4509-87f7-51c8ab573499/` 与 `c7f97875-ba27-4509-87f7-51c8ab573499/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard` | blocked-host | null | null |
| sub-47916695 | child-session | 47916695-b957-4f82-aab8-3637a4315898 | c7f97875-ba27-4509-87f7-51c8ab573499 | ephemeral | host | tidy | blocked | cascade | null | 父会话 c7f97875-ba27-4509-87f7-51c8ab573499 不在宿主账（`session-c7f97875-ba27-4509-87f7-51c8ab573499/` 与 `c7f97875-ba27-4509-87f7-51c8ab573499/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard` | blocked-host | null | null |
| sub-674bdb3a | child-session | 674bdb3a-3e0b-4fbb-ac2e-63d6c98ee133 | c7f97875-ba27-4509-87f7-51c8ab573499 | ephemeral | host | tidy | blocked | cascade | null | 父会话 c7f97875-ba27-4509-87f7-51c8ab573499 不在宿主账（`session-c7f97875-ba27-4509-87f7-51c8ab573499/` 与 `c7f97875-ba27-4509-87f7-51c8ab573499/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard` | blocked-host | null | null |
| sub-ee22108e | child-session | ee22108e-454d-4890-bd30-0e6487e8cf19 | c7f97875-ba27-4509-87f7-51c8ab573499 | ephemeral | host | tidy | blocked | cascade | null | 父会话 c7f97875-ba27-4509-87f7-51c8ab573499 不在宿主账（`session-c7f97875-ba27-4509-87f7-51c8ab573499/` 与 `c7f97875-ba27-4509-87f7-51c8ab573499/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard` | blocked-host | null | null |
| sub-28f3d2d9 | child-session | 28f3d2d9-bae1-4296-ab59-94aa24cdc626 | d88f0b78-7d9e-41c5-9270-e3f0b3a6a626 | ephemeral | host | tidy | blocked | cascade | null | 父会话 d88f0b78-7d9e-41c5-9270-e3f0b3a6a626 不在宿主账（`session-d88f0b78-7d9e-41c5-9270-e3f0b3a6a626/` 与 `d88f0b78-7d9e-41c5-9270-e3f0b3a6a626/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard` | blocked-host | null | null |
| sub-4fc3f393 | child-session | 4fc3f393-edb8-48e7-944e-1f44d075afef | d88f0b78-7d9e-41c5-9270-e3f0b3a6a626 | ephemeral | host | tidy | blocked | cascade | null | 父会话 d88f0b78-7d9e-41c5-9270-e3f0b3a6a626 不在宿主账（`session-d88f0b78-7d9e-41c5-9270-e3f0b3a6a626/` 与 `d88f0b78-7d9e-41c5-9270-e3f0b3a6a626/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard` | blocked-host | null | null |
| sub-a906fac2 | child-session | a906fac2-92d7-4050-a97a-4557c41f7ea8 | d88f0b78-7d9e-41c5-9270-e3f0b3a6a626 | ephemeral | host | tidy | blocked | cascade | null | 父会话 d88f0b78-7d9e-41c5-9270-e3f0b3a6a626 不在宿主账（`session-d88f0b78-7d9e-41c5-9270-e3f0b3a6a626/` 与 `d88f0b78-7d9e-41c5-9270-e3f0b3a6a626/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard` | blocked-host | null | null |
| sub-0f1c1df1 | child-session | 0f1c1df1-eeeb-4337-9412-06222126d1d1 | df0c24da-1c61-4cf9-9089-56d7864c46e9 | ephemeral | host | tidy | blocked | cascade | null | 父会话 df0c24da-1c61-4cf9-9089-56d7864c46e9 不在宿主账（`session-df0c24da-1c61-4cf9-9089-56d7864c46e9/` 与 `df0c24da-1c61-4cf9-9089-56d7864c46e9/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard` | blocked-host | null | null |
| sub-11141ad5 | child-session | 11141ad5-f7d5-4a7c-a2cb-a9a2cd195502 | df0c24da-1c61-4cf9-9089-56d7864c46e9 | ephemeral | host | tidy | blocked | cascade | null | 父会话 df0c24da-1c61-4cf9-9089-56d7864c46e9 不在宿主账（`session-df0c24da-1c61-4cf9-9089-56d7864c46e9/` 与 `df0c24da-1c61-4cf9-9089-56d7864c46e9/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard` | blocked-host | null | null |
| sub-324d369c | child-session | 324d369c-fb4f-4c15-91e1-c235ae14f48d | df0c24da-1c61-4cf9-9089-56d7864c46e9 | ephemeral | host | tidy | blocked | cascade | null | 父会话 df0c24da-1c61-4cf9-9089-56d7864c46e9 不在宿主账（`session-df0c24da-1c61-4cf9-9089-56d7864c46e9/` 与 `df0c24da-1c61-4cf9-9089-56d7864c46e9/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard` | blocked-host | null | null |
| sub-6f9c3f37 | child-session | 6f9c3f37-eec1-401f-a0af-a62738394d2f | df0c24da-1c61-4cf9-9089-56d7864c46e9 | ephemeral | host | tidy | blocked | cascade | null | 父会话 df0c24da-1c61-4cf9-9089-56d7864c46e9 不在宿主账（`session-df0c24da-1c61-4cf9-9089-56d7864c46e9/` 与 `df0c24da-1c61-4cf9-9089-56d7864c46e9/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard` | blocked-host | null | null |
| sub-fd22d317 | child-session | fd22d317-eb8b-4f9c-a930-586bb6bc7bf0 | df0c24da-1c61-4cf9-9089-56d7864c46e9 | ephemeral | host | tidy | blocked | cascade | null | 父会话 df0c24da-1c61-4cf9-9089-56d7864c46e9 不在宿主账（`session-df0c24da-1c61-4cf9-9089-56d7864c46e9/` 与 `df0c24da-1c61-4cf9-9089-56d7864c46e9/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard` | blocked-host | null | null |
| sub-6b9da806 | child-session | 6b9da806-0632-48ff-a3f5-02dcecd45849 | e5fd9fb7-cd4b-4dca-8af1-f19408f47916 | ephemeral | host | tidy | blocked | cascade | null | 父会话 e5fd9fb7-cd4b-4dca-8af1-f19408f47916 不在宿主账（`session-e5fd9fb7-cd4b-4dca-8af1-f19408f47916/` 与 `e5fd9fb7-cd4b-4dca-8af1-f19408f47916/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard` | blocked-host | null | null |
| sub-e6cfa0f3 | child-session | e6cfa0f3-7503-47bd-8fea-60cd37487bbd | e5fd9fb7-cd4b-4dca-8af1-f19408f47916 | ephemeral | host | tidy | blocked | cascade | null | 父会话 e5fd9fb7-cd4b-4dca-8af1-f19408f47916 不在宿主账（`session-e5fd9fb7-cd4b-4dca-8af1-f19408f47916/` 与 `e5fd9fb7-cd4b-4dca-8af1-f19408f47916/` 目录均缺失）→ 归档态不可判；契约 §4.1 父行缺席例外（父 id 已填、判据 = 目录缺失），交 `aind-feature-discard` | blocked-host | null | null |
| gho-64ddc259 | session | session-64ddc259-1712-483e-907b-68ae9d4cbda4 | null | ephemeral | host | tidy | blocked | audit | null | 宿主投影仍有记录；会话目录缺失（session_dir_present=false，on_disk=false，ghost_kind=both）→ 无归档通道；交 `aind-feature-discard`（[禁止] 以目录缺失自证会话不存在） | blocked-host | null | null |
| gho-7d6abda0 | session | session-7d6abda0-75f1-4143-8ffc-e30aca5d8a93 | null | ephemeral | host | tidy | blocked | audit | null | 宿主投影仍有记录；会话目录缺失（session_dir_present=false，on_disk=false，ghost_kind=both）→ 无归档通道；交 `aind-feature-discard`（[禁止] 以目录缺失自证会话不存在） | blocked-host | null | null |
| gho-7ece9a84 | session | session-7ece9a84-f391-4f7a-a91f-304904c78ea6 | null | ephemeral | host | tidy | blocked | audit | null | 宿主投影仍有记录；会话目录缺失（session_dir_present=false，on_disk=false，ghost_kind=both）→ 无归档通道；交 `aind-feature-discard`（[禁止] 以目录缺失自证会话不存在） | blocked-host | null | null |
| arc-3430066f | session | session-3430066f-0400-4cff-b26c-9016347586d7 | null | ephemeral | host | tidy | archived | archive-session | delete-session | `archivedSessionIds` 命中且目录在场（2.11 MB，idle=6.70d）；既有归档，本轮只读枚举为可删候选（交 `aind-feature-discard`，前置 = 代码工作已入 git + 授权 + dry-run） | null | null | null |
| arc-33592190 | session | session-33592190-84f3-44ac-aa68-f09f29764bf8 | null | ephemeral | host | tidy | archived | archive-session | delete-session | `archivedSessionIds` 命中且目录在场（5.65 MB，idle=5.78d）；既有归档，本轮只读枚举为可删候选（交 `aind-feature-discard`，前置 = 代码工作已入 git + 授权 + dry-run） | null | null | null |
| arc-d734619b | session | session-d734619b-2260-40ba-bc57-5591824d65d6 | null | ephemeral | host | tidy | archived | archive-session | delete-session | `archivedSessionIds` 命中且目录在场（1.80 MB，idle=4.81d）；既有归档，本轮只读枚举为可删候选（交 `aind-feature-discard`，前置 = 代码工作已入 git + 授权 + dry-run） | null | null | null |
| arc-2007a2a0 | session | session-2007a2a0-1371-4e47-9846-23866cc66d76 | null | ephemeral | host | tidy | archived | archive-session | delete-session | `archivedSessionIds` 命中且目录在场（1.85 MB，idle=4.56d）；既有归档，本轮只读枚举为可删候选（交 `aind-feature-discard`，前置 = 代码工作已入 git + 授权 + dry-run） | null | null | null |
| arc-52a38f85 | session | session-52a38f85-dca5-40fe-a9d5-468aa8cfe989 | null | ephemeral | host | tidy | archived | archive-session | delete-session | `archivedSessionIds` 命中且目录在场（1.86 MB，idle=4.56d）；既有归档，本轮只读枚举为可删候选（交 `aind-feature-discard`，前置 = 代码工作已入 git + 授权 + dry-run） | null | null | null |
| arc-dad913a4 | session | session-dad913a4-dbc1-428d-b49c-adb3dc20b5ba | null | ephemeral | host | tidy | archived | archive-session | delete-session | `archivedSessionIds` 命中且目录在场（1.78 MB，idle=4.56d）；既有归档，本轮只读枚举为可删候选（交 `aind-feature-discard`，前置 = 代码工作已入 git + 授权 + dry-run） | null | null | null |
| arc-f11b2b65 | session | session-f11b2b65-857d-470e-a736-eec0c6124583 | null | ephemeral | host | tidy | archived | archive-session | delete-session | `archivedSessionIds` 命中且目录在场（1.88 MB，idle=4.56d）；既有归档，本轮只读枚举为可删候选（交 `aind-feature-discard`，前置 = 代码工作已入 git + 授权 + dry-run） | null | null | null |
| arc-51819535 | session | session-51819535-5ca7-4ab3-9204-433cccfe14d0 | null | ephemeral | host | tidy | archived | archive-session | delete-session | `archivedSessionIds` 命中且目录在场（1.96 MB，idle=4.14d）；既有归档，本轮只读枚举为可删候选（交 `aind-feature-discard`，前置 = 代码工作已入 git + 授权 + dry-run） | null | null | null |
| arc-ff9db493 | session | session-ff9db493-ffe9-4cb6-812a-648a929426cd | null | ephemeral | host | tidy | archived | archive-session | delete-session | `archivedSessionIds` 命中且目录在场（2.54 MB，idle=2.57d）；既有归档，本轮只读枚举为可删候选（交 `aind-feature-discard`，前置 = 代码工作已入 git + 授权 + dry-run） | null | null | null |
| arc-d8fda88a | session | session-d8fda88a-7994-4e76-84a0-14d570059a7f | null | ephemeral | host | tidy | archived | archive-session | delete-session | `archivedSessionIds` 命中且目录在场（2.61 MB，idle=1.55d）；既有归档，本轮只读枚举为可删候选（交 `aind-feature-discard`，前置 = 代码工作已入 git + 授权 + dry-run） | null | null | null |
| arc-b78033aa | session | session-b78033aa-f861-48d4-bf34-4e637f9ba7a9 | null | ephemeral | host | tidy | archived | archive-session | delete-session | `archivedSessionIds` 命中且目录在场（1.69 MB，idle=0.95d）；既有归档，本轮只读枚举为可删候选（交 `aind-feature-discard`，前置 = 代码工作已入 git + 授权 + dry-run） | null | null | null |
| arc-1f888de4 | session | session-1f888de4-9e49-47fd-be3d-2a852b47793f | null | ephemeral | host | tidy | archived | archive-session | delete-session | `archivedSessionIds` 命中且目录在场（2.66 MB，idle=0.60d）；既有归档，本轮只读枚举为可删候选（交 `aind-feature-discard`，前置 = 代码工作已入 git + 授权 + dry-run） | null | null | null |

## 体积预算（测量 · 软监控）

| 分项 | 字节 | 件数 | 预算字节 | over | 30天净增(行) |
|---|---|---|---|---|---|
| runs | 11421765 | 1734 | 12582912 | false | 3720 |
| raw_manifest | 16105 | 1 | 1048576 | false | 44 |
| events | 728369 | 2 | 2097152 | false | 734 |
| archive | 7116173 | 2050 | 8388608 | false | 30740 |

- `volume_report.py` 原值引用（`volume.json`）；`any_over=false` → 四分项均在线内，无超线观察项需登记。

## 动作结果（证据）

### 游离态固化（无条件）

| 目录 | 分支 | 提交 hash | 合并 master 同步 | 推送 |
|---|---|---|---|---|
| — | — | — | — | 无游离态对象可固化：本地工作树仅 M（执行入口）、feature 态 0、其他 / 无会话游离态 0 |

- 处置判定（`worktree_classify.py --idle-days 2`）：M 的 `disposal=solidify`、`owner=aind-feature-admit`（工作区脏，生成物 `M .dsh/.aindops-manifest.json`）。本 skill [禁止] 发起 git 写动作 → 保留并交 `aind-feature-admit` 收口。

### 清理（代码终端态）

| 对象类型 | 标识 | 结果 |
|---|---|---|
| — | — | 本地无代码终端态对象可清理；本 skill [禁止] 执行删除（清单交 `aind-feature-discard`） |

### 环境回收（目标机分支派生对象）

| 对象 | 分支 | 目标机工作树 | ns | 镜像 tag |
|---|---|---|---|---|
| 见「派生残留（无主）」/「已合并载体残留（无主）」 | 归属分支见各表 | 8 棵残留（清单化，未删除） | 4 个（清单化，未删除） | 0（零工作负载项目无应用镜像） |

- 主回收（`aind-feature-admit`）未覆盖目标机存量；本 skill 只读枚举 + 出清单，交 `aind-feature-discard` 乙（git 对象）/ 丙（ns）档经入口执行。未声明部署入口时跳过并记原因——本轮入口可用（`POSIX_SHELL=D:/Program Files/Git/bin/bash.exe`），但回收动词归 discard，本 skill 不调用。

### 应用制品 / 缓存占用（建议清理 · 人工确认）

| 命名空间 / 仓库 | tag 数 | 占用 | 活跃分支引用 | 建议 |
|---|---|---|---|---|
| `aindops/runner-node` | 1（`26`） | 145.27 MB（layer 合计） | 0（机器级共享 runner） | 保留（测试基础设施，非应用制品） |
| `aindops/runner-python` | 1（`3.14`） | 86.67 MB | 0（机器级共享 runner） | 保留（测试基础设施） |
| `andops/runner-go` | 1（`1.27`） | 302.47 MB | 0 | 保留；旧命名空间，建议机器域治理（改名残留） |
| `andops/runner-node` | 1（`26`） | 145.27 MB | 0 | 与 `aindops/runner-node` 同为 145.27 MB（重复副本）→ 机器域治理 |
| `andops/runner-python` | 1（`3.14`） | 86.67 MB | 0 | 与 `aindops/runner-python` 同为 86.67 MB（重复副本）→ 机器域治理 |
| `aindops` 应用命名空间 | 0 | 0 | 0 | 无需清理（零工作负载项目，`build` 幂等零镜像） |
| `~/.aindops/tmp/aindops`（一次性域 / 构建缓存） | — | 0.50 MB | — | 入口 `prune --scope tmp`（人工确认；4 个 ns 残留目录 + 3 个 `.err`） |
| registry 总量（含他项目 `myagent` / `mynewapi`） | — | 未观测 | — | 机器岗容量画像（线下）未提供；无 registry 存储路径 / `docker` 不可用 → 容量记未观测 |

- 依据：machine 115 的 Registry API 只读枚举（`/v2/_catalog` + 逐 tag manifest layer 合计，read-only）与本 skill 分支台账 / 集群 ns 对账。**本 skill 不自动删**：人工从本报告确认后经入口 `prune --scope images|ns|tmp [--dry-run]` 执行（候选通道 / 保留集判据 = `norms/flow/AGENTS-deploy.md` §3.2）。`andops/*` 为改名前的旧命名空间副本，属**机器域**制品，建议交 `aind-machine-*` 治理（不在本项目 `prune` 候选面）。

### 回收（会话闲置，保留分支）

| 对象 | 沙箱 | 会话 | 分支（保留） |
|---|---|---|---|
| — | — | 12 条闲置 top-level（见「纯会话回收」） | 无 feature 分支（本地分支 0） |

### 纯会话回收（master / 游离会话，仅归档）

| 类别 | 会话 | 闲置 | 结果 |
|---|---|---|---|
| master 会话 | `ses-00b0cf41`（简化记忆文章系列规范立项） | 9.05d | 已归档（cleanup=unknown） |
| master 会话 | `ses-185b31aa`（/aind-workitem-register ## change 提名） | 7.77d | 已归档（cleanup=unknown） |
| master 会话 | `ses-5164af6f`（hello） | 7.70d | 已归档（cleanup=unknown） |
| master 会话 | `ses-3afb36dc`（Tidy AI Development Environment） | 6.70d | 已归档（cleanup=unknown） |
| master 会话 | `ses-17378c7c`（会话生命周期与声明面） | 6.14d | 已归档（cleanup=unknown） |
| master 会话 | `ses-29da8618`（/openspec-explore 切换到 session-3359） | 5.90d | 已归档（cleanup=unknown） |
| master 会话 | `ses-29310615`（Feature Admit Command） | 5.73d | 已归档（cleanup=unknown） |
| master 会话 | `ses-90858394`（AI Feature Admit Session） | 4.67d | 已归档（cleanup=unknown） |
| master 会话 | `ses-61c5bdf7`（Feature admit command） | 4.11d | 已归档（cleanup=unknown） |
| master 会话 | `ses-b57b9bdb`（未解决需求与问题统计） | 3.91d | 已归档（cleanup=unknown） |
| master 会话 | `ses-15a10362`（探讨aind自动更新与提交） | 2.67d | 已归档（cleanup=unknown） |
| master 会话 | `ses-a69a4f58`（AINd Feature Admit Command） | 2.61d | 已归档（cleanup=unknown） |

### 会话明细（master 会话展开）

| 会话 | 状态 | 闲置 | 处置 |
|---|---|---|---|
| `ses-00b0cf41`「简化记忆文章系列规范立项」 | 闲置 | 9.05d | 已归档（可恢复） |
| `ses-185b31aa`「/aind-workitem-register ## change 提名」 | 闲置 | 7.77d | 已归档（可恢复） |
| `ses-5164af6f`「hello」 | 闲置 | 7.70d | 已归档（可恢复） |
| `ses-3afb36dc`「Tidy AI Development Environment」 | 闲置 | 6.70d | 已归档（可恢复） |
| `ses-17378c7c`「会话生命周期与声明面」 | 闲置 | 6.14d | 已归档（可恢复） |
| `ses-29da8618`「/openspec-explore 切换到 session-3359」 | 闲置 | 5.90d | 已归档（可恢复） |
| `ses-29310615`「Feature Admit Command」 | 闲置 | 5.73d | 已归档（可恢复） |
| `ses-90858394`「AI Feature Admit Session」 | 闲置 | 4.67d | 已归档（可恢复） |
| `ses-61c5bdf7`「Feature admit command」 | 闲置 | 4.11d | 已归档（可恢复） |
| `ses-b57b9bdb`「未解决需求与问题统计」 | 闲置 | 3.91d | 已归档（可恢复） |
| `ses-15a10362`「探讨aind自动更新与提交」 | 闲置 | 2.67d | 已归档（可恢复） |
| `ses-a69a4f58`「AINd Feature Admit Command」 | 闲置 | 2.61d | 已归档（可恢复） |
| `ses-43968acd`「登记文章规范三项问题」 | 活跃 | 1.58d | keep（未过阈值） |
| `ses-2ba0fe3c`「Aind Feature Admit Session」 | 活跃 | 1.57d | keep（未过阈值） |
| `ses-c5f0614a`「AINd Feature Admit Command」 | 活跃 | 1.52d | keep（未过阈值） |
| `ses-0bf82af0`「Compaction Failed to Summarize」 | 活跃 | 1.52d | keep（未过阈值） |
| `ses-01740a34`「继续完成回话后续任务」 | 活跃 | 1.31d | keep（未过阈值） |
| `ses-c09496df`「Aind feature admit command」 | 活跃 | 0.05d | keep（未过阈值） |
| `ses-eed6a9f5`「探索审计规划与审计技能」 | 活跃 | 0.03d | keep（未过阈值） |
| `ses-1c57ce83`「Run aind-env-tidy command」 | 活跃 | 0.01d | keep（执行入口会话，会话 id 级保护） |

### 保留

| 对象 | 原因 |
|---|---|
| M（master worktree） | 执行入口 / 部署基准，固定 keep；工作区仅生成物 `.dsh/.aindops-manifest.json` 修改（归 `aind-feature-admit` 收口） |
| 当前会话 `ses-1c57ce83` | 会话 id 级保护（执行入口会话，[禁止] 归档） |
| 7 条未过阈 top-level 会话 | 活跃（file-mtime 闲置 < 2 天；第 8 条为当前会话，单列上行） |
| 7 条子会话（父本轮归档） | 随父归档级联 / 继承（不单列归档动作，F-138） |
| 目标机部署基准工作树 `/root/.aindops/worktrees/andops/master` | 部署基准（`master` checkout），固定 keep，不成候选行 |
| 本地 feature 分支 / change | `openspec` 活跃 change 0、本地 feature 分支 0 → 无常驻在途对象 |

### 卡死

| 对象 | 原因 | 建议 |
|---|---|---|
| 子会话 ×62（父会话 id 见 C 表 `parent_object_id`） | 父会话不在宿主账（`session-0166fc5e-9d80-41cb-a1be-a81559f4d4a5` 等目录均缺失）；DSH 不支持子会话单独归档（F-138 实证）→ `blocked-host` | 交 `aind-feature-discard` 逐对象裁决；如需清理须先修复宿主侧父子会话通道（登记台账候选） |

### 异常

| 停止点 | 原因 |
|---|---|
| 回收触发（`scheduled_trigger`） | 未注册：宿主定时任务面无本项目会话面增量轮（声明周期 `skills.aind-env-tidy.reclaim_trigger.interval_hours=6`）；最近一轮 tidy 为 2026-11-28，间隔 16 天 → 记因保留 follow-up，不阻断本轮 |
| 盘点（stashes） | target 面 `unobserved:git-failed:stash-log`（bare 仓无工作树，`git stash list` 不适用）；旁证 `for-each-ref refs/stash` 零命中，[禁止] 当「空集」事实 |
| 目标机分支判定 | `feature/refine-ledger-typology`：`undecidable:object-not-local`（本机缺该对象，祖先判定不可得）→ 未判定，交 discard 删前复验 |
| 制品容量 | 机器岗 registry 占用画像（线下）未提供；registry 存储路径与 `docker` 均不可得 → 容量未观测，本报告只列 tag 与 Registry API 尺寸 |
| 报告体例校验 | `check_report_schema.py --type governance` 对 `档位（profile）=apply` 报「取值非法」（检查器 `PROFILE_VALUES={delivery,smoke}` 未覆盖 `report-contract.md` §三 允许的 `apply` / `report-only`）→ 假红；六必填节 / 节序 / 非空面 0 finding（判据见 `report-contract.md` §五） |
| 生命周期校验 | `check_lifecycle_object_list.py` 全仓 3 处**存量红**（`dev-notes/feature/2026.12.11-add-project-audit-system/lifecycle.json` objects[2]：`state=pending` / `owner=host` 与 A 表不符 / `blocked` 用作备注）；本文件 104 行 0 问题；存量红入「待登记清单」 |
| master 工作区 | `.dsh/.aindops-manifest.json` 生成物修改（历史滞留，非本轮产物）→ 归 `aind-feature-admit` 收口提交；本 skill [禁止] 发起 git 写动作 |

### 声明落点之外的游离物（物主清理 · 验收）

| 对象 | 位置 | 规模 | owner | 动作 | 验收判据 | 上轮状态 |
|---|---|---|---|---|---|---|
| `~/.andops` → `/root/.aindops` 兼容符号链接 | 目标机 home 根 | 0（符号链接） | 未归类 | 保守保留 + 报告标注待归类（机器域重命名遗留，[禁止] 本 skill 删除） | 下轮仍记「未归类」并附一次归类建议 | 首次 |
| 本地树根未跟踪散落件 | 本地 M | 0 | — | 无需处置（`git status --porcelain -uall` 仅 `.dsh/.aindops-manifest.json` 生成物修改，属受管面） | 下一轮仍为零 | 首次 |

- 依据：目标机只读盘点（`ls` / `du`）+ owner 三分；本 skill [禁止] 自行删除 / 移动 / 处置。

## 实施发现 / 待登记清单（交 aind-workitem-register）

| 编号建议 | 类型 | 一句话 | 证据（短指针） | 建议领域 / 去向 |
|---|---|---|---|---|
| （待登记） | F | 存量迭代 C 实例出现状态闭集外取值：`state=pending`、`owner=host`（A 表 `remote-ref` 应为 `repo`）、`blocked` 列被写成备注 → 全仓 `check_lifecycle_object_list.py` 3 处红 | `dev-notes/feature/2026.12.11-add-project-audit-system/lifecycle.json` objects[2]；`194bc057`（引入提交「三件套草案 + C 实例表（分层表态待人确认）」）；判据 `lifecycle-object-contract.md` §4.2 / §4.4 | skill；`fix-legacy-lifecycle-instances-2`（拟立；按 A/B/C 闭集归一并收紧存量豁免） |
| （待登记） | F | 62 条父缺失子会话无清理通道：父 top-level 已从宿主账删除、子会话目录仍在（`delete_session` 未级联；子会话无单独归档通道，F-138 实证）→ 只能记 `blocked-host` | 本轮盘点 `sessions[]` 69 条子会话；18 个父 id 的 `session-<id>/` 与 `<id>/` 目录均缺失（逐条 `Test-Path` 探针）；`lifecycle-object-contract.md` §4.1 父行缺席例外 | 回收；`fix-orphan-child-session-reclaim`（拟立；宿主侧级联删除或提供孤儿子会话回收通道） |
| （观察） | F | 回收触发未注册：`add-session-reclaim-trigger`（D-19）已交付「宿主定时 + 会话面增量轮」，但宿主 `scheduled_trigger` 槽位无本项目任务（最近一轮 tidy 2026-11-28，间隔 16 天） | 本轮 `schedule_list` 仅见跨项目「每日流水线」任务；`.dsh/aindops.yaml` `reclaim_trigger.interval_hours=6`；D-19 登记行 | 环境；宿主侧核验调度注册（可并入上一条或独立登记，由 register 轮裁决） |

- 本 skill 只保证每条带证据与去向；**登记动作未在本轮执行**，交 master 侧 `aind-workitem-register`（判型 / 查重 / 评分由该能力与 `aind-workitem-grade` 裁决）。本轮同步缺陷已入「异常」，不改台账（单写者 + 独立提交纪律）。

## 结果

- **本轮结论**：归档 12 条闲置 top-level 会话（`archive_session`，可恢复）、代码对象 / 制品零删除；残留（8 已合并载体 / 4 派生 ns / 4 目标机分支 / 24 已归档会话 / 3 幽灵会话）已入交接面交 `aind-feature-discard`；体积四分项在线内。
- **处置计数**：固化 0 / 清理 0（本 skill 不执行删除）/ 归档 12（会话） / 保留 8（top-level）+ 7（子会话继承）/ 卡死 62（子会话 blocked-host）
- **遗留项**：62 条父缺失子会话无归档 / 删除通道（交 discard 逐对象裁决；需宿主侧父子会话通道修复）；回收触发未注册（需宿主定时任务登记）；target stash 面与 registry 容量未观测；master 生成物滞留改动交 `aind-feature-admit`。

## 口径与记因（原值引用）

- `source_reasons`：`{"project":"dsh","sessions":"attribution=ok; orphan-dirs=17; projection-only=5; skipped=cwd-mismatch:23, subagent-archived:36; source=dsh-projcache"}`
- `target_branches_source=observed`；`target_worktrees_source=observed`；`archived_sessions_source=dsh`；`ghost_sessions_source=observed`；`stashes_source` 见「stash 残留」节。
- 会话闲置取源 = `session.v4.jsonl.zstd` 的**文件** mtime（`idle_source=file-mtime`）；子会话归档态按父态投影（本引擎不建模父子 → 由本 skill 按 `governance-standards.md` §五 处置）。
- 集群观测：`ssh root@10.126.126.1` 只读 `kubectl get ns -o json` + 逐 ns `get pods/pvc/jobs` + `helm list` + Registry API `GET`；[禁止] 直连集群执行变更。
- 四态账：本 skill 无删除动作 → 仅会话归档（`archive-session`，`archived`）；代码对象 / ns / 镜像 tag 的 `已回收 / 已不存在 / 不应删 / 失败` 四态由 `aind-feature-discard` 执行时记账。
- **时效（补充）**：盘点时刻 master tip = `97d11da6`（12:21:58）；本轮运行期间并发台账写链把 tip 推到 `9884ad3d`（`docs(ledger): register / update F-220`，12:31–12:32），本报告提交于 `325b45a0`。盘点数据面与 C 表以 `97d11da6` 时刻为准；目标机祖先判定与本地对象存在性不受并发提交影响。台账现有行已含 F-220（并发轮登记），本报告「待登记清单」编号待 register 轮取 `max+1`。

## 图例

- 短把手：M = `D:/code/andops`（master worktree，完整路径只在图例出现一次）；W# 本轮无（本地 feature 工作树 0）。
- 机器：115 = 目标测试机 `10.126.126.1`（`.dsh/machines/active=115`，`deploy/envs/test.env`），root。
- 会话：`ses-<id 前 8 位>` = top-level；`sub-*` = 子会话；`gho-*` = 幽灵会话；`arc-*` = 既有已归档会话。标题见「会话明细」/「已归档会话」。
- 目标机部署基准：`/root/.aindops/worktrees/andops/master`（固定 keep，不成候选行）。
- 对象类型 / 动作 / 状态闭集见 `skills/_shared/references/lifecycle-object-contract.md` §二 / §三 / §4.2；四态账见 `reclaim-contract.md` §三。
