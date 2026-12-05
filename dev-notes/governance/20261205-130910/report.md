# 受控废弃报告 20261205-130910

- 时间：2026-12-05 13:09:10（总览先落盘）；结果节补落于本轮末
- 应用：aindops
- 执行入口：M（`D:/code/andops`，master worktree，checkout 在 `master`）
- entry_fingerprint：branch `master` / worktree `D:/code/andops` / host `LAPTOP-54A5IK37` / session `session-3afb36dc-daae-41a4-94c3-c6938923603c`（宿主会话映射 `N/A（dsh 不支持 会话映射）`）
- 候选来源：`dev-notes/governance/20261205-121620/report.md`（目录名排序最新的 `aind-env-tidy` 治理报告，头部「worktree 环境治理报告」标识命中）；分支台账 C 类孤儿 = 空集（本地 feature 面 0，`worktree_branch_changes.py` 台账无未合并行）；报告 = 菜单非通行证，删除决策经本轮逐对象复验 + 人工授权
- 空集小节：`## 候选对象（未合并）`（甲档）= 空集 · `## 已合并载体残留（无主）`（乙档载体）= 空集 · `## 派生残留（无主）`（丙档）= 空集 · `## stash 残留`（甲档）= 空集——四类候选为空，不阻断在批两组
- 操作档（profile）：apply
- 会话闲置阈值：2 天（`.dsh/aindops.yaml` `skills.aind-env-tidy.idle_days=2`；删除时刻复验实时 `idle`）
- 受众面：人读面 = 要点/候选/归纳；交接面 = 候选 / 授权 / 复验 / 删除表固定列；机器读面 = 无

## 要点

- 本轮已删：**bare 内 5 条 ref**（4 条 `origin/feature/*` tracking + `refs/tmp/rebind115`）+ **18 条已归档会话**（约 22.8MB，含 4 条上轮 `blocked-host` 复删对象）；**3 条 feature heads 假拒保留**——基线对齐两路机制均被 git 拒（bare 拒 merge / fetch 拒入 checked-out 分支），按停止纪律不越权改道，维持 D-47 / F-187 挂账。bare `master@1c31ea87` 与基线树未动。
- 本轮候选两组：**A 组（乙档批量）**目标机旧根 bare 8 条已合并孤儿 ref（按 F-87 归 5 个授权单元）；**B 组（乙档形态）**已归档会话 18 条（6 存量 + 12 上轮 tidy 新归档，约 22.8MB）。甲 / 丙 / stash / 本地载体四类候选均为空集。
- A 组前置：3 条 feature heads 无 upstream 配置，`-d` 将按陈旧基线 `master@1c31ea87` 假拒 → 需先**基线对齐**（bare `master` `1c31ea87` → `e0a4a62`，fetch origin master + `merge --ff-only`，只快进不改写、前后 SHA 双留痕；bare 侧执行不触碰任何工作树文件）；`refs/tmp/rebind115` 已在陈旧基线内（ancestor rc=0），无需对齐即可删。
- B 组逐条过闸：已归档 ✓ + 代码工作已入 git = 是（master/游离会话工作面 = master 提交）+ 实时 idle 2.59–4.9d ≥ 2d（本轮预检）→ `delete_session(dry_run:true)` 预览后显式执行；宿主拒 → `blocked-host` 保留记因。
- 远端删除单独确认：本轮**无 gitee 远端分支删除**（gitee 仅 `master@e0a4a62`，无 feature ref）；bare 内 `refs/remotes/origin/feature/*` 为本地记账 ref，随 heads 单元一并处置。

## 候选清单

| 对象 | 类型 | 主要内容 | 丢失清单 | 是否已被取代 |
|---|---|---|---|---|
| U-R1 旧根 bare `refs/heads/feature/converge-article-docs` + `refs/remotes/origin/feature/converge-article-docs`（同 tip） | target-branch ref ×2 | 2026-11-29 文章收敛迭代 ref；尖端 `70d673a88da1a0a7de4dda783b607f355b01afd2`；已并入现行 master（ancestor rc=0 本轮实测） | 仅 ref 本体（内容 blob-reachable 现行 master，零内容损失） | 是（内容在现行 master，change 已归档） |
| U-R2 旧根 bare `refs/heads/feature/norm-gate-hygiene` + `refs/remotes/origin/feature/norm-gate-hygiene`（同 tip） | target-branch ref ×2 | 2026-11-29 规范门禁卫生迭代 ref；尖端 `026d9fd2ebb64b61a2d79b2b6cbcacec8c3d52f0`；已并入现行 master（rc=0） | 同上 | 是 |
| U-R3 旧根 bare `refs/heads/feature/relocate-workbench-norm` + `refs/remotes/origin/feature/relocate-workbench-norm`（同 tip） | target-branch ref ×2 | 2026-12-01 工作台规范归位迭代 ref；尖端 `92b1e5b4e512cfd4e6e3f8be245c11074987aae2`；已并入现行 master（rc=0）；本地对应空壳残目录已于 12-05 tidy 清理 | 同上 | 是 |
| U-R4 旧根 bare `refs/remotes/origin/feature/inflight-ledger-closeout`（tracking-only） | target-branch ref ×1 | 2026-11-29 在途台账收口迭代的 remote-tracking 残留；尖端 `48b90208a2af806560a1d802fd92c766c73c39cf`；已并入现行 master（rc=0）；head 已于 12-02 轮删除（U-T2） | 同上 | 是 |
| U-R5 旧根 bare `refs/tmp/rebind115`（自定义命名空间） | target-branch ref ×1 | rebind115 迭代遗留 ref（`test(qualify): 终态证据重绑…`）；尖端 `c78bad4f3389af64fcfeb95c12b762eb302bdf21`；**已在陈旧基线内**（ancestor of bare `master@1c31ea87` rc=0）→ 无需基线对齐即可删 | 同上 | 是 |
| SES-BATCH 已归档会话 ×18（6 存量 + 12 上轮 tidy 新归档） | session | master / 游离会话对话记录（约 22.8MB）；工作面 = master 提交（已入库）；`10ef398c` 为纯探针游离会话（无代码工作）；4 条为上轮 `blocked-host`（`session-live`）复删对象（已复查 2 轮，本轮归档态在册） | 会话对话记录（删除不可逆；逐条 id 见「逐个归纳」） | 是（对应工作均已收口入库） |

- 执行入口（部署基准 `master`）不在候选面（F-86）；本地已合并载体面 = 空集（12-02 轮已清）；gitee 远端无 feature ref，无远端删除步骤。

## 逐个归纳（主要内容 + 丢失清单 + 是否已被取代）

- **通道判定方法**：8 条 ref 全部为已合并孤儿（对**现行本地 master** `merge-base --is-ancestor` rc=0 本轮逐条实测，证据见 tidy 报告「目标机分支残留（无主）」与本报告复验表）；`U-R5` 额外实测对**陈旧基线** `1c31ea87` ancestor rc=0（免对齐直删）。删除通道全部为通道 1 等价（无可删实件、纯 ref 记账），`path=clean`、`proof=null`。
- **U-R1（converge-article-docs）**：11-29 迭代 `feature/converge-article-docs` 的 bare ref 对（head + tracking，同 tip `70d673a8`）。该迭代 4 个 complete change 已归档、内容已并入 master；目标机树与本地树已于 12-02 删除。**删除会丢**：仅两个 ref 记账条目；head 无 upstream 配置 → `-d` 预期按基线假拒，需基线对齐前置。
- **U-R2（norm-gate-hygiene）**：同代迭代 `feature/norm-gate-hygiene` 的 ref 对（tip `026d9fd2`）；4 个 complete change 已归档；树已删（12-02 U-T3）。删除前置同 U-R1。
- **U-R3（relocate-workbench-norm）**：12-01 迭代 `feature/relocate-workbench-norm` 的 ref 对（tip `92b1e5b4`）；12-01 轮 admit 记 kept（blocked-env）承继至今；本地空壳残目录已于 12-05 tidy 清理。删除前置同 U-R1。
- **U-R4（inflight-ledger-closeout tracking）**：head 已删（12-02 U-T2 经 upstream 判通过），tracking ref 作为该迭代最后残留随批清理；tracking ref 删除为 bare 本地记账（`fetch` 可重建），不触 gitee。
- **U-R5（refs/tmp/rebind115）**：rebind115 迭代遗留的自定义命名空间 ref（非 `refs/heads`，不经 `branch -d`；以 `update-ref -d` 删除，删除前实测其 tip 对 bare HEAD `1c31ea87` ancestor rc=0——合并状态等价 `-d` 通过，非绕过合并检查）。
- **SES-BATCH（会话批）**：18 条逐条带实时 `idle`（本轮预检 2.59–4.90d 全过线）；`1822abc1` / `3b3f8ecc` / `5e2683e8` / `c2f90f34` 为 12-02 轮 `blocked-host` 复删对象（复查第 2 轮，本轮归档态在册）；`b04e8bb3` / `eab1b71a` 上轮闲置门未过、本轮已过线；其余 12 条为上轮 tidy 新归档。**删除会丢**：对话记录（不可逆）；工作树 / 分支不删（会话删除只清宿主记录）。
- **基线对齐（A 组前置，独立授权项）**：bare `master` `1c31ea87`（11-28）落后现行 tip 70+ 提交；对齐 = `git -C bare fetch origin master` + `git -C bare merge --ff-only FETCH_HEAD`（只快进不改写；bare 侧执行，无工作树文件变更；`master@1c31ea87` 与对齐后 SHA 双留痕，reflog 可回退）。**不做对齐的后果**：U-R1..R3 的 3 条 heads 假拒保留（tracking ref 与 U-R5 仍可删）。

## 人挑选 / 授权

| 对象 | 授权人 | 理由 | 档位 |
|---|---|---|---|
| A 组 8 条 bare ref（U-R1..R5 共 5 单元）+ 基线对齐前置 | 人（会话内选项授权，2026-12-05 13:10） | 已合并零内容损失；解堵 D-47 / F-187 挂账的基线假拒；对齐只快进不改写、SHA 双留痕 | 乙 |
| B 组 18 条已归档会话 | 人（同上，批清单 + 一次授权） | 已归档 + 工作已入 git + 实时 idle 全过线；对话记录不可逆已呈现 | 乙档形态 |

## 逐对象复验

| 对象 | 复验结果 | 结果 | 备注 |
|---|---|---|---|
| U-R1 `refs/heads/feature/converge-article-docs` | ref 在 ✓ tip 一致（`70d673a8`）✓ 对现行 master ancestor rc=0 ✓ 基线对齐不可达（见异常） | 保留（baseline-stale） | `-d` 假拒 rc=1（对 `master@1c31ea87` 非合并） |
| U-R2 `refs/heads/feature/norm-gate-hygiene` | 同上（`026d9fd2`） | 保留（baseline-stale） | 同上 |
| U-R3 `refs/heads/feature/relocate-workbench-norm` | 同上（`92b1e5b4`） | 保留（baseline-stale） | 同上 |
| U-R1 tracking `origin/feature/converge-article-docs` | ref 在 ✓ tip 一致 | 已删（`-dr` rc=0） | was `70d673a88` |
| U-R2 tracking `origin/feature/norm-gate-hygiene` | 同上 | 已删 | was `75abc067f` |
| U-R3 tracking `origin/feature/relocate-workbench-norm` | 同上 | 已删 | was `92b1e5b4e` |
| U-R4 tracking `origin/feature/inflight-ledger-closeout` | 同上 | 已删 | was `48b90208a` |
| U-R5 `refs/tmp/rebind115` | ref 在 ✓ tip 一致（`c78bad4f`）✓ 对 bare HEAD ancestor rc=0（免对齐判据成立） | 已删（`update-ref -d` rc=0） | 合并状态等价 `-d` 通过，非绕过合并检查 |
| SES ×18 | `dry_run` 五段计划一致 ✓（session-directory / projection-cache / workspace-accounting / archive-registration would-unarchive / pin none）+ 归档态在册 + 实时 idle 2.59–4.90d ≥ 2d（删除时刻复验） | 18 已删 / 0 拒 | 2 条悬空检出记录（见异常） |

## 删除结果

| 对象 | 复验结果 | 结果 | 备注 |
|---|---|---|---|
| 4 条 `refs/remotes/origin/feature/*` tracking ref | 一致 | 已回收（path=clean，proof=null） | bare 本地记账删除，gitee 远端未触 |
| `refs/tmp/rebind115` | 一致 | 已回收（path=clean，proof=null） | `update-ref -d`（免对齐判据） |
| 3 条 `refs/heads/feature/*` head | 一致 | 保留（`不应删`—附因 baseline-stale） | 对齐不可达（授权前提「不碰工作树文件」下无合规机制），不越权改道；交下轮随 D-47 / F-187 解堵后乙档 |
| SES 18 条（含 4 条复删对象） | 五段一致 | 已删（四态=已回收；`present: false`） | 约 22.8MB 释放；`workspace-accounting` 14 detached / 4 none；`10ef398c` 目录在 `--D-code-andops-temp-parent-discovery-probe--` 桶一并删除 |
| 终态复核（bare `for-each-ref` 全量） | — | heads feature 面 = 0；bare 剩 `master@1c31ea87` + 发布 tags ×5 + `origin/HEAD` / `origin/master`（tracking 已被 fetch 刷新为 `afbaf147`） | `master` 与基线树未动 ✓ |

## 异常

| 停止点 | 原因 |
|---|---|
| A 组首轮脚本空转 | pwsh 管道 BOM 吃掉首行变量赋值 → 全部命令 rc=128 **零写动作**（bare 未改动）；修正脚本（去变量 + 首行吸收 BOM）重跑，流程偏差留痕 |
| 基线对齐不可达（3 heads 保留的根因） | bare 内 `merge --ff-only FETCH_HEAD` → `fatal: this operation must be run in a work tree`（bare 拒 merge）；改道 `fetch origin master:master`（git 自身 ff 把关）→ `fatal: refusing to fetch into branch 'refs/heads/master' checked out at '/root/.andops/worktrees/andops/master'`（master 正被基线工作树 checkout）；基线工作树 6506 件脏属部署基准（禁碰，12-02 轮纪律）→ 授权前提「不碰任何工作树文件」下无合规对齐机制 → 按停止纪律该 3 对象停、保留，维持 D-47 / F-187 挂账 |
| fetch 副效应记账 | `fetch origin master`（预检对齐第一步，rc=0）顺带把 bare `refs/remotes/origin/master` 从 `bef1f4fc` 刷新为 `afbaf147`（tracking 记账刷新，无风险；`origin/HEAD` 随动） |
| B 组悬空检出记录 ×2 | `b04e8bb3`（检出 `dsh-b04e8bb3-1166@.agents/worktrees/dsh-b04e8bb3-1166`）与 `eab1b71a`（检出 `add-skill-invocation-discipline@.agents/worktrees/add-skill-invocation-discipline`）：检出路径已不在磁盘，宿主侧悬空记录——删除正常完成，如实留痕（12-02 轮 `10cef650` 同族现象） |

## 图例

- M = `D:/code/andops`（master worktree）；目标机 = 机器声明面 `.dsh/machines/active` = `115`（HOST `10.126.126.1`，`SSH_USER=root`）；旧根 `~/.andops` / 新根 `~/.aindops`（D-47）；本轮所涉 bare = 旧根 `~/.andops/repos/andops.git`。
- 候选来源报告：`dev-notes/governance/20261205-121620/report.md`（tidy，2026-12-05 12:16）。
