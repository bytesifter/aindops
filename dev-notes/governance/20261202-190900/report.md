# worktree 环境治理报告 20261202-190900

- 时间：2026-12-02 19:09:00（总览先落盘）；结果节补落 2026-12-02 19:26
- 应用：aindops（dsh 源链解析；盘点 projectID 未回填，`project_id_source=dsh`）
- 执行入口：M（`D:/code/andops`，master worktree，checkout 在 `master`）
- entry_fingerprint：branch `master` / worktree `D:/code/andops` / host `LAPTOP-54A5IK37` / session `session-8b1682ee-bf38-401b-b08d-74156771a481`（宿主会话映射 `N/A（dsh 不支持 会话映射）`）
- 数据面：dsh 装配面 · `session_source=dsh` · `worktree_source=git`（宿主无注册表 → E3 记 `N/A（无注册表）`）· `idle_source=file-mtime`；`data_plane`：changes=ok · sessions=ok · attribution=ok · worktrees=ok · target_branches=ok*（口径失效按未观测处理，见「异常」）· stashes=local=git / target=unobserved:git-failed:stash-log
- 盘点取源：`inventory_source=self-run:复用候选 dev-notes/analysis/20261116-worktree-audit-closeout-inflight/report.md 已过期（其盘点 tip 7f94ff98 ≠ 当前 5c7c437e，报告自声明「tip 推进即过期」，且仅 markdown 无引擎可消费 JSON）→ 自跑 worktree_inventory.py 全量口径（inventory_scope=全量，无 filter）`
- 受众面：人读面 = 要点/项目总览/残区/图例；交接面 = 候选对象（未合并）+ 派生残留（无主）+ 已合并载体残留（无主）+ 目标机分支残留（无主）+ 已归档会话（可删候选）+ stash 残留；机器读面 = 无
- 操作档（profile）：apply
- 环境看管规范版本：`norms/flow/governance-standards.md` 2.9
- 会话闲置阈值：2 天（取源：`.dsh/aindops.yaml` `skills.aind-env-tidy.idle_days=2`；dsh `idle_source=file-mtime`）

## 要点（先看这里）

- 需要你处理：5 项 — ① 盘点引擎目标机点位路径错位（探针 `~/.andops/repos/aindops.git` 不存在，实际仓为 `andops.git`），本轮目标机分支面 / stash 目标面 / 游离树三面按「未观测」处理，已登记 **F-187（P0 待修）**；② 旧根 `~/.andops/worktrees/andops/feature/` 下 9 棵目标机树（596M）待乙档（6 旧 + 3 棵 11-29 迭代树新增）；③ 本地 3 棵已合并载体（converge-article-docs / inflight-ledger-closeout / norm-gate-hygiene，上轮 admit 已交办）仍残留；④ 已归档会话目录仍占盘待删除授权：盘点命中 10 条（约 19.4MB）+ 本轮新增归档 15 条（约 20.8MB）；⑤ `~/.andops/tmp/andops` 上轮验收「下轮清空」未达成（896K / 4 项），且 `runs/` 体积继续超线（20,608,177 字节 > 12,582,912 字节，F-183 复核仍待修）。
- 本轮动作：固化 0 / 清理 0（本 skill 不执行代码对象删除）/ 回收 15（纯会话归档，不删；58 条闲置子会话归档通道 N/A 保留）；登记 F-187（P0）/ D-47（P1，目标机双根收敛，145127 交办补落账）。
- 未完成 / 异常：master 工作区脏 3 件属并发在飞会话（`6828e48e…`「OpenSpec 技能调用基准测试设计」），收口归 `aind-feature-admit`（admit 未收口）；master 领先 `origin/master` 9 笔未推送（push-master 归 admit 域；本轮台账事件已按引擎语义顺带推出）；`add-injection-policy-benchmark` 在盘点快照后由并发会话翻为 complete 30/30（openspec 状态以实时为准）。

## 项目总览

| 会话 | worktree | branch | changes | 状态 | 处置 |
|---|---|---|---|---|---|
| master 会话 ×86（明细见「会话明细」） | M | master | [add-benchmark-minimal-rerun:in-progress]（master 直驻，无分支） | 1 并发在飞 + 12 活跃 + 73 闲置 | 保留；15 条闲置 top-level 归档；58 条闲置子会话通道 N/A 保留 |
| `10ef398c…`「询问助手当前所处模式」 | - | - | - | 活跃（1.0d） | 保留（游离会话，阈值内） |

- M = master worktree（部署基准，固定 keep，不成候选行，F-86）；3 棵 feature worktree 均无会话挂接（`active_session=false`），归「残区」与「已合并载体残留（无主）」。
- 盘点记因（原值）：`orphan-dirs=15; skipped=cwd-mismatch:21, subagent-archived:2; source=dsh-projcache`；`db_probe` 空（dsh 源链不发起 opencode 查询）。

## 残区（无会话对象）

| 对象类型 | 对象 | worktree | branch | 说明 |
|---|---|---|---|---|
| worktree | W1 converge-article-docs | W1 | feature/converge-article-docs | 已合并干净、无会话；乙档候选（见契约小节） |
| worktree | W2 inflight-ledger-closeout | W2 | feature/inflight-ledger-closeout | 已合并干净、无会话；乙档候选 |
| worktree | W3 norm-gate-hygiene | W3 | feature/norm-gate-hygiene | 已合并干净、无会话；乙档候选 |

## 游离态固化

本轮无游离态（detached、无会话）对象可固化：3 棵 feature worktree 均有分支承载且工作区干净（非游离态）；master 树脏 3 件属并发在飞会话（`.dsh/.aindops-manifest.json` 为 CLI 生成物 + 两个在飞 change 的 tasks.md，归 admit / qualify 域，本 skill 不固化）；游离会话 1 条活跃保留。

## 清理审计（只读）

- 已合并代码对象主回收归 `aind-feature-admit`（漏项与存量归 `aind-feature-discard`）；本 skill 只审计 + 出清单，**0 删除**。
- 本地 3 棵载体（W1..W3）四项终态核查：① 本地工作树 git 注册 / 目录仍在（未收敛）② 本地分支仍在（未收敛）③ 目标机同名树仍在（本轮按未观测处理——点位错位；ls 观察佐证旧根 `feature/` 下同名 3 树在位）④ 宿主注册表 `N/A（worktree_source=git，无注册表）`。四态入「已合并载体残留（无主）」，交 `aind-feature-discard` 乙档（按授权单元立目：工作树 + 分支 ref，F-87）。
- 孤儿记录对账：`worktree_source=git` → 无 `orphan_records`，本项记 `N/A（无注册表）`；`.agents/worktrees/` 下无空壳残目录（上轮残区两目录已消失，复核推进：已处置）。
- 目标机分支 / stash / 游离树三面：引擎探针路径不存在（F-187），按未观测处理，见各契约小节与「异常」。

## 候选对象（未合并）

| 对象 | 类型 | change | 未合并原因 |
|---|---|---|---|
| — | — | — | 本轮无未合并载体对象：本地 feature 分支 3 条均已合并 master；2 个在飞 change（add-benchmark-minimal-rerun in-progress / add-injection-policy-benchmark complete）master 直驻、无分支无 worktree；master（部署基准）不成行（F-86）。complete change 的归档归 `aind-feature-admit` |

## 派生残留对账（只读）

集群侧只读对账（ssh 115 `kubectl get ns -o json`，只读直连）：共 8 个 ns——default / ingress-nginx / kube-node-lease / kube-public / kube-system / local-path-storage / monitoring / `myagent-master`。按归属标注（`<项目>-ns-owner`）优先、ns 前缀（`aindops-`，旧面 `andops-` 兜底）圈定：**本项目 ns = 0**；`myagent-master`（标注 `myagent-ns-owner: master`）属他项目，不圈定。11-28 轮记录的派生残留 `andops-feature-add-ghcr-mirror-acceleration` 本轮实测**已消失**（复核推进：已处置）。结论：派生残留 = 空集（事实），无回收候选。

## 派生残留（无主）

| 对象 | 归属分支 | 判定依据 | 丢失清单摘要 |
|---|---|---|---|
| — | — | 空集（observed）：本项目圈定 ns = 0（对账见上节） | 无 |

## 已合并载体残留（无主）

| 对象 | 类型 | 尖端 SHA | 未收敛项（附「可由 git 还原」判据结论） |
|---|---|---|---|
| `.agents/worktrees/converge-article-docs`（含分支 `feature/converge-article-docs`，无远端 ref） | local-worktree | `3702714a03ea925c7ac88e133cd0de01b2243fb1` | 主回收未执行（上轮 admit 已交办）：本地工作树注册 / 目录仍在 + 分支仍在；工作区干净，内容可由 git 还原；交 discard 乙档 |
| `.agents/worktrees/inflight-ledger-closeout`（含分支 `feature/inflight-ledger-closeout`，无远端 ref） | local-worktree | `d2798b712ed0bc4541ba24d86a776a1aac7953da` | 同上 |
| `.agents/worktrees/norm-gate-hygiene`（含分支 `feature/norm-gate-hygiene`，无远端 ref） | local-worktree | `75abc067fe46d3bfe2e4a0db974d63577f7a11a7` | 同上 |
| `/root/.andops/worktrees/andops/feature/add-async-test-verbs` | target-worktree | `6b293482de6b3af8fa8547cf69e477cc5dd8963d` | 分支已并入 master；目标机工作树未回收（11-28 乙档存量，本轮 ls 复测仍在） |
| `/root/.andops/worktrees/andops/feature/add-worktree-audit-skill` | target-worktree | `08c05f6980608a1e09cf739e38f9c1b463efaf91` | 同上 |
| `/root/.andops/worktrees/andops/feature/allow-verification-mutations` | target-worktree | `c5fcf00384653f4cf9e32193adf0a94509b41a5a` | 同上 |
| `/root/.andops/worktrees/andops/feature/fix-deploy-wait-predicate` | target-worktree | `9e95e46942e1df9732a30cd12b77382e6a1fe9d5` | 同上 |
| `/root/.andops/worktrees/andops/feature/rebind-andops-machine-115` | target-worktree | `62eff6e5fdbf4ffe92a589ccdcfdadaaeef4d686` | 同上 |
| `/root/.andops/worktrees/andops/feature/recast-worktree-audit-report-for-human-reading` | target-worktree | `b2128a99bffb14702ab9df0c749a8d8c93bf35da` | 同上 |
| `/root/.andops/worktrees/andops/feature/converge-article-docs` | target-worktree | `70d673a8…`（短 SHA，源 `dev-notes/governance/20261129-234032/report.md` C 表；本轮目标机分支面未观测复测） | 11-29 迭代树：分支已合并本地 master；目标机树未回收，交 discard 乙档 |
| `/root/.andops/worktrees/andops/feature/inflight-ledger-closeout` | target-worktree | `48b90208…`（同上） | 同上 |
| `/root/.andops/worktrees/andops/feature/norm-gate-hygiene` | target-worktree | `026d9fd2…`（同上） | 同上 |

- 本地 3 条分支均无 `origin` 同名 ref（盘点 `origin_ref=null`），远端无残留；目标机同名 ref 的尖端与处置随 F-187 修复后重测补全（本轮按未观测）。

## 目标机分支残留（无主）

**未观测（原因：引擎点位路径错位，F-187）**——探针 `~/.andops/repos/aindops.git` 不存在（实测 `~/.andops/repos/` 仅 `andops.git / myagent.git / mynewapi.git`），本轮 0 行**不可当空集事实**。观察佐证：真实 bare 仓 `~/.andops/repos/andops.git`（65M）与新根 `~/.aindops/repos/andops.git` 均在位。历史基线（无处置记录，待 F-187 修复后重测）：11-28 轮同函数实测 100 条 orphan-merged（`dev-notes/governance/20261128-223600/report.md`）；11-29 三分支 target ref 尖端 `70d673a8…` / `48b90208…` / `026d9fd2…` 记 `blocked-baseline`；`feature/relocate-workbench-norm`（`92b1e5b4…`）145127 记 kept（blocked-env）。**候选 ≠ 授权**：删除归 `aind-feature-discard`（乙 / 丙档），本 skill 不删。

## 会话回收

- 按阈值 `idle_days=2` 归档 15 条闲置 top-level master 会话（宿主 `archive_session` 工具通道，15/15 成功；`archivedSessionIds` 复核 15/15 命中，宿主归档账共 47 条）；检出清理 = `unknown`（master 会话无检出分支，预期，分支始终保留）。
- 58 条闲置子会话（idle 2.8–16.1d）：dsh 子会话归档通道 `N/A（dsh 不支持 子会话归档）`（F-138 实证：宿主工具返 `session/not-found`）；归档态随父继承，其父面多数不在活跃清单（`cwd-mismatch:21` / `orphan-dirs:15` 跳过）→ 本轮保留并列记因，待触发口径收敛（D-19 已立项承接同域）。
- 纯会话回收豁免「先固化后回收」前提（不删任何 worktree / 分支）；实删 owner = `aind-feature-discard`（`delete-session`），本 skill 只归档 + 出候选批清单 + 显式交接。
- 候选批清单（交 `aind-feature-discard`）：下方「已归档会话（可删候选）」共 25 条（10 存量 + 15 本轮新增），逐条带闲置天数；「代码工作已入 git」判定 = 是（master 会话工作面即 master 提交，均已入库；本轮 master 脏 3 件属在飞并发会话，不属候选条目）；删除前置 = 已归档 + 已入 git + `dry_run` 预览 + 批清单一次授权。

## 已归档会话（可删候选）

| 会话 | 标题 | 目录 | 大小 | 闲置天数 |
|---|---|---|---|---|
| `1822abc1-6304-4368-8bcf-553143d16295` | 成本优化需求确认 (4) | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-1822abc1-6304-4368-8bcf-553143d16295` | 1.1 MB | 2.15 |
| `26650b34-76cc-4341-b692-d0562ec3719d` | 声明面对齐 | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-26650b34-76cc-4341-b692-d0562ec3719d` | 2.2 MB | 3.90 |
| `3af38fb9-ef22-4f44-a0f6-c41f496caf76` | 会话域收尾 | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-3af38fb9-ef22-4f44-a0f6-c41f496caf76` | 2.4 MB | 3.90 |
| `3b3f8ecc-00ac-4794-b809-89097092e741` | 成本优化需求确认 (3) | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-3b3f8ecc-00ac-4794-b809-89097092e741` | 1.1 MB | 2.15 |
| `5e2683e8-f334-480e-9890-9a098bb7a2b0` | 成本优化需求确认 (2) | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-5e2683e8-f334-480e-9890-9a098bb7a2b0` | 1.1 MB | 2.15 |
| `b04e8bb3-43cb-43f6-b38d-354b0eb84901` | 产品定义 | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-b04e8bb3-43cb-43f6-b38d-354b0eb84901` | 4.6 MB | 1.41 |
| `c2f90f34-64c5-4fd5-9c00-c95eb706157c` | 成本优化需求确认 (5) | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-c2f90f34-64c5-4fd5-9c00-c95eb706157c` | 1.2 MB | 2.15 |
| `c3206866-2355-4fa6-94c4-cdfc82f3b34d` | 切换到10.126.126.1环境 | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-c3206866-2355-4fa6-94c4-cdfc82f3b34d` | 0.04 MB | 4.39 |
| `eab1b71a-8e3a-457f-838c-bd380596ec36` | OpenSpec Explore Command | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-eab1b71a-8e3a-457f-838c-bd380596ec36` | 2.4 MB | 1.17 |
| `f0da43df-3106-481b-a5c6-9e1b7e1516bf` | 准出 / 准入门禁与三件套 | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-f0da43df-3106-481b-a5c6-9e1b7e1516bf` | 3.3 MB | 5.39 |
| `1830e252-737e-4c46-bb5d-7d09932074c8`（本轮新增） | 分析and-env-tidy被回收原因 | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-1830e252-737e-4c46-bb5d-7d09932074c8` | 0.6 MB | 5.85 |
| `381dc528-0c84-4d2d-9399-510101104faa`（本轮新增） | 完成需求登记与评分skill | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-381dc528-0c84-4d2d-9399-510101104faa` | 0.6 MB | 5.82 |
| `5883d3ed-d88b-4be4-a944-12543082891d`（本轮新增） | Admit Feature Branch Command | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-5883d3ed-d88b-4be4-a944-12543082891d` | 1.6 MB | 5.34 |
| `2875c7a2-d9e8-4560-9e67-af987e9b8873`（本轮新增） | 文章格式规范问题需求登记 | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-2875c7a2-d9e8-4560-9e67-af987e9b8873` | 0.2 MB | 5.31 |
| `82a2fc15-f4ef-4947-8c05-d75c65719597`（本轮新增） | 模版与规范分离需求 | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-82a2fc15-f4ef-4947-8c05-d75c65719597` | 0.2 MB | 5.31 |
| `10cef650-f6bc-4f1c-a8de-d79b1c6aae43`（本轮新增） | 查找开发测试环境配置 Skill 名称 | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-10cef650-f6bc-4f1c-a8de-d79b1c6aae43` | 1.6 MB | 4.40 |
| `25e63f45-4480-4657-b30f-11406c559fb0`（本轮新增） | 门禁短路族 | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-25e63f45-4480-4657-b30f-11406c559fb0` | 1.8 MB | 3.98 |
| `51102fb6-b3f9-4560-b1bb-206fd636d6d3`（本轮新增） | 部署入口族 | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-51102fb6-b3f9-4560-b1bb-206fd636d6d3` | 2.7 MB | 3.98 |
| `3599ea2f-a55d-4623-a730-eb2acdeac6c1`（本轮新增） | Fix Environment for Target Host | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-3599ea2f-a55d-4623-a730-eb2acdeac6c1` | 3.1 MB | 3.34 |
| `cd51b5c0-e2d7-43e4-89f7-9164bf1e326b`（本轮新增） | OpenSpec 派发与在途含义澄清 | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-cd51b5c0-e2d7-43e4-89f7-9164bf1e326b` | 0.6 MB | 3.34 |
| `02c12092-12ad-4725-bc4b-7029b20cf903`（本轮新增） | 规范与门禁卫生 | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-02c12092-12ad-4725-bc4b-7029b20cf903` | 2.2 MB | 2.87 |
| `7481613d-6e3a-4967-8091-2dc0a08b11e1`（本轮新增） | Work Item Dispatch Command | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-7481613d-6e3a-4967-8091-2dc0a08b11e1` | 2.0 MB | 2.85 |
| `de986dfc-1ff6-47b9-9df5-5b62b61dbbce`（本轮新增） | 文章与对外文档 | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-de986dfc-1ff6-47b9-9df5-5b62b61dbbce` | 2.1 MB | 2.84 |
| `f04eb790-c84e-4665-bf8e-fba4a24bc996`（本轮新增） | 记录 andops 命名优化需求 | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-f04eb790-c84e-4665-bf8e-fba4a24bc996` | 0.4 MB | 2.80 |
| `e5fd9fb7-cd4b-4dca-8af1-f19408f47916`（本轮新增） | Feature admit command | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-e5fd9fb7-cd4b-4dca-8af1-f19408f47916` | 1.3 MB | 2.41 |

- **可删候选 [禁止] 读作授权**：删除由 `aind-feature-discard` 经 `delete_session` 执行（前置：已归档 + 代码工作已入 git + `dry_run` 预览；批清单 + 一次授权）；上表 10 条为盘点面存量、15 条为本轮新增归档（闲置天数为盘点时刻值）。

## 目标机游离工作树（detached / 非工作树目录）

| 路径 | 形态 | HEAD | dirty | 判定 |
|---|---|---|---|---|
| `~/.andops/worktrees/aindops/<unregistered>`（引擎探针路径） | 非注册目录 | - | - | 未判定（`ls-unavailable`；同 F-187 点位错位——真实布局为 `~/.andops/worktrees/andops/`，见「声明落点之外的游离物」） |

- `target_worktrees_source=observed`（引擎口径）；注册树 0 / detached 0 / 非注册未观测（`unregistered: null`）。真实工作树面的 9 棵树以 ls 观察记入「已合并载体残留（无主）」与「声明落点之外的游离物」，**候选 ≠ 授权**。

## stash 残留

| 机器 | ref | 提交 | 改动文件面 | 可还原 |
|---|---|---|---|---|
| local | — | — | — | 空集（observed；上轮 `8c73f647` 已不在堆栈） |
| target | - | - | - | 未观测（`unobserved:git-failed:stash-log`；同 F-187 点位错位，修复后重测） |

- 「可还原」判据指针 `skills/_shared/references/safety-redlines.md` §三；本地空集也落行。目标机 stash 面缺失为已知缺口（F-158 同族、A 表缺 stash 行 F-70）。

## 生命周期对象清单

> C 表按 `skills/_shared/references/lifecycle-object-contract.md` §二 / §三 / §4.2 取值；tidy 阶段只读渲染 + `audit` / `archive-session` 动作回写；stash 无 A 表行（F-70）故不落 C 行。

| object_id | object_type | identity_value | lifetime | owner | stage | state | last_action | next_action | evidence | blocked | skip_reason | skip_authority |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| t-wt-c1 | local-worktree | .agents/worktrees/converge-article-docs | ephemeral | repo | tidy | pending-reclaim | audit | delete | 本报告「已合并载体残留」行（尖端 `3702714a`） | null | null | null |
| t-br-c1 | feature-branch | feature/converge-article-docs | ephemeral | repo | tidy | pending-reclaim | audit | delete | 同单元成员（F-87；`merged_to_master=true`、无 origin ref） | null | null | null |
| t-wt-c2 | local-worktree | .agents/worktrees/inflight-ledger-closeout | ephemeral | repo | tidy | pending-reclaim | audit | delete | 同上（尖端 `d2798b71`） | null | null | null |
| t-br-c2 | feature-branch | feature/inflight-ledger-closeout | ephemeral | repo | tidy | pending-reclaim | audit | delete | 同单元成员 | null | null | null |
| t-wt-c3 | local-worktree | .agents/worktrees/norm-gate-hygiene | ephemeral | repo | tidy | pending-reclaim | audit | delete | 同上（尖端 `75abc067`） | null | null | null |
| t-br-c3 | feature-branch | feature/norm-gate-hygiene | ephemeral | repo | tidy | pending-reclaim | audit | delete | 同单元成员 | null | null | null |
| t-twt-1 | target-worktree | 115:/root/.andops/worktrees/andops/feature/add-async-test-verbs | ephemeral | machine | tidy | pending-reclaim | audit | delete | 残留清单行（尖端 `6b293482`；ls 观察面） | null | null | null |
| t-twt-2 | target-worktree | 115:…/feature/add-worktree-audit-skill | ephemeral | machine | tidy | pending-reclaim | audit | delete | 残留清单行（`08c05f69`） | null | null | null |
| t-twt-3 | target-worktree | 115:…/feature/allow-verification-mutations | ephemeral | machine | tidy | pending-reclaim | audit | delete | 残留清单行（`c5fcf003`） | null | null | null |
| t-twt-4 | target-worktree | 115:…/feature/fix-deploy-wait-predicate | ephemeral | machine | tidy | pending-reclaim | audit | delete | 残留清单行（`9e95e469`） | null | null | null |
| t-twt-5 | target-worktree | 115:…/feature/rebind-andops-machine-115 | ephemeral | machine | tidy | pending-reclaim | audit | delete | 残留清单行（`62eff6e5`） | null | null | null |
| t-twt-6 | target-worktree | 115:…/feature/recast-worktree-audit-report-for-human-reading | ephemeral | machine | tidy | pending-reclaim | audit | delete | 残留清单行（`b2128a99`） | null | null | null |
| t-twt-7 | target-worktree | 115:…/feature/converge-article-docs | ephemeral | machine | tidy | pending-reclaim | audit | delete | 残留清单行（短 SHA `70d673a8`，源 11-29 C 表） | null | null | null |
| t-twt-8 | target-worktree | 115:…/feature/inflight-ledger-closeout | ephemeral | machine | tidy | pending-reclaim | audit | delete | 残留清单行（`48b90208`） | null | null | null |
| t-twt-9 | target-worktree | 115:…/feature/norm-gate-hygiene | ephemeral | machine | tidy | pending-reclaim | audit | delete | 残留清单行（`026d9fd2`） | null | null | null |
| t-tref-agg | feature-branch | 115:~/.andops/repos/andops.git refs/heads/*（含 ~/.aindops 双根，本轮面未观测） | ephemeral | machine | tidy | blocked | audit | delete | F-187 点位错位；历史基线 100 条 orphan-merged + 11-29 三 ref + relocate-workbench-norm（见「目标机分支残留」） | blocked-env | null | null |
| t-ses-01 | session | e5fd9fb7-cd4b-4dca-8af1-f19408f47916 | ephemeral | host | tidy | archived | archive-session | delete-session | `file-mtime` idle=2.41d；工具归档成功；`archivedSessionIds` 命中 | null | null | null |
| t-ses-02 | session | f04eb790-c84e-4665-bf8e-fba4a24bc996 | ephemeral | host | tidy | archived | archive-session | delete-session | idle=2.80d；同上 | null | null | null |
| t-ses-03 | session | de986dfc-1ff6-47b9-9df5-5b62b61dbbce | ephemeral | host | tidy | archived | archive-session | delete-session | idle=2.84d；同上 | null | null | null |
| t-ses-04 | session | 7481613d-6e3a-4967-8091-2dc0a08b11e1 | ephemeral | host | tidy | archived | archive-session | delete-session | idle=2.85d；同上 | null | null | null |
| t-ses-05 | session | 02c12092-12ad-4725-bc4b-7029b20cf903 | ephemeral | host | tidy | archived | archive-session | delete-session | idle=2.87d；同上 | null | null | null |
| t-ses-06 | session | cd51b5c0-e2d7-43e4-89f7-9164bf1e326b | ephemeral | host | tidy | archived | archive-session | delete-session | idle=3.34d；同上 | null | null | null |
| t-ses-07 | session | 3599ea2f-a55d-4623-a730-eb2acdeac6c1 | ephemeral | host | tidy | archived | archive-session | delete-session | idle=3.34d；同上 | null | null | null |
| t-ses-08 | session | 51102fb6-b3f9-4560-b1bb-206fd636d6d3 | ephemeral | host | tidy | archived | archive-session | delete-session | idle=3.98d；同上 | null | null | null |
| t-ses-09 | session | 25e63f45-4480-4657-b30f-11406c559fb0 | ephemeral | host | tidy | archived | archive-session | delete-session | idle=3.98d；同上 | null | null | null |
| t-ses-10 | session | 10cef650-f6bc-4f1c-a8de-d79b1c6aae43 | ephemeral | host | tidy | archived | archive-session | delete-session | idle=4.40d；同上 | null | null | null |
| t-ses-11 | session | 82a2fc15-f4ef-4947-8c05-d75c65719597 | ephemeral | host | tidy | archived | archive-session | delete-session | idle=5.31d；同上 | null | null | null |
| t-ses-12 | session | 2875c7a2-d9e8-4560-9e67-af987e9b8873 | ephemeral | host | tidy | archived | archive-session | delete-session | idle=5.31d；同上 | null | null | null |
| t-ses-13 | session | 5883d3ed-d88b-4be4-a944-12543082891d | ephemeral | host | tidy | archived | archive-session | delete-session | idle=5.34d；同上 | null | null | null |
| t-ses-14 | session | 381dc528-0c84-4d2d-9399-510101104faa | ephemeral | host | tidy | archived | archive-session | delete-session | idle=5.82d；同上 | null | null | null |
| t-ses-15 | session | 1830e252-737e-4c46-bb5d-7d09932074c8 | ephemeral | host | tidy | archived | archive-session | delete-session | idle=5.85d；同上 | null | null | null |
| t-ses-sub-agg | session | dsh 闲置子会话 ×58（idle 2.8–16.1d，聚合行） | ephemeral | host | tidy | blocked | audit | archive-session | 归档态随父继承；`child_session_archive` = `N/A（dsh 不支持 子会话归档）`（F-138） | blocked-host | null | null |

## 体积预算（测量 · 软监控）

| 分项 | 字节 | 件数 | 预算字节 | over | 30天净增(行) |
|---|---|---|---|---|---|
| runs | 20608177 | 2627 | 12582912 | true | 0 |
| raw_manifest | 16149 | 1 | 1048576 | false | 44 |
| events | 490366 | 2 | 2097152 | false | 467 |
| archive | 6136918 | 1741 | 8388608 | false | 34296 |

- `runs` 超线：已登记观察项 **F-183（P2 待修）**，本轮复核数值继续增长（19,186,097 / 2,496 件 → 20,608,177 / 2,627 件，净增约 1.4MB）；不新增登记（查重 F-183），登记不阻断（软监控）。其余分项在线内。

## 应用制品 / 缓存占用分析

- 本轮**无机器岗 registry 占用画像输入**（线下画像未提供）；依据 = 零工作负载项目声明（`deploy/project.yaml` 生产镜像清单为空，`build` 幂等不产镜像）+ 本轮分支台账。
- 上轮画像基线（2026-11-28）：registry（`192.168.31.115:5000`）总占用 16G，含他项目 `myagent` / `mynewapi`；本项目应用命名空间为空，`andops/runner-*` 为机器级测试基础设施。

| 命名空间 / 仓库 | tag 数 | 占用 | 活跃分支引用 | 建议 |
|-----------------|-------|------|-------------|------|
| `aindops`（应用镜像命名空间） | 0 | - | 0 | 无需清理（零工作负载项目，无应用镜像 tag 候选） |
| `andops/runner-python` / `runner-node` / `runner-go` | 各 1 | 含于 registry 总 16G | 0（机器级 runner） | 保留（测试基础设施，不是应用制品） |

- 本 skill 不自动删；如需清理待机器岗画像轮 + 人工确认后经入口 `deploy/deploy.sh prune --scope images|ns|tmp [--dry-run]` 执行。

## 动作结果（证据）

### 游离态固化（无条件）

| 目录 | 分支 | 提交 hash | 合并 master 同步 | 推送 |
|---|---|---|---|---|
| — | — | — | — | 无游离态对象（3 棵 feature worktree 均有分支承载且干净；master 脏属在飞并发会话，归 admit / qualify 域） |

### 清理（代码终端态：已合并+干净+非 in-progress）

| 对象类型 | 标识 | 结果 |
|---|---|---|
| — | — | 本 skill 0 删除；3 棵本地已合并载体 + 9 棵目标机树审计入「已合并载体残留（无主）」，交 `aind-feature-discard` 乙档 |

### 环境回收（目标机分支派生对象）

| 对象 | 分支 | 目标机工作树 | ns | 镜像 tag |
|---|---|---|---|---|
| —（只读对账轮） | 分支面未观测（F-187） | 残留清单见契约小节 | 本项目 ns 空集（事实）；11-28 残留 ns 实测已消失 | 无候选（零工作负载） |

### 回收（会话闲置, recycle：回收沙箱会话, 保留分支）

| 对象 | 沙箱 | 会话 | 分支(保留) |
|---|---|---|---|
| master 会话 ×15 | -（纯会话，无沙箱） | 15 条已归档（工具通道 15/15 成功，`archivedSessionIds` 命中） | 无（master 会话无检出分支） |

### 纯会话回收（master/游离会话, 仅删会话）

| 类别 | 会话 | 闲置 | 结果 |
|---|---|---|---|
| master 会话 | `1830e252-737e-4c46-bb5d-7d09932074c8` | 5.85d | 已归档（cleanup=unknown，master 无检出分支） |
| master 会话 | `381dc528-0c84-4d2d-9399-510101104faa` | 5.82d | 已归档（同上） |
| master 会话 | `5883d3ed-d88b-4be4-a944-12543082891d` | 5.34d | 已归档（同上） |
| master 会话 | `2875c7a2-d9e8-4560-9e67-af987e9b8873` | 5.31d | 已归档（同上） |
| master 会话 | `82a2fc15-f4ef-4947-8c05-d75c65719597` | 5.31d | 已归档（同上） |
| master 会话 | `10cef650-f6bc-4f1c-a8de-d79b1c6aae43` | 4.40d | 已归档（同上） |
| master 会话 | `25e63f45-4480-4657-b30f-11406c559fb0` | 3.98d | 已归档（同上） |
| master 会话 | `51102fb6-b3f9-4560-b1bb-206fd636d6d3` | 3.98d | 已归档（同上） |
| master 会话 | `3599ea2f-a55d-4623-a730-eb2acdeac6c1` | 3.34d | 已归档（同上） |
| master 会话 | `cd51b5c0-e2d7-43e4-89f7-9164bf1e326b` | 3.34d | 已归档（同上） |
| master 会话 | `02c12092-12ad-4725-bc4b-7029b20cf903` | 2.87d | 已归档（同上） |
| master 会话 | `7481613d-6e3a-4967-8091-2dc0a08b11e1` | 2.85d | 已归档（同上） |
| master 会话 | `de986dfc-1ff6-47b9-9df5-5b62b61dbbce` | 2.84d | 已归档（同上） |
| master 会话 | `f04eb790-c84e-4665-bf8e-fba4a24bc996` | 2.80d | 已归档（同上） |
| master 会话 | `e5fd9fb7-cd4b-4dca-8af1-f19408f47916` | 2.41d | 已归档（同上） |
| 子会话（聚合） | ×58（idle 2.8–16.1d） | 超阈 | 保留（通道不可用：`N/A（dsh 不支持 子会话归档）`，随父继承；F-138 同族） |

### 会话明细（master 会话展开）

| 会话 | 状态 | 闲置 | 处置 |
|---|---|---|---|
| `6828e48e-2003-4ec4-8241-6b6944a1d9a8` 「OpenSpec 技能调用基准测试设计」 | 活跃（并发在飞） | 0.0d | keep（现场：master 树脏 3 件 + 2 子代理盲评中） |
| `session-8b1682ee-bf38-401b-b08d-74156771a481` 「Tidy Up AIND Environment」（本会话） | 活跃 | 0.0d | keep（会话 id 级保护，无条件保留） |
| `6d14a42e-9bf0-49cd-83f6-9bc4a830d09c` 「仅回复 ok 的测试」 | 活跃 | 0.02d | keep |
| `e45216aa…` / `16e2e8ca…`（`6b6944a1` 子代理 ×2） | 活跃 | 0.18d | keep（随父） |
| `10ef398c-4016-4f83-8634-e9d47bc05e29` 「询问助手当前所处模式」 | 活跃（游离） | 1.04d | keep（orphan，阈值内） |
| `8497703f-2249-4035-9f73-250e2bae40fa` 「确认当前所处模式」 | 活跃 | 1.06d | keep |
| `f22ed20e-85ee-491d-8133-4987d2ace3d9` 「/openspec-explore 只做一件事…」 | 活跃 | 1.06d | keep |
| `acb93a96-ec6e-4c66-b71d-4ed8a137f808` 「Feature Admission Command」 | 活跃 | 1.16d | keep |
| `42bb1a62-1dd2-4b90-b225-42fef87c6783` 「查询监控确认编译状态」 | 活跃 | 1.34d | keep |
| `d670f7aa-ca2b-4f34-ba55-311fa8724109` 「修复 master 台账投影失配」 | 活跃 | 1.43d | keep |
| `c0beca4b-fd9a-4e75-81eb-f63abe292156` 「workitem-register 运营度量设计」 | 活跃 | 1.88d | keep |
| `250a2b35-ccda-4a01-a729-426de0339832` 「/and-workitem-close 现场确认…」 | 活跃 | 1.95d | keep |
| `8a43722c-9c96-48ad-ab07-fdecea38bec7` 「成本」 | 活跃 | 1.96d | keep |
| 闲置 top-level ×15（全 id 见「纯会话回收」表） | 闲置 | 2.41–5.85d | recycle → 已归档（dsh 工具通道） |
| 闲置子会话 ×58（聚合） | 闲置 | 2.8–16.1d | 保留（通道 N/A，随父继承） |

### 保留

| 对象 | 原因 |
|---|---|
| M（master worktree） | 执行入口 / 部署基准，固定 keep，不成候选行（F-86） |
| 当前会话 `session-8b1682ee…` | 会话 id 级保护（无条件保留） |
| 并发在飞会话 `6828e48e…`（含 2 子代理） | 活跃；master 树脏 3 件为其开发现场，收口归 `aind-feature-admit`（admit 未收口，本 skill 不接管） |
| 其余 11 条活跃 master 会话 + 1 条活跃游离会话 | 阈值内（≤2d） |
| 58 条闲置子会话 | 归档通道 N/A（blocked-host），随父继承 |
| 2 个在飞 change（master 直驻） | add-benchmark-minimal-rerun in-progress（迭代在飞）；add-injection-policy-benchmark complete（归档归 admit） |
| `cwd-mismatch:21` / `orphan-dirs:15` 跳过目录 | 盘点记因面（漏扫可反推）；触发口径收敛见 D-19（已立项） |

### 卡死

| 对象 | 原因 | 建议 |
|---|---|---|
| （无新增） | — | 目标机 ref `blocked-baseline` 历史项随目标机面未观测一并记因，非本轮新增卡死 |

### 异常

| 停止点 | 原因 |
|---|---|
| 盘点（目标机面） | 引擎点位路径错位（**F-187 已登记 P0 待修**）：探针 `~/.andops/repos/aindops.git` 不存在且 ssh 面板末段兜底致 rc=0，`target_branches=0` 记 observed 为假象 → 分支 / stash / 游离树三面按未观测处理，未以假空集出结论 |
| 盘点（change 状态漂移） | 盘点快照记 `add-injection-policy-benchmark=in-progress`；报告补落时 `openspec list` 实测 complete 30/30（并发会话推进）。处置口径以盘点快照为准，状态以实时为准 |
| 会话归档 | 58 条闲置子会话通道 N/A（dsh 子会话归档不支持，F-138 同族）→ 保留 + 记因，未臆断归档 |
| master 提交面 | master 领先 `origin/master` 9 笔（admit 域 push-master 未执行）；台账 append 按引擎语义已顺带推送，本报告提交后再推余量 |
| 台账（投影） | F-187 首次落行字段含竖线字面量致投影表列 12≠9（precommit 红）→ 经两次 `update` 事件修正（事件面修复，未改投影），precommit 复绿 rc=0 |

### 声明落点之外的游离物（物主清理 · 验收）

| 对象 | 位置 | 规模 | owner | 动作 | 验收判据 | 上轮状态 |
|---|---|---|---|---|---|---|
| `~/.andops/tmp/andops`（cleanup-tmp.sh / evidence-20261129-converge-article-docs / evidence-20261129-final / qualify-20261129） | 目标机一次性域 | 896K | 入口 | 入口 `prune --scope tmp` / 人确认 | 下轮该路径清空 | **未清空**（上轮验收「下轮清空」未达成；且新增 11-29 迭代产物 3 项——一次性域「用后即清」未执行） |
| `~/.andops/worktrees/andops/` 历史树（9 棵，其中 feature/ 下 9 棵均列乙档） | 目标机工作树域 | 596M | 丢弃场 | 交 `aind-feature-discard` 授权回收 | 下轮树数下降 | **未达成**（上轮 6 → 本轮 9：6 旧未处置 + 11-29 新增 3） |
| 双根并存：`~/.andops`（1.5G）与 `~/.aindops`（19M） | 目标机 home 根 | 1.5G + 19M | 人（收敛裁决）+ 入口（ANDOPS_HOME 默认） | 人裁决目标根后立 change（D-47 已登记） | 下轮双根收敛或已立项承接 | 上轮 admit 交办未落账 → **本轮补登记 D-47（P1 待立项）** |

- 依据：目标机只读盘点（ssh `ls` / `du`，2026-12-02）+ owner 三分；本 skill 不删除 / 不移动，清理归物主（入口 `prune` 或人）。
- 本地执行侧：master 树根无非受管未跟踪散落件（`git status --porcelain` 仅 3 件已跟踪修改，属在飞会话现场）；`temp/` 为受管面。

## 结果

治理完成：归档 15 条闲置 top-level 会话（宿主归档账 15/15 命中；58 条闲置子会话通道 N/A 保留并记因）；代码对象 0 删除——本地 3 棵已合并载体（工作树 + 分支）与目标机 9 棵树交 `aind-feature-discard` 乙档，目标机分支面按未观测处理（F-187 修复后重测）；集群侧派生残留空集（事实，11-28 残留 ns 实测已消失）；登记 F-187（P0 待修）与 D-47（P1 待立项，145127 交办补落账）；`runs` 体积超线复核（F-183 仍待修）。报告已落盘并按显式路径提交。

## 图例

- 短把手：M = `D:/code/andops`（master worktree）；W1 = `.agents/worktrees/converge-article-docs`；W2 = `.agents/worktrees/inflight-ledger-closeout`；W3 = `.agents/worktrees/norm-gate-hygiene`；完整路径只在图例与契约小节出现。
- 目标机 = 机器声明面 `.dsh/machines/active` = `115`（HOST `10.126.126.1`，`SSH_USER=root`）；声明面根 = `.dsh`；旧根 `~/.andops` / 新根 `~/.aindops` 双根并存（D-47）。
- 会话：`ses-<id>` ←→ title（见「会话明细」与「纯会话回收」表）。
