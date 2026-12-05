# worktree 环境治理报告 20261205-121620

- 时间：2026-12-05 12:16:20（总览先落盘）；结果节补落 2026-12-05 12:22
- 应用：aindops（dsh 源链解析；盘点 projectID 未回填，`project_id_source=dsh`）
- 执行入口：M（`D:/code/andops`，master worktree，checkout 在 `master`）
- entry_fingerprint：branch `master` / worktree `D:/code/andops` / host `LAPTOP-54A5IK37` / session `session-3afb36dc-daae-41a4-94c3-c6938923603c`（会话 id 取自盘点投影：master 树最新 mtime 会话「Tidy AI Development Environment」；宿主会话映射 `N/A（dsh 不支持 会话映射）`）
- 数据面：dsh 装配面 · `session_source=dsh` · `worktree_source=git`（宿主无注册表 → E3 记 `N/A（无注册表）`）· `idle_source=file-mtime`；`data_plane`：changes=ok · sessions=ok · attribution=ok · worktrees=ok · target_branches=ok*（引擎口径仍按 F-187 点位错位失效，0 行不可当空集；本轮以 ssh 实读补全）· stashes=local=git（空集）/ target=observed（ssh 直读两根 bare，均空集）
- 盘点取源：`inventory_source=self-run:复用候选 dev-notes/analysis/20261116-worktree-audit-closeout-inflight/report.md 已过期（其盘点 tip 7f94ff98 ≠ 当前 e0a4a62，报告自声明「tip 推进即过期」）→ 自跑 worktree_inventory.py 全量口径（inventory_scope=全量，无 filter）`
- 受众面：人读面 = 要点/项目总览/残区/图例；交接面 = 候选对象（未合并）+ 派生残留（无主）+ 已合并载体残留（无主）+ 目标机分支残留（无主）+ 已归档会话（可删候选）+ stash 残留；机器读面 = 无
- 操作档（profile）：apply
- 环境看管规范版本：`norms/flow/governance-standards.md` 2.9
- 会话闲置阈值：2 天（取源：`.dsh/aindops.yaml` `skills.aind-env-tidy.idle_days=2`；dsh `idle_source=file-mtime`）

## 要点（先看这里）

- 需要你处理：6 项 — ① 目标机旧根 bare 8 条残留 ref（3 条 feature heads + 4 条 `origin/feature/*` remote-tracking + `refs/tmp/rebind115`）全部已并入现行 master（本轮逐条 ancestor 实测 rc=0，内容零损失），删除仍被陈旧基线 `master@1c31ea87` 假拒所堵（D-47 双根收敛 / F-187 点位修复待解）；② `~/.andops/tmp/andops` 连续第二轮「下轮清空」验收未达成（896K / 4 项持平，owner=入口）；③ `runs` 体积超线持平（20,608,177 字节 > 12,582,912，F-183 复核仍待修）；④ 已归档会话 6 条仍占盘约 11.6MB（含 4 条上轮 `blocked-host` 复删对象），待删除授权；⑤ 闲置 top-level 会话 12 条本轮回收（归档 12/12 成功），62 条闲置子会话归档通道复测为第二实证仍不可用（F-138：宿主返 `session/not-found`）→ 保留记因；⑥ 新根 bare `master@84723148` 落后现行 tip（ancestor rc=0 可快进），部署基准同步状态待 D-47 裁决。
- 本轮动作：固化 0 / 空壳清理 1（`.agents/worktrees/relocate-workbench-norm` 空壳残目录，核验目录已消失）/ 回收 12（纯会话归档 12/12 成功，约 11.2MB 入候选批清单）；代码对象 0 删除（残留全部只读记账交办）。
- 未完成 / 异常：master 树 1 件未提交改动（`.dsh/.aindops-manifest.json`，CLI 0.2.0→0.4.0 版本记录生成物，非本轮产物，留待物主收口）；引擎目标机面按 F-187 记未观测口径（本轮 ssh 实读补全，假空集未采信）。

## 项目总览

| 会话 | worktree | branch | changes | 状态 | 处置 |
|---|---|---|---|---|---|
| master 会话 ×78（明细见「会话明细」） | M | master | [5 change:complete（master 直驻，无分支）] | 1 当前 + 4 活跃 + 73 闲置 | 保留；11 条闲置 top-level 已归档；62 条子会话通道不可用保留 |
| `10ef398c…`「询问助手当前所处模式」 | -（`temp/parent-discovery-probe`，受管面） | - | - | 闲置 3.75d | 归档（游离会话，超阈） |

- M = master worktree（部署基准，固定 keep，不成候选行，F-86）；本地 feature 分支 0、worktree 仅 master；残区 1 空壳残目录（见下）。
- 盘点记因（原值）：`orphan-dirs=17; skipped=cwd-mismatch:23; source=dsh-projcache`；`db_probe` 空（dsh 源链不发起 opencode 查询）。5 个 change 全部 complete、tasks 100%、无分支承载（归档归 `aind-feature-admit`，admit 未收口）。

## 残区（无会话对象）

| 对象类型 | 对象 | worktree | branch | 说明 |
|---|---|---|---|---|
| 残目录 | `.agents/worktrees/relocate-workbench-norm` | - | -（bare 侧对应 ref 见「目标机分支残留」） | 空壳（`-Force` 0 条目、无 `.git`、未注册于 `git worktree list`）→ 本轮空壳清理（普通目录删除，非 git 动作）+ 核验 |

## 游离态固化

本轮无游离态（detached、无 checkout 分支）对象可固化：`git worktree list` 仅 master 一棵；master 树脏 1 件为 CLI 生成物（`.dsh/.aindops-manifest.json`，非会话开发现场，留待物主收口）。固化动作 0。

## 清理审计（只读）

- 本地：已合并载体（worktree / 分支）面 = **空集（事实）**——12-02 discard 轮 U-L1..L3 删除生效（`worktree list` 仅 master、`refs/heads` 面 0 条 feature）；远端 gitee `refs/heads/feature/*` 空集（`git ls-remote` 实测，仅 `master@e0a4a62`）。空壳残目录 1 处（残区表）→ 空壳清理 + 核验（复核推进）。
- 目标机：9 棵旧树已清（旧根 `~/.andops/worktrees/andops/feature/` 空、新根 `~/.aindops/worktrees/andops/feature/` 空，ssh 实测；12-02 U-T1..T9 删除生效）；旧根 bare 残留 8 条 ref + 陈旧基线 `master@1c31ea87` + `origin/master` remote-tracking，逐条实测入「目标机分支残留（无主）」。
- 孤儿记录对账：`worktree_source=git` → 无 `orphan_records`，本项记 `N/A（无注册表）`。
- 执行入口（部署基准 `master`）不成候选行（F-86）。

## 候选对象（未合并）

| 对象 | 类型 | change | 未合并原因 |
|---|---|---|---|
| — | — | — | 本轮无未合并载体对象：本地 feature 分支 0、worktree 仅 master；5 个 change 全部 complete 且无分支承载（归档归 `aind-feature-admit`）；master（部署基准）不成行（F-86） |

## 已合并载体残留（无主）

| 对象 | 类型 | 尖端 SHA | 未收敛项（附「可由 git 还原」判据结论） |
|---|---|---|---|
| — | — | — | 空集（observed）：本地 worktree / 分支已清（12-02 乙档执行生效）、远端无 feature ref、目标机树已清；目标机 bare 分支残留单独成节（见下），本 skill 只读记账 |

## 目标机分支残留（无主）

> 数据面 = ssh 实读 `~/.andops/repos/andops.git`（引擎 F-187 点位错位，假空集未采信）；**候选 ≠ 授权**，删除归 `aind-feature-discard`（乙 / 丙档）经复验授权执行。

| 对象（分支名） | 类型 | 尖端 SHA | 未收敛项 |
|---|---|---|---|
| `refs/heads/feature/converge-article-docs`（旧根 bare） | orphan-merged | `70d673a88da1a0a7de4dda783b607f355b01afd2` | 主回收未执行：`-d` 被陈旧基线假拒（ancestor of 现行 master rc=0 本轮实测）；12-02 discard 轮 orphan-after-removal 留痕 → D-47 / F-187 解堵后乙档 |
| `refs/heads/feature/norm-gate-hygiene`（旧根 bare） | orphan-merged | `026d9fd2ebb64b61a2d79b2b6cbcacec8c3d52f0` | 同上 |
| `refs/heads/feature/relocate-workbench-norm`（旧根 bare） | orphan-merged | `92b1e5b4e512cfd4e6e3f8be245c11074987aae2` | 同上（145127 kept blocked-env 历史项；本地空壳残目录本轮已清） |
| `refs/remotes/origin/feature/converge-article-docs`（旧根 bare） | orphan-merged（remote-tracking） | `70d673a88da1a0a7de4dda783b607f355b01afd2` | 与 heads 同 tip 残留，随同单元一并授权 |
| `refs/remotes/origin/feature/inflight-ledger-closeout`（旧根 bare） | orphan-merged（remote-tracking） | `48b90208a2af806560a1d802fd92c766c73c39cf` | U-T2 树 / head 已删（12-02），tracking 残留；ancestor rc=0 本轮实测 |
| `refs/remotes/origin/feature/norm-gate-hygiene`（旧根 bare） | orphan-merged（remote-tracking） | `75abc067fe46d3bfe2e4a0db974d63577f7a11a7` | 同上 |
| `refs/remotes/origin/feature/relocate-workbench-norm`（旧根 bare） | orphan-merged（remote-tracking） | `92b1e5b4e512cfd4e6e3f8be245c11074987aae2` | 同上 |
| `refs/tmp/rebind115`（旧根 bare，自定义命名空间） | orphan-merged | `c78bad4f3389af64fcfeb95c12b762eb302bdf21` | rebind 迭代遗留 ref（`test(qualify): 终态证据重绑…`）；ancestor rc=0 本轮实测；无处置记录 → 乙 / 丙档候选 |
| `refs/remotes/origin/master` + `origin/HEAD`（旧根 bare） | master 线 remote-tracking（**非候选**） | `bef1f4fc2e5c98fdfa00c92acf3aad4d9ff3e99c` | ancestor rc=0；随基线收敛（D-47）处置，不成候选行 |

- 发布 tags 5 条（`1.0.0` / `1.1.0` / `1.2.0` / `v1.0` / `v1.1`）为发布标记，保留不成行；bare `master@1c31ea87` 属旧根部署基线（禁碰，D-47）。

## 派生残留（无主）

| 对象 | 归属分支 | 判定依据 | 丢失清单摘要 |
|---|---|---|---|
| — | — | 空集（observed）：ssh `kubectl get ns` 实测 8 个 ns，本项目圈定（`<项目>-ns-owner` 标注优先、`aindops-` 前缀 / 旧面 `andops-` 兜底）= 0；`myagent-master` 属他项目不圈定 | 无 |

## 派生残留对账（只读）

集群侧只读对账（ssh 115 `kubectl get ns -o json`，只读直连依据 `skills/_shared/references/safety-redlines.md` §二）：共 8 个 ns——default / ingress-nginx / kube-node-lease / kube-public / kube-system / local-path-storage / monitoring / `myagent-master`（与 12-02 轮一致）。归属标注无 `<项目>-ns-owner`；前缀圈定 0 命中；11-28 记录的派生残留 ns 已消失（12-02 复核，本轮维持）。结论：派生残留 = **空集（事实）**，无回收候选；[禁止] 直连集群执行变更。

## stash 残留

| 机器 | ref | 提交 | 改动文件面 | 可还原 |
|---|---|---|---|---|
| local | — | — | — | 空集（observed；`git stash list` 空） |
| target | - | - | - | 空集（observed，ssh 直读旧根 / 新根 bare `stash list` 均空；引擎探针仍 `unobserved:git-failed:stash-log`，记因保留） |

- 「可还原」判据指针 `skills/_shared/references/safety-redlines.md` §三；空集也落行。复核推进：F-187 同族的 stash 目标面缺口本轮以 ssh 直读补全（unobserved → observed 空集）。

## 会话回收

- 12 条闲置 top-level（11 master + 1 游离 `10ef398c`，idle 2.56–4.68d > 阈值 2d）经宿主 `archive_session` 归档：**12/12 成功**（回执一致：`检出清理：unknown（分支始终保留）`，master / 游离会话无检出分支，预期）。
- 62 条闲置子会话（idle 2.90–18.84d）：归档通道复测为 **F-138 第二实证**——探针（`17b25656`，idle 2.90d）宿主拒绝 `session/not-found`（live sessions 与持久化面均无此会话）→ 子会话非宿主一级归档对象，归档态随父继承；父面多数不在活跃投影（`cwd-mismatch:23`）→ 本轮保留并列记因，口径收敛承接 D-19（已立项）。
- 纯会话回收豁免「先固化后回收」前提（不删任何 worktree / 分支）；实删 owner = `aind-feature-discard`（`delete-session`），本 skill 只归档 + 出候选批清单 + 显式交接。
- 候选批清单 = 「已归档会话（可删候选）」全表（6 条存量 + ≤12 条本轮新增）；「代码工作已入 git」判定 = 是（master / 游离会话工作面 = master 提交，均已入库）；删除前置 = 已归档 + 已入 git + `dry_run` 预览 + 批清单一次授权。

## 已归档会话（可删候选）

| 会话 | 标题 | 目录 | 大小 | 闲置天数 |
|---|---|---|---|---|
| `1822abc1-6304-4368-8bcf-553143d16295` | 成本优化需求确认 (4) | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-1822abc1-6304-4368-8bcf-553143d16295` | 1.1 MB | 4.87 |
| `3b3f8ecc-00ac-4794-b809-89097092e741` | 成本优化需求确认 (3) | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-3b3f8ecc-00ac-4794-b809-89097092e741` | 1.1 MB | 4.87 |
| `5e2683e8-f334-480e-9890-9a098bb7a2b0` | 成本优化需求确认 (2) | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-5e2683e8-f334-480e-9890-9a098bb7a2b0` | 1.1 MB | 4.87 |
| `c2f90f34-64c5-4fd5-9c00-c95eb706157c` | 成本优化需求确认 (5) | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-c2f90f34-64c5-4fd5-9c00-c95eb706157c` | 1.2 MB | 4.87 |
| `b04e8bb3-43cb-43f6-b38d-354b0eb84901` | 产品定义 | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-b04e8bb3-43cb-43f6-b38d-354b0eb84901` | 4.6 MB | 4.13 |
| `eab1b71a-8e3a-457f-838c-bd380596ec36` | OpenSpec Explore Command | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-eab1b71a-8e3a-457f-838c-bd380596ec36` | 2.4 MB | 3.89 |
| `8a43722c-9c96-48ad-ab07-fdecea38bec7`（本轮新增） | 成本 | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-8a43722c-9c96-48ad-ab07-fdecea38bec7` | 1.9 MB | 4.68 |
| `250a2b35-ccda-4a01-a729-426de0339832`（本轮新增） | /and-workitem-close 现场确认… | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-250a2b35-ccda-4a01-a729-426de0339832` | 0.7 MB | 4.66 |
| `c0beca4b-fd9a-4e75-81eb-f63abe292156`（本轮新增） | workitem-register 运营度量设计 | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-c0beca4b-fd9a-4e75-81eb-f63abe292156` | 0.2 MB | 4.59 |
| `d670f7aa-ca2b-4f34-ba55-311fa8724109`（本轮新增） | 修复 master 台账投影失配 | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-d670f7aa-ca2b-4f34-ba55-311fa8724109` | 0.4 MB | 4.14 |
| `42bb1a62-1dd2-4b90-b225-42fef87c6783`（本轮新增） | 查询监控确认编译状态 | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-42bb1a62-1dd2-4b90-b225-42fef87c6783` | 0.5 MB | 4.05 |
| `acb93a96-ec6e-4c66-b71d-4ed8a137f808`（本轮新增） | Feature Admission Command | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-acb93a96-ec6e-4c66-b71d-4ed8a137f808` | 1.7 MB | 3.88 |
| `8497703f-2249-4035-9f73-250e2bae40fa`（本轮新增） | 确认当前所处模式 | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-8497703f-2249-4035-9f73-250e2bae40fa` | 0.05 MB | 3.78 |
| `f22ed20e-85ee-491d-8133-4987d2ace3d9`（本轮新增） | /openspec-explore 只做一件事… | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-f22ed20e-85ee-491d-8133-4987d2ace3d9` | 0.04 MB | 3.78 |
| `10ef398c-4016-4f83-8634-e9d47bc05e29`（本轮新增 · 游离） | 询问助手当前所处模式 | -（目录不在项目桶 `--D-code-andops--`，以归档回执为准） | - | 3.75 |
| `6d14a42e-9bf0-49cd-83f6-9bc4a830d09c`（本轮新增） | 仅回复 ok 的测试 | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-6d14a42e-9bf0-49cd-83f6-9bc4a830d09c` | 0.03 MB | 2.74 |
| `8b1682ee-bf38-401b-b08d-74156771a481`（本轮新增） | Tidy Up AIND Environment | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-8b1682ee-bf38-401b-b08d-74156771a481` | 1.1 MB | 2.69 |
| `6828e48e-2003-4ec4-8241-6b6944a1d9a8`（本轮新增） | OpenSpec 技能调用基准测试设计 | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-6828e48e-2003-4ec4-8241-6b6944a1d9a8` | 4.6 MB | 2.56 |

- **可删候选 [禁止] 读作授权**：删除由 `aind-feature-discard`（或下一轮 tidy）经 `delete_session` 执行（前置：已归档 + 代码工作已入 git + `dry_run` 预览；批清单 + 一次授权）。上轮状态承接：`1822abc1` / `3b3f8ecc` / `5e2683e8` / `c2f90f34` 为 12-02 轮 `blocked-host`（`session-live`）复删对象——本轮复测归档态在册、闲置门已过，**复查第 2 轮**；`b04e8bb3` / `eab1b71a` 上轮闲置门未过（1.41d / 1.17d），本轮已过线入批。批清单合计 **18 条**（6 存量 + 12 本轮新增，约 22.8MB）。

## 目标机游离工作树（detached / 非工作树目录）

| 路径 | 形态 | HEAD | dirty | 判定 |
|---|---|---|---|---|
| `~/.andops/worktrees/aindops/<unregistered>`（引擎探针路径） | 非注册目录 | - | - | 未判定（`ls-unavailable`；F-187 点位错位同族——真实布局旧根 `feature/` 已空，见「清理审计」） |

- `target_worktrees_source=observed`（引擎口径）；本轮 ssh 实读：旧根 feature 树 0、新根树 0，真实工作树面无候选。**候选 ≠ 授权**。

## 生命周期对象清单

> C 表按 `skills/_shared/references/lifecycle-object-contract.md` 取值；tidy 阶段只读渲染 + `audit` / `archive-session` 动作回写；本轮对象未收口记「admit 未收口」，[禁止] 接管 owner。

| object_id | object_type | identity_value | lifetime | owner | stage | state | last_action | next_action | evidence | blocked | skip_reason | skip_authority |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| t-shell-1 | worktree | .agents/worktrees/relocate-workbench-norm（空壳残目录） | ephemeral | repo | tidy | disposed | purge | - | 残区表（`-Force` 0 条目、未注册）；核验 `Test-Path=False`（12-05 12:19） | null | null | null |
| t-tref-1 | feature-branch | 115:旧根 bare refs/heads/feature/converge-article-docs | ephemeral | machine | tidy | blocked | audit | delete | 本报告目标机分支残留行（`70d673a8`） | blocked-baseline | 基线陈旧假拒 | plan（D-47 / F-187） |
| t-tref-2 | feature-branch | 115:…refs/heads/feature/norm-gate-hygiene | ephemeral | machine | tidy | blocked | audit | delete | 同上（`026d9fd2`） | blocked-baseline | 同上 | plan |
| t-tref-3 | feature-branch | 115:…refs/heads/feature/relocate-workbench-norm | ephemeral | machine | tidy | blocked | audit | delete | 同上（`92b1e5b4`） | blocked-baseline | 同上 | plan |
| t-tref-4..7 | feature-branch | 115:…refs/remotes/origin/feature/*（4 条 tracking） | ephemeral | machine | tidy | blocked | audit | delete | 同表 4 行（`70d673a8` / `48b90208` / `75abc067` / `92b1e5b4`） | blocked-baseline | 同上 | plan |
| t-tref-8 | feature-branch | 115:…refs/tmp/rebind115 | ephemeral | machine | tidy | blocked | audit | delete | 同表（`c78bad4f`） | blocked-baseline | 同上 | plan |
| t-ses-01..12 | session | 12 条闲置 top-level（id 见「纯会话回收」） | ephemeral | host | tidy | archived | archive-session | delete-session | 「纯会话回收」表（idle 2.56–4.68d）；工具回执 12/12（检出清理=unknown，分支保留） | null | null | null |
| t-ses-sub-agg | session | dsh 闲置子会话 ×62（idle 2.90–18.84d，聚合行） | ephemeral | host | tidy | blocked | audit | archive-session | F-138 复测第二实证：探针返 `session/not-found`（12-05） | blocked-host | 子会话非宿主一级归档对象，随父继承 | plan（D-19） |

## 体积预算（测量 · 软监控）

| 分项 | 字节 | 件数 | 预算字节 | over | 30天净增(行) |
|---|---|---|---|---|---|
| runs | 20608177 | 2627 | 12582912 | true | 0 |
| raw_manifest | 16149 | 1 | 1048576 | false | 44 |
| events | 501856 | 2 | 2097152 | false | 473 |
| archive | 6136918 | 1741 | 8388608 | false | 31462 |

- `runs` 超线：观察项 **F-183（P2 待修）**已登记，本轮数值与 12-02 轮持平（20,608,177 字节 / 2,627 件零增长）；不新增登记（查重 F-183），登记不阻断（软监控）。其余分项在线内。

## 应用制品 / 缓存占用分析

- 本轮**无机器岗 registry 占用画像输入**（线下画像未提供）；依据 = 零工作负载项目声明（`deploy/project.yaml` 生产镜像清单为空，`build` 幂等不产镜像）+ 本轮分支台账（feature 分支 0）。
- 上轮画像基线（2026-11-28）：registry（`192.168.31.115:5000`）总占用 16G，含他项目 `myagent` / `mynewapi`；本项目应用命名空间为空，`andops/runner-*` 为机器级测试基础设施。

| 命名空间 / 仓库 | tag 数 | 占用 | 活跃分支引用 | 建议 |
|-----------------|-------|------|-------------|------|
| `aindops`（应用镜像命名空间） | 0 | - | 0 | 无需清理（零工作负载项目，无应用镜像 tag 候选） |
| `andops/runner-python` / `runner-node` / `runner-go` | 各 1 | 含于 registry 总 16G | 0（机器级 runner） | 保留（测试基础设施，不是应用制品） |

- 本 skill 不自动删；人工确认后经入口 `deploy/deploy.sh prune --scope images|ns|tmp [--dry-run]` 执行（`~/.andops/tmp/andops` 的 896K 正属 `--scope tmp` 候选，见「游离物」表）。

## 动作结果（证据）

### 游离态固化（无条件）

| 目录 | 分支 | 提交 hash | 合并 master 同步 | 推送 |
|---|---|---|---|---|
| — | — | — | — | 无游离态对象（worktree 仅 master；master 脏 1 件为 CLI 生成物，归物主） |

### 清理（代码终端态：已合并+干净+非 in-progress）

| 对象类型 | 标识 | 结果 |
|---|---|---|
| 残目录 | `.agents/worktrees/relocate-workbench-norm`（空壳） | 已清理（空壳删除，非 git 动作；核验 `Test-Path=False`，目录已消失） |
| worktree / branch | — | 0 删除（本地与远端已合并载体面 = 空集；目标机 bare ref 残留只读记账交办） |

### 环境回收（目标机分支派生对象）

| 对象 | 分支 | 目标机工作树 | ns | 镜像 tag |
|---|---|---|---|---|
| —（只读对账轮） | bare ref 残留见「目标机分支残留（无主）」 | 树面空集（事实） | 本项目 ns 空集（事实） | 无候选（零工作负载） |

### 回收（会话闲置, recycle：回收沙箱会话, 保留分支）

| 对象 | 沙箱 | 会话 | 分支(保留) |
|---|---|---|---|
| master / 游离会话 ×12 | -（纯会话，无沙箱） | 已归档 12/12（dsh 工具通道，检出清理=unknown，分支保留） | 无（master 会话无检出分支） |

### 纯会话回收（master/游离会话, 仅删会话）

| 类别 | 会话 | 闲置 | 结果 |
|---|---|---|---|
| master 会话 | `8a43722c-9c96-48ad-ab07-fdecea38bec7`「成本」 | 4.68d | 已归档（cleanup=unknown，无检出分支） |
| master 会话 | `250a2b35-ccda-4a01-a729-426de0339832`「/and-workitem-close 现场确认…」 | 4.66d | 已归档（cleanup=unknown，无检出分支） |
| master 会话 | `c0beca4b-fd9a-4e75-81eb-f63abe292156`「workitem-register 运营度量设计」 | 4.59d | 已归档（cleanup=unknown，无检出分支） |
| master 会话 | `d670f7aa-ca2b-4f34-ba55-311fa8724109`「修复 master 台账投影失配」 | 4.14d | 已归档（cleanup=unknown，无检出分支） |
| master 会话 | `42bb1a62-1dd2-4b90-b225-42fef87c6783`「查询监控确认编译状态」 | 4.05d | 已归档（cleanup=unknown，无检出分支） |
| master 会话 | `acb93a96-ec6e-4c66-b71d-4ed8a137f808`「Feature Admission Command」 | 3.88d | 已归档（cleanup=unknown，无检出分支） |
| master 会话 | `8497703f-2249-4035-9f73-250e2bae40fa`「确认当前所处模式」 | 3.78d | 已归档（cleanup=unknown，无检出分支） |
| master 会话 | `f22ed20e-85ee-491d-8133-4987d2ace3d9`「/openspec-explore 只做一件事…」 | 3.78d | 已归档（cleanup=unknown，无检出分支） |
| 游离会话 | `10ef398c-4016-4f83-8634-e9d47bc05e29`「询问助手当前所处模式」 | 3.75d | 已归档（cleanup=unknown，无检出分支） |
| master 会话 | `6d14a42e-9bf0-49cd-83f6-9bc4a830d09c`「仅回复 ok 的测试」 | 2.74d | 已归档（cleanup=unknown，无检出分支） |
| master 会话 | `8b1682ee-bf38-401b-b08d-74156771a481`「Tidy Up AIND Environment」 | 2.69d | 已归档（cleanup=unknown，无检出分支） |
| master 会话 | `6828e48e-2003-4ec4-8241-6b6944a1d9a8`「OpenSpec 技能调用基准测试设计」 | 2.56d | 已归档（cleanup=unknown，无检出分支） |
| 子会话（聚合） | ×62（idle 2.90–18.84d；探针 `17b25656`） | 超阈 | 保留（通道不可用：F-138 第二实证，宿主返 `session/not-found`；随父继承） |

### 会话明细（master 会话展开）

| 会话 | 状态 | 闲置 | 处置 |
|---|---|---|---|
| `3afb36dc…`「Tidy AI Development Environment」（本会话） | 活跃 | 0.0d | keep（会话 id 级保护，无条件保留） |
| `00b0cf41…`「简化记忆文章系列规范立项」 | 活跃 | 0.04d | keep |
| `185b31aa…`（无标题） / `3430066f…`（无标题） / `5164af6f…`（无标题） | 活跃 | 1.62d | keep（阈值内 ×3） |
| 闲置 top-level ×11（全 id 见「纯会话回收」表） | 闲置 | 2.56–4.68d | recycle → 已归档 11/11（dsh 工具通道） |
| 闲置子会话 ×62（聚合，idle 2.90–18.84d） | 闲置 | 超阈 | 保留（通道不可用，F-138 第二实证，随父继承） |
| `10ef398c…`「询问助手当前所处模式」（游离） | 闲置 | 3.75d | recycle → 已归档（游离会话，超阈） |

### 保留

| 对象 | 原因 |
|---|---|
| M（master worktree） | 执行入口 / 部署基准，固定 keep，不成候选行（F-86） |
| 当前会话 `3afb36dc…` | 会话 id 级保护（无条件保留） |
| 4 条活跃 master 会话 + 1 条活跃游离外会话 | 阈值内（≤2d） |
| 62 条闲置子会话 | 归档通道不可用（F-138 第二实证：`session/not-found`），随父继承 |
| 5 个 complete change（master 直驻） | 归档归 `aind-feature-admit`（admit 未收口，本 skill 不接管） |
| 旧根 bare `master@1c31ea87` + 基线树、发布 tags ×5 | 部署基线（禁碰）/ 发布标记（D-47 域） |
| `cwd-mismatch:23` / `orphan-dirs:17` 跳过面 | 盘点记因面（漏扫可反推）；口径收敛见 D-19（已立项） |

### 卡死

| 对象 | 原因 | 建议 |
|---|---|---|
| （无新增） | — | 目标机 3 条 heads + tracking 假拒为历史 blocked-baseline 记因，非本轮新增卡死 |

### 异常

| 停止点 | 原因 |
|---|---|
| 盘点（目标机面） | 引擎点位路径错位未修（**F-187 仍 P0 待修**）：`target_branches=0` 记 observed 为假象 → 本轮未采信，ssh 实读补全分支 / stash / 游离树三面 |
| master 提交面 | master 树 1 件未提交改动（`.dsh/.aindops-manifest.json`，CLI 0.4.0 版本记录生成物）——非本轮产物，留待物主收口；本报告按显式路径提交不受影响 |
| 会话归档 | 62 条子会话通道复测为 F-138 第二实证（探针 `17b25656` 宿主返 `session/not-found`）→ 保留 + 记因；top-level 12/12 归档成功无异常 |

### 声明落点之外的游离物（物主清理 · 验收）

| 对象 | 位置 | 规模 | owner | 动作 | 验收判据 | 上轮状态 |
|---|---|---|---|---|---|---|
| `~/.andops/tmp/andops`（cleanup-tmp.sh / evidence-20261129-converge-article-docs / evidence-20261129-final / qualify-20261129） | 目标机一次性域 | 896K | 入口 | 入口 `prune --scope tmp` / 人确认 | 下轮该路径清空 | **连续第二轮未清空**（896K / 4 项持平，12-02 验收未达成；本轮升级为需要你处理①级并列） |
| 双根并存：`~/.andops`（987M）与 `~/.aindops`（19M） | 目标机 home 根 | 987M + 19M | 人（收敛裁决）+ 入口（ANDOPS_HOME 默认） | 人裁决目标根后立 change（D-47 已登记） | 下轮双根收敛或已立项承接 | 承接中（D-47）；旧根较 12-02 轮 -513M（9 树删除生效） |
| `.dsh/.aindops-manifest.json` 未提交改动（cliVersion 0.2.0→0.4.0） | 本地执行侧 master 树 | 1 件 | 人 / 物主（CLI 维护线） | 人确认后收口提交 | 该改动不再出现在下轮 master `git status` | 首次 |

- 依据：目标机只读盘点（ssh `ls` / `du` / `kubectl get ns`，2026-12-05）+ 本地 `git status --porcelain` + owner 三分；本 skill 不删除 / 不移动（空壳残目录清理除外，见「清理审计」），清理归物主（入口 `prune` 或人）。
- 本地执行侧：master 树根无非受管未跟踪散落件（porcelain 仅 1 件已跟踪修改）；`temp/` 为受管面（本轮新增工作目录 `temp/env-tidy-20261205/`，盘点取证用，受管）。

## 结果

治理完成：归档 12 条闲置 top-level 会话（11 master + 1 游离，宿主 `archive_session` 工具通道 12/12 成功；62 条闲置子会话通道复测为 **F-138 第二实证**——`session/not-found`——保留并记因，口径收敛承接 D-19）；空壳残目录 `.agents/worktrees/relocate-workbench-norm` 已清理并核验消失（本地 worktree 域归零）；代码对象 0 删除——目标机旧根 bare 8 条已合并残留 ref（3 heads + 4 tracking + `refs/tmp/rebind115`）逐条 ancestor 实测零损失，仍被陈旧基线假拒所堵（D-47 / F-187 待解），交 `aind-feature-discard` 乙 / 丙档；集群侧派生残留空集（事实）；stash 面 local / target 双空集（ssh 直读，F-187 同族缺口本轮补全）；候选批清单 = 已归档会话 **18 条**（6 存量 + 12 新增，约 22.8MB，含 4 条上轮 `blocked-host` 复删对象，复查第 2 轮），交 `aind-feature-discard` 授权实删；`runs` 体积超线持平（F-183 复核）；`~/.andops/tmp/andops` 连续第二轮验收未达成（升级「需要你处理」）。报告已落盘并按显式路径提交。

## 图例

- 短把手：M = `D:/code/andops`（master worktree）；目标机 = 机器声明面 `.dsh/machines/active` = `115`（HOST `10.126.126.1`，`SSH_USER=root`）；旧根 `~/.andops` / 新根 `~/.aindops` 双根并存（D-47）；声明面根 = `.dsh`。
- 会话：`<id 前 8 位>` ←→ title（见「会话明细」与「纯会话回收」表）。
