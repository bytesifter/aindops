# 问题台账

- 定位：对内、常驻、活的缺陷 / 债务台账；**不参与准出 / 准入门禁**；`docs/charter.md` 只留立项定位与指针。
- **单写者**：feature 侧（`and-feature-qualify`）在验证报告写「实施发现 + 去向 / 待登记清单」，不改本文件；master 侧（`and-feature-admit` / `and-env-tidy` / `and-feature-discard`）统一登记、派发、关闭。
- 状态闭集：`待修` / `已派发(<change>)` / `暂缓` / `已关闭(<change 或 commit>)`；`暂缓` 必须写可判定的复议触发点。
- 领域闭集：`入口` / `skill` / `规范` / `环境` / `回收`；优先级闭集：`P0` / `P1` / `P2`。
- 定级：按 `norms/AGENTS-priority.md`（v0.2）的五维打分（总分 + 标签记入「评分」列，判据 §七）；档位只是分带，排批次按总分降序取前 N。依据锚点：既有开放行转录 declare-priority-rules §D9 校准锚；F-33..F-36 首评逐维依据见 `openspec/changes/wire-priority-contract-consumers/design.md` 校准补遗。
- 编号 `F-xx` 稳定、不复用、不重排；登记前先查重（同证据 / 同影响面合并）。
- 关闭：移入「已关闭（索引）」一行，完整证据与决策留在关闭它的 change / 报告。

## 开放问题

| 编号 | 领域 | 问题 | 证据（短指针） | 影响 | 评分 | 优先级 | 状态 | 去向 |
|---|---|---|---|---|---|---|---|---|
| F-43 | 入口 | master 集成验证 e2e 演练在目标机 fail：「演练步失败：entry-contract」，e2e 证据指纹 aa43946 ≠ 同轮 unit/systest 的 89837259 | 集成收口报告 20261113-231612 §九；目标机 master worktree 与并行 admit 会话共享，ff 干扰特征吻合 | master 集成验证的 e2e 门面不可判（演练树漂移），T2 结论依赖人工分辨 | 55 [4,3,1,3,4] | P1 | 待修 | `isolate-t2-master-worktree`（拟立；方向：T2 目标机 worktree 按 admit 轮次隔离，或会话互斥） |
| F-44 | skill | T2 证据提交（985ec3d8）在关闭 F-27 时把关闭行留在开放表，编号重复致 master unit `test_repo_ledger_passes` 红（416/417）；T2 证据入库前未复跑门禁 | `dev-notes/issues.md:16`（已关闭行仍在开放表）+ 本轮 T2 实测 unit fail（收口报告 20261113-233740 §九） | master 集成面在证据提交后变红，T2 结论与入库树不同步；本轮已更正（F-27 行移出开放表） | 65 [5,3,1,2,2] | P1 | 待修 | `converge-t2-evidence-recheck`（拟立；T2 证据提交前复跑门禁，台账关闭动作与证据提交同刻校验） |
| F-45 | 规范 | 2026.11.13-closeout-chain-gaps `test-plan.md` 散文表把 systest 写「否」，与同文件 `test-stances` 表态段 `needed` 双语义冲突（表态段为准、证据已 pass） | `dev-notes/feature/2026.11.13-closeout-chain-gaps/test-plan.md:25`（散文表）vs `:14-16`（表态段） | 读者按散文表会误判 systest 豁免；文档口径失真 | 40 [2,3,1,1,3] | P2 | 待修 | `align-closeout-testplan-prose`（拟立） |
| F-46 | 入口 | e2e 演练的 entry-contract 步继承调用方显式 `EV_ROOT`/`EV_LATEST`，用例按默认落点断言 → T2「一轮一目录」约束下 e2e 必 fail；单跑 contract（无 EV_ROOT）200/200 pass | T2 实测：e2e fail「演练步失败：entry-contract」（收口报告 20261113-233740）；`deploy/deploy.sh:1272` 未隔离环境值；standalone contract 200/200 | T2 的 e2e 结论在显式 EV_ROOT 下不可得，需人工分辨环境泄漏与真实回归 | 58 [4,4,1,2,2] | P1 | 待修 | `isolate-contract-ev-root`（拟立；contract 步前清 EV_ROOT/EV_LATEST） |
| F-28 | 环境 | 盘面源不可得时空集被当作真实空集（fail-open） | inventory `sessions=[]` 且 `session_source=api+cli-failed`；`worktree_classify.py:227` 仍判 cleanup；gate 则拒绝 | 若绕过 G1（本轮即如此），可能误清理活跃 / 当前会话工作树 | 69 [4,1,5,4,4] | P0 | 待修 | `fail-closed-degraded-source`（拟立） |
| F-30 | skill | 准入豁免无独立通道与人工确认：计划 `not_needed` 在合并门禁生效，但 master 集成验证不读该表态、仍三层全跑；缺「T1 人确认 → 记录 → T2 复用」机制 | `skills/and-feature-admit/references/integration-standards.md:23`（计划唯一通道）、`:142`（三层全跑）；`skills/_shared/worktree_merge_check.py:1462`（not_needed→skipped）；`dev-notes/governance/20261111-171845/report.md:27`（T1 systest skipped）vs `:75`（T2 systest 27/28 fail） | 同一轮两套豁免语义；计划被迫承担「欠账」；准入无人工确认点；T1/T2 结论可相反 | 69 [4,4,1,5,3] | P0 | 待修 | `admit-waiver-confirmation`（拟立） |
| F-02 | 入口 | 入口迭代解析仍以页脚 `**分支**` 为匹配键，声明制未落到执行面 | `deploy/deploy.sh:284` | 声明制与执行面不一致；根因：入口只有 `--branch`、缺迭代入参，声明制未落到落盘面（改分支名属临时对齐） | 55 [4,2,1,3,4] | P1 | 待修 | `align-entry-iteration-parse`（拟立） |
| F-26 | 环境 | 无行尾策略：`core.autocrlf=true` 且无 `.gitattributes`，Windows 工作区常驻 CRLF 脏 | 12 个 `.dsh/skills` 文件 `git status` 为 M，而 `git diff --ignore-cr-at-eol` 为空 | master 被判「脏 → solidify」，准入反复做前置归一；易误判他人在途 | 61 [3,4,1,3,5] | P1 | 待修 | `add-eol-policy`（拟立） |
| F-31 | 入口 | 准入在 master worktree 以 `--ref` 评估分支时，迭代解析 / 计划读取 / 证据扫描仍绑定工作区：master 无分支迭代与证据 → 计划视为缺失（全层 needed）、证据全 missing | 实测 `--dir <master> --branch feature/fix-residue-and-merge-form --iteration … --ref …` → `docs_triad=ok`、`plan_source=null`、reasons「测试计划缺失」、`per_layer` 全 missing；`skills/_shared/worktree_merge_check.py:460`（resolve_iteration 目录遍历）、`:530`（plan_text_of 直读文件）、`:950`（证据 glob） | 按「dir=master + ref」跑门禁，任何未合并分支都判无计划 / 无证据；实际准入报告改用 feature worktree 回避，但 `integration-standards` 未写死该口径 | 55 [4,2,1,3,4] | P1 | 待修 | `align-admit-ref-reads`（拟立） |
| F-33 | 入口 | 契约测试 ns 泄漏：`andops-contract-*` 系列测试轮结束不回收（cleanup 只回收本轮 `BRANCH` / `ITER_BRANCH` 派生 ns），历史累积 30 个、最老 3 天 | `dev-notes/feature/2026.11.12-fix-recycle-snapshot/test-reports/qualify-report.md:53`；入口清理段只覆盖本轮分支派生 ns | 契约 ns 在目标机持续累积、etcd 对象无上限增长；每轮需人工一次性清（本轮已清零一次） | 56 [3,5,1,1,3] | P1 | 待修 | `prune-contract-ns`（拟立） |
| F-36 | 回收 | `recycle` 目标 ns 含 Running pod 时，候选镜像的引用快照排除目标 ns 自撑，集群共享基础镜像（仅被该 ns Job 模板引用的 runner 镜像）被判「无引用」删除 | 2026-11-12 admit T2 实测：契约场景回收含 Running unit-cli Job 的 ns 后 registry `andops/runner-node:26` tags=null（`check --json` fail「本地 registry 缺 runner 镜像」），经节点 containerd 缓存同 digest 回灌恢复；干净状态下 entry-contract 155/155 | 误用场景（对未终态 ns recycle）会静默删除集群共享供给镜像，后续全部测试拉取失败；标准流程（终态后回收、候选空集免采）不受影响 | 60 [4,1,5,1,3] | P1 | 待修 | `guard-shared-runner-images`（拟立；候选判据增「集群共享镜像保留集」或对 Running 态 ns 拒收回） |
| F-06 | skill | 验证报告体例脱模板：缺 `consistency-report.md`、两个 `## 5.`、缺「可复核 CRITICAL 数」与 `profile` | 验证报告 vs `templates/qualify-report.md` vs `verify-standards.md:141-145` | 记录不可机械核对、结论字段缺失 | 28 [2,1,0,1,4] | P2 | 待修 | `conform-qualify-report`（拟立） |
| F-07 | skill | qualify 模板缺「内容面审计」节，而 SKILL 要求写入；closeout 4.3 记 `[x]` 但模板未改 | `and-feature-qualify/SKILL.md:61` vs 模板（最后修改 2026-11-08） | skill 契约与模板不一致 | 25 [2,1,0,0,4] | P2 | 待修 | `complete-content-face-section`（拟立） |
| F-08 | skill | closeout 5.2 未闭环，且报告与任务口径不同（「需目标机」vs「本地一次」） | `closeout-chain-gaps/tasks.md` 5.2 vs 验证报告 §2 | change 差一条未交付 | 30 [2,1,0,1,5] | P2 | 已派发(closeout-chain-gaps) | `closeout-chain-gaps` 补 5.2 |
| F-09 | skill | 推送记录含混：`origin/feature/add-dsh-target` 已 = `f973215`，验证报告 §7 无结论 | `git branch -vv`；验证报告 §7 | 无法从记录判定真实状态 | 27 [2,1,0,0,5] | P2 | 已派发(closeout-chain-gaps) | `closeout-chain-gaps`（记录修） |
| F-10 | 规范 | `dev-notes/README.md` 总账过期（仍称 `**分支**` 为迭代身份唯一权威） | `dev-notes/README.md` §二 与 `norms/AGENTS-docs.md:138` 冲突 | 总账与规范不一致 | 28 [2,1,0,1,4] | P2 | 待修 | `refresh-dev-notes-ledger`（拟立） |
| F-12 | 环境 | 跨缝执行手拼 `ssh` 引号脆弱（`find`/`for` 被上层 shell 先解析） | 上一轮会话 23:19 实测 `syntax error near unexpected token` | 长链执行反复返工 | 19 [1,1,0,0,4] | P2 | 暂缓 | 复议触发点：跨缝执行通道技术方案立项时 |
| F-13 | 环境 | 换测试机时「分支可达目标机」「目标机可跑入口」两条隐含前提未登记 | `.opencode/machines/active` → `machines/<名>.env`；`verify-standards.md §五` | 首次换机即可能踩空（取不到分支 / 无 kubectl） | 26 [2,1,0,1,3] | P2 | 暂缓 | 复议触发点：更换测试机（改 `machines/active`）时 |
| F-14 | skill | 内容面路由缺 `and-implementation-audit` / `and-upstream-audit`，且未记录是有意排除还是漏接 | `and-feature-qualify/SKILL.md:61`、`and-feature-admit/SKILL.md:56` 仅含 article/norm/design；`norms/AGENTS-docs.md:138` 取值闭集无对应面 | 「不够智能」仅闭环一半：实现/上游两类内容仍无审计编排 | 43 [3,2,0,3,3] | P2 | 待修 | `complete-content-face-routing`（拟立） |
| F-16 | 规范 | 「本地跑测试是否合规」的论证未留痕（原论据「本地只有 agent 运行时」已从规范消失） | `norms/` 检索该论据 0 命中；结论由 `carrier: local` 正名隐含给出 | 后人无法复述该结论的依据，改动载体语义时易反复 | 14 [1,0,0,0,4] | P2 | 暂缓 | 复议触发点：下次改动 `carrier` 语义时 |
| F-37 | 规范 | `AGENTS-priority.md` §七纪律四「无机械校验阶段」与 §十「机械一致性由 checker 断言」存在字面张力（登记时点无即时校验 vs 收口套件有断言，两种读法并存） | `norms/AGENTS-priority.md:110` vs `:133`；本轮 admit 内容面审计（and-norm-audit ⑤ 维度语义·存疑） | 读者对「登记动作的复核义务边界」产生两种读法；纪律四的适用时点依赖延伸解释 | 30 [2,1,1,1,3] | P2 | 暂缓 | 复议触发点：下次修订 `AGENTS-priority.md`（记法 / checker 语义调整）时复评裁决 |
| F-38 | 回收 | 本轮目标机工作树带未跟踪证据，`worktree remove` 被拒且 admit 无合法清理通道（F-24 复发）：证据目录在目标机 HEAD 之后生成，`--force` 与非 git 文件清理均被红线禁止 | `dev-notes/governance/20261113-145709/report.md`「合并后回收」；`git worktree remove ~/.andops/worktrees/andops/feature/define-andops-2x` 退出 128（modified or untracked files）；F-24 关闭依据假定「本轮对象由 admit 生命终点回收」；集成收口报告 20261114-140507（retire 工作树 `worktree remove` 退出 128 复发） | 每轮准入都可能留下已合并分支的目标机工作树无主残留，须交 discard 兜底；闭环依赖人工 | 72 [5,4,3,2,2] | P0 | 待修 | `converge-unclean-target-worktree-reclaim`（拟立） |
| F-39 | 环境 | 声明面分裂复发（F-18 复发）：`.opencode/andops.yaml` 于 2026-11-13 12:56 再次出现（旧 andops.yaml + 空 machines + skills 镜像），`declaration_root.py` 退出 2 阻断准入，经用户授权删除 | `dev-notes/governance/20261113-145709/report.md`「声明面分裂处置」；`.opencode/andops.yaml` 写于 2026-11-13 12:56；`python .dsh/skills/_shared/declaration_root.py .` exit 2 | 每遇复装 / 追加宿主即 fail-closed，准入必须人工删目录；F-18 修复未覆盖该复现路径 | 64 [5,2,3,2,3] | P1 | 待修 | `harden-declaration-face-uniqueness`（拟立） |
| F-40 | 规范 | define-andops-2x 内容面审计：规范体系 4 项确证不合规（business 层未入根 `AGENTS.md` §二；`AGENTS-skill.md` 死引用已删的 `ops-skills-manual.md`；章号断裂；`and-*` 计数 14≠16，漏 and-feature-assess / and-workitem-ledger） | `dev-notes/governance/20261113-145709/content-face/norm-audit.md`；Q3 与 F-37 同项不重复计；W7 收口已修 Q2/Q4/Q5（skill 级计数/清单已删、Q2/Q4 已修）；Q1 待 W4，F-40 保持待修 | 规范加载语义缺失 / 读者按错指针找不到文件 / 事实计数失真 | 39 [3,2,1,1,2] | P2 | 待修 | `align-norm-tiers`（Q1）；W7 已修 Q2/Q4/Q5 |
| F-41 | 规范 | define-andops-2x 内容面审计（design）：docs 4 项不合规（windows-nginx-frontdoor 环境敏感；technical 未归 `<topic>/`；架构缺「数据」类与枚举归属；文档地图与实况不一致）+ reference 类型落点待人工裁定；2026-11-15 复核追加：`docs/README` charter 仍写“2.x 重写待做（P6）”、getting-started 1.x，而 charter 已是 2.0；charter 快照截至 2026-10-11，未含 W6/W7 | `dev-notes/governance/20261113-145709/content-face/design-audit.md`；`docs/README.md:13`、`:18`、`:40-41`；`docs/charter.md:99`、`:157` | 文档体系与规范声明不符，审计不可机械通过 | 34 [3,1,1,1,2] | P2 | 待修 | `converge-2x-docs-audit-findings`（拟立） |
| F-42 | skill | 准出侧内容面 `design-audit.md` 将「docs 为参照系」判 N/A 并误用 F-14 先例（F-14 实为内容面路由缺两审计）；准入侧复核为「适用·不通过」 | `dev-notes/governance/20261113-145709/content-face/design-audit.md` F-6；迭代侧 `dev-notes/feature/2026.11.13-define-andops-2x/test-reports/design-audit.md` | 内容面结论可被误判为豁免，审计义务实际落空 | 36 [3,1,1,1,3] | P2 | 待修 | `converge-content-face-design-routing`（拟立） |
| F-47 | 规范 | W4 `align-norm-tiers` 仍按 W7 之前写：Q2/Q4 由 W4 修、`and-*` 计数 16→17；W7 已删 skill 级计数/清单并修 Q2/Q4，W4 若按原计划会重复或回退 W7 | W4 `proposal.md:33`、`tasks.md:34`；W7 归档；`norms/AGENTS-skill.md:69-90` | W4 计划与当前 master 不一致；apply 前需 update-change | 46 [3,1,3,1,4] | P2 | 待修 | `align-norm-tiers` update-change |
| F-48 | 规范 | W4/W5 的 `norms/` 根语义矛盾：写“目标项目禁止建 `norms/` 根目录、team 在 `norms/team/`”，但 `norms/team/` 必然要求 `norms/` 目录存在；checker 会把合法目录判失败 | W4 `tasks.md:21`；W5 `design.md:41`、`:90`；目标 myagent `norms/business` | 目标项目 checker 误报 / 迁移受阻 | 49 [3,4,1,1,2] | P2 | 待修 | W4/W5 update-change |
| F-49 | 规范 | `deployBusinessNorms` 无条件写 `.andops-norms.json`，W4 未定义生成物忽略；master worktree 已出现未跟踪 `norms/business/.andops-norms.json`，目标 myagent 已提交 | `cli/src/opencode.ts:1083`、`:1115`；master `git status` 的 `?? norms/business/.andops-norms.json`；myagent `git ls-files` | 生成物每轮 dirty / 入库 | 49 [3,4,1,1,2] | P2 | 待修 | W4 补规则 + 目标治理 |
| F-50 | skill | qualify 目标机原始执行留档（runs/ junit/rc/summary）无回传入库义务，目标机为唯一副本；本轮回收前经 admit 回传清偿 | `dev-notes/feature/2026.11.15-unify-lifecycle-object-list/test-reports/runs/`（3 个 run 目录未跟踪、仅存目标机 worktree）；scp 回传 + 本轮 T1 入库；`norms/AGENTS-test.md` §3.2 | 原始 junit/rc 是 summary 的派生源，目标机回收即丢失，证据链降级为只信 summary | 71 [3,5,4,2,3] | P1 | 待修 | `require-qualify-runs-rebate`（拟立；qualify 收证后原始件回传入库） |
| F-51 | 回收 | C 表 blocked 行的终态流转无 owner / 触发器 / 记账落点：admit 记 blocked 即达合法终态（契约 §六.2），但 blocked → reclaimed/deleted 的后续无人推进（如人完成 archive-session 后删本地 worktree/分支）；discard 兜底发现面只读 tidy 治理报告、不含历史 C 表 blocked 行；C 表随归档冻结为快照 [禁止] 回改 | `dev-notes/governance/20261115-161524/report.md` C 表 local-worktree / local-feature-branch 两行 blocked-human；`skills/_shared/references/lifecycle-object-contract.md` §六.2；`skills/and-feature-discard/SKILL.md`（候选来源 = tidy 报告） | blocked 型残留跨轮累积、靠 tidy 无主扫描滞后兜底（F-38 先例重演路径）；「每条对象有主回收与兜底、两者都不得为空」的承诺对 blocked 行落空 | 70 [3,5,3,3,3] | P1 | 待修 | `close-blocked-row-loop`（拟立；tidy audit 纳入历史 C 表 blocked 行为兜底输入 + discard 兜底侧记终态；与 F-38 执行通道互补） |

## 已关闭（索引）

| 编号 | 一句话 | 关闭依据（change / commit） | 关闭日 |
|---|---|---|---|
| F-01 | `test --collect` 只搬文件不派生 `summary.json`，异步证据不可被 G3 寻址 | close-async-evidence | 2026-11-12 |
| F-03 | e2e 演练 `up --env ${envname}` 未传 `--env` 时变空值 | close-async-evidence | 2026-11-12 |
| F-05 | 准入链被绕过：master 已 fast-forward、门禁 `carried []` 空跑 | enforce-admit-merge-form | 2026-11-12 |
| F-11 | 问题无记录落点 | record-known-issues（change 已归档） | 2026-11-11 |
| F-17 | `and init` 的 `--target` 缺省恒为 `opencode`，不探测本机宿主、也不强制显式 | migrate-self-host-face-to-dsh（change 已归档） | 2026-11-11 |
| F-18 | 已装一个宿主后再 `init` 另一宿主会产出双声明面，触发 `declaration_root` 的「声明面分裂」fail-closed | migrate-self-host-face-to-dsh（change 已归档） | 2026-11-11 |
| F-19 | 迁面后 `registry-ui-surface.test.sh` 仍硬编码 `.opencode/machines`，systest 1/28 失败 | fix-declaration-residue | 2026-11-12 |
| F-20 | `wait --job` 对 async Job 的 rc 误报：Job 内 `runner rc=1`，wait 返回 `rc=0` | close-async-evidence | 2026-11-12 |
| F-15 | 已合并存量远端分支无批量回收路径（113 条只增不减） | close-reclaim-chain（乙档批量兜底 + P4 归零 113→0，逐条 SHA 入治理报告 20261112-142700） | 2026-11-12 |
| F-21 | 入口 `recycle` 七类快照采集失败即全停，ns / 镜像 tag 无法回收 | close-reclaim-chain（判据解耦：空候选免采 / 逐类记因 / ns 删除与镜像判据解耦；P4 实测 ns 37→0） | 2026-11-12 |
| F-23 | 归档就绪的 complete change 无入口回收入 `archive/` | close-reclaim-chain（4.4）+ 本轮 admit 归档 close-reclaim-chain / declare-priority-rules，并补归档滞留的 iteration-as-declared-unit / add-dsh-target（归档债归零） | 2026-11-12 |
| F-24 | 目标机历史工作树带生成证据，`worktree remove` 被拒且无授权清理通道 | close-reclaim-chain（「可由 git 还原」判据落地 3.6 + 本地 4→0；目标机历史存量工作树仍在，交 discard 乙档批量；本轮对象由 admit 生命终点回收） | 2026-11-12 |
| F-29 | 测试 Job 无 TTL / 收证后不清理，Completed pod 与 Job 永久累积 | close-reclaim-chain（`ttlSecondsAfterFinished` + 收证即删 + `sweep_orphans` 对象侧对账；P4 实测 Job 67→1） | 2026-11-12 |
| F-35 | 台账既有开放行未回填分数 [标签] 记法 | 本轮台账全表回填（declare-priority-rules 校准锚 §D9 转录 + F-33..F-36 首评） | 2026-11-12 |
| F-34 | `AGENTS-priority.md` §六 `P0 + 已派发` 组合合法性待裁决，checker 断言无法落地 | wire-priority-contract-consumers（判据 §六落 F-34 裁决：`P0 + 已派发` 合法 / `P0 + 暂缓` 非法；checker 断言落地，单测 10/10，本轮 admit 合并 c8fdeaef） | 2026-11-13 |
| F-27 | master 集成证据不闭合（排除面 + 一轮一目录） | fix-integration-evidence-integrity（排除面扩 docs/articles，ce82e525）+ fix-ev-root-clobber-in-verb-test（verb_test 裸 local 显式继承，8a83d0bc）；T2 实证四层证据单目录落点（收口报告 20261113-231612） | 2026-11-13 |
| F-25 | 迁移残留清零：未跟踪 `.opencode/` 已删、`101/115.env` 与 `deploy/project.yaml` 注释已改指 `.dsh`、`exec-env.local.env` 在位 | 注释改指随 define-andops-2x 合并；残留目录经用户授权于 2026-11-13 admit 删除（证据见 `dev-notes/governance/20261113-145709/report.md`） | 2026-11-13 |
| F-22 | dsh 状态读取面已交付：项目 / 会话 / 归档 / 闲置 / 工作树接入既有源链；会话删除按能力登记 `N/A` 引导人工 | add-dsh-state-reader（归档 2026-11-14-add-dsh-state-reader，merge a0221c61；R-1..R-9 全绿，集成收口报告 20261114-140507） | 2026-11-14 |
| F-04 | 根 `dev-notes/test-reports/` 回落收容退役：证据落点收敛两类、门禁单路径寻址、入口缺迭代目录拒跑 | retire-fallback-evidence-face（归档 2026-11-14-retire-fallback-evidence-face，merge 332d06a0；收口报告 20261114-140507） | 2026-11-14 |
| F-32 | 运行日志退出证据留档闭集：runs 归档不含 `*.log`，闭集 = junit / rc / suites.rc / summary | retire-fallback-evidence-face（(11-g) 契约断言与迁移守恒通过；归档 2026-11-14-retire-fallback-evidence-face，merge 332d06a0） | 2026-11-14 |

**最后更新**：2026-11-15
**版本**：2.3
