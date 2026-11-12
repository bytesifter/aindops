# AndOps 路线图

## 一、定位

AndOps（AI 原生产研工具）以可复用能力（规范 + skill + 工具）承载团队「AI 原生研发、交付与运维全链路」。本文件是 **AndOps 项目愿景（路线图）**，回答三个问题：**AndOps 要变成什么、现在走到哪了、还差什么**。

规则正文在各 `norms/AGENTS-*.md` 与 `skills/*/SKILL.md`；本文件只作**参照系与现状**，不承载规则，指向权威源。系统「长什么样」见 `./architecture/business.md`。

## 二、两张地图

- **产品路线图（项目级，本文件）**：AndOps 这个工具 / 系统要变成什么。
- **方法论愿景（团队级，本文件 §三 的环路模型）**：团队怎么用 AI 原生方式完成任何项目的研发、交付与运维。

两张地图分开演进；各项目引用本路线图与环路模型作参照系，但不改写。

## 三、参照系：AI 原生全流程环路

### 3.1 环路骨架

```text
                 用户（需求方）守入口：原始需求绝不交出
                      |
  [阶段·顶层规划]    需求(产品) --> 方案(全局：愿景/架构/技术方案)
                      |
  [阶段·迭代规划]    需求(迭代) --> 方案(迭代：迭代需求/技术方案/测试计划)
                      |             |-- 方案互锁 · 验收标准
                      |
  [阶段·迭代实现]    实现 ---------> 验证
                      |               |-- 自动层：单元(本地)/系统内/端到端自动化
                      |               +-- 人工层：端到端人工(UI/探索性)
                      |
  [阶段·运维与运营]  交付 --> 部署 --> 运维
                      |
          +-----------+---- 回边·反馈（证据回流到规划）
          v
      回边·演进（沉淀为下一轮规划输入）----> 回到 需求/愿景

   贯穿全环：证据（每个环节的产出都要可审）
   出口：团队（交付方）守验收/审计 + 最终拍板
```

- **阶段（流程·粗，4）**：顶层规划 / 迭代规划 / 迭代实现 / 运维与运营。
- **环节（流程·细，7）**：需求 / 方案 / 实现 / 验证 / 交付 / 部署 / 运维。
- **回边（2）**：反馈 / 演进——闭合环路的**机制**，不与执行环节平级。
- **人工测试**：验证环节的**子层**（非独立环节），长期保留。

### 3.2 核心命题

1. **实现廉价化，证据即重心**：写代码被 AI 廉价化后，交付重心从「实现」转向「证据」——每个环节的产出都要有可审的证据。
2. **方案互锁**：实现方案与测试方案在方案环节互锁，验证标准先于实现。
3. **验证分层**：本地开发（开发 + 单测）/ 系统内测试（自动化接口）/ 端到端测试（自动化 + 手动）。
4. **纪律**：先手动跑通再自动化；环境是壳、自动化是灵魂。

## 四、人机分工与演进方向

同一环节、不同成熟度：

| 环节 | 当下（人驱动 AI） | 目标（AI 驱动） |
|------|-------------------|-----------------|
| 需求 | 人（原始需求红线） | 人（红线，不变） |
| 方案 | 人 + AI（AI 辅助，人拍板） | 人拍板 + AI 起草 / 论证 |
| 实现 | AI 执行，人监督（L2-L3） | AI 运行域内自主（L4 窄切片） |
| 验证 | 自动测试（AI）+ 人工测试（人） | 自动面扩大；人工面收窄 |
| 交付 | AI | AI |
| 部署 | AI | AI |
| 运维 | AI + 人（事故决策） | AI 自主 + 人只做出口审计 |
| 验收 | 人拍板（证据层 AI 可查） | 人只拍「价值层」 |

**两条边界（不随成熟度让渡）：**

- **入口——价值抉择**：为什么做、方向对不对、值不值投入，由人拍板；原始需求绝不交给 AI。
- **出口——证据与审计**：审计是最后一道必须通过的检查关卡，也是最晚 AI 化的一环；先建证据闸门，再放执行自动化。

**三个分工概念**：**技能**（可承载的工程能力颗粒，一个环节可含多个技能）· **承载者**（承载技能者：人负责深度理解 / 判断 / 设计 / 监督，AI 负责执行 / 验证 / 报告）· **深度**（同一技能可浅可深：浅 = 执行既定步骤，深 = 判断 / 设计 / 临场应变）。

**三个结构概念**（借自动驾驶分级，只借概念）：**运行域**（AI 可靠承载的范围，出域交接给人）· **后备**（人处于可接管状态）· **交接**（环节 / 技能切换显式进行，交接点带证据）。

**演进方向**：当下 = 人驱动 AI（AI 辅助执行，人发起、引导、判断）；长期 = AI 驱动（按事件 / 时间自动推进的平台）。演进只发生在**人机分工档位**上，环路骨架不变；无论到哪一步，人始终**在环上守两端**（入口需求 / 出口验收）。

## 五、环节语义（固化）

为避免「交付 / 部署 / 发布」混称，此处固化含义与现状：

| 环节 | 含义（固化） | 状态 |
|------|--------------|------|
| 需求 | 原始需求归用户，绝不交出 | 已建（迭代目录 `requirements.md`，结构权威 = `skills/_shared/templates/dev-notes/`） |
| 方案 | 迭代 / 全局技术方案 | 已建（迭代 `design.md` 与 `docs/technical/`；结构权威同上） |
| 实现 | 写代码 | 已建 |
| 验证 | 自动化 + 人工测试 | 已建 |
| 交付 | **制品**（构建 / 镜像） | 已建（入口 `build`） |
| 部署 | **开发 / 测试机**部署 | 已建（生产部署未建） |
| 运维 | 生产运维 / 运营 | 未建 |
| （收口） | 验证 → 交付之间的**集成机制**（合主干 + 归档） | 已建（`and-feature-admit` 等） |

注：现「7 环节」词汇不含**收口**，但它是团队最重机制，位置在**验证与交付之间**；本文件显式补记，避免语义漂移。

## 六、能力现状（与实现对齐）

> 只记**真实现状**；未核实项标「未验证」。口径截至 2026-10-11。系统实现见 `./architecture/business.md`。

**已建（规范 + 执行 + 证据闭环）**

- **实现环节**：`norms/AGENTS-code.md` + `/opsx-apply`。
- **验证环节**：`norms/AGENTS-test.md` + `and-feature-qualify`（报告）+ `and-feature-admit` G3 门禁 + master 三层集成验证。
- **收口 / 看管 / 受控废弃**：`and-feature-qualify` / `and-feature-admit` / `and-env-tidy` / `and-feature-discard`。
- **部署（开发 / 测试机）**：`norms/AGENTS-deploy.md`（git 归 skill / runtime 归入口 · 分支派生 · 工作面落点 · `ns` 归一 · 外部入口 host · 就绪三态）。
- **项目就绪与配置自理**：`and-env-ready`（五面**只读**诊断 + 配置修复 + 整备）。
- **机器域**：`and-machine-manage`（供给 / 修复 / 观测 / 执行；**仅 andops**）。
- **审计 / 校验族（5）**：`and-norm-audit` / `and-implementation-audit` / `and-design-audit` / `and-upstream-audit` / `and-article-validate`（只读报告，不自动修）。
- **自举安装器**：`@andops/cli`（`and init` / `and update`）→ 部署到项目 `<宿主装配面>/`（行为契约见 `cli/README.md`）。
- **环境生命周期（派生 ns 回收 + 无主残留）**：`and-feature-admit` 合并时主回收 + `and-env-tidy` 审计兜底 + **集群侧残留对账**（`and-env-tidy` 只读识别 → `and-feature-discard` 受控回收）。

**半建**

- **需求环节**：迭代 `requirements.md` 有结构权威与门禁，缺生产者 skill（AI 直接依据模板产出）。
- **方案环节**：迭代 `design.md` 有结构权威与门禁，缺生产者 skill（同上）。

**未建**

- **发布能力**：`and-version-release` 为**占位桩**（未实现）。
- **生产部署**：审批 / 回滚 / 生产密钥 / 高可用。
- **生产运维 / 运营**：监控 / 事故 / 运营。

**整体档位（未验证）**：据团队实践观察，端到端软件任务多处于「人监督的辅助 / 条件自动化」（L2-L3），接近 L4 的仅定义清晰的窄切片；该判断为团队自评，未做外部基准。

## 七、未完成清单

> 与 `norms/AGENTS-project.md` §6.3「change 开工前上游确认」呼应：以下为**已识别、待排期**的方向，不是本次承诺。

1. **需求环节**：生产者规范 + skill。
2. **方案环节**：生产者 skill（在迭代 `design.md` 之上编排方案产出）。
3. **发布能力**：`and-version-release` 实现（版本 / tag / 发布流水线）。
4. **生产部署**：审批 / 回滚 / 生产密钥 / 高可用。
5. **运维 + 运营**：监控 / 事故 / 运营。

**不属于本路线图**：具体项目功能设计、技术选型、产品路线图——归各项目自身。

### 7.1 已知问题（状态快照）

> 本表是**状态快照**（最后更新 2026-11-11）：判定与关闭以「去向」列为准，本表**不参与任何门禁与验收**；表内含「发现即登记」落地之前的存量回填，编号连续、不复用。
> 状态取值闭集：`待修` / `已派发(<change>)` / `暂缓` / `已关闭(<change 或 commit>)`；`暂缓` 行的「去向」列 [必须] 写可判定的复议触发点。
> 编号 `F-xx` 为稳定引用键（不复用、不重排），报告与 change 提问题时一律引此编号；本表 [禁止] 复制任务正文与修复方案。

| 编号 | 问题 | 证据（短指针） | 影响 | 状态 | 去向 |
|---|---|---|---|---|---|
| F-01 | `test --collect` 只搬文件不派生 `summary.json`，异步证据不可被 G3 寻址 | `deploy/deploy.sh:795-839` vs `:383` | 异步链路不可用于准出，只能回退同步 | 已关闭(close-async-evidence) | `close-async-evidence` |
| F-02 | 入口迭代解析仍以页脚 `**分支**` 为匹配键，声明制未落到执行面 | `deploy/deploy.sh:284` | 声明制与执行面不一致；根因：入口只有 `--branch`、缺迭代入参，声明制未落到落盘面（改分支名属临时对齐） | 待修 | `align-entry-iteration-parse`（拟立） |
| F-03 | e2e 演练 `up --env ${envname}` 未传 `--env` 时变空值 | `deploy/deploy.sh:958` | e2e 演练必失败（实测 11.1s 失败） | 已关闭(close-async-evidence) | `close-async-evidence` |
| F-04 | 根 `dev-notes/test-reports/` 回落收容与「不开常设收容目录」冲突；三处模板仍指旧路径 | `norms/AGENTS-docs.md:137/143/149`；`skills/_shared/templates/{qualify-report,test-report,integration-report}.md` | 允许「无主证据」进门禁扫描面 | 暂缓 | 复议触发点：证据归属模型（缺迭代目录时行为）定稿后复评 |
| F-05 | 准入链被绕过：master 已 fast-forward、门禁 `carried []` 空跑 | `git reflog master`；本轮回跑 `iteration_binding.status=ok` | 无合并提交、无归档、无收口报告 | 已关闭(enforce-admit-merge-form) | `enforce-admit-merge-form` |
| F-06 | 验证报告体例脱模板：缺 `consistency-report.md`、两个 `## 5.`、缺「可复核 CRITICAL 数」与 `profile` | 验证报告 vs `templates/qualify-report.md` vs `verify-standards.md:141-145` | 记录不可机械核对、结论字段缺失 | 待修 | `conform-qualify-report`（拟立） |
| F-07 | qualify 模板缺「内容面审计」节，而 SKILL 要求写入；closeout 4.3 记 `[x]` 但模板未改 | `and-feature-qualify/SKILL.md:61` vs 模板（最后修改 2026-11-08） | skill 契约与模板不一致 | 待修 | `complete-content-face-section`（拟立） |
| F-08 | closeout 5.2 未闭环，且报告与任务口径不同（「需目标机」vs「本地一次」） | `closeout-chain-gaps/tasks.md` 5.2 vs 验证报告 §2 | change 差一条未交付 | 已派发(closeout-chain-gaps) | `closeout-chain-gaps` 补 5.2 |
| F-09 | 推送记录含混：`origin/feature/add-dsh-target` 已 = `f973215`，验证报告 §7 无结论 | `git branch -vv`；验证报告 §7 | 无法从记录判定真实状态 | 已派发(closeout-chain-gaps) | `closeout-chain-gaps`（记录修） |
| F-10 | `dev-notes/README.md` 总账过期（仍称 `**分支**` 为迭代身份唯一权威） | `dev-notes/README.md` §二 与 `norms/AGENTS-docs.md:138` 冲突 | 总账与规范不一致 | 待修 | `refresh-dev-notes-ledger`（拟立） |
| F-11 | 问题无记录落点 | 本 change 即其修复载体 | 待修缺陷无归属、无关闭判据 | 已关闭(record-known-issues) | 本 change（`record-known-issues`） |
| F-12 | 跨缝执行手拼 `ssh` 引号脆弱（`find`/`for` 被上层 shell 先解析） | 上一轮会话 23:19 实测 `syntax error near unexpected token` | 长链执行反复返工 | 暂缓 | 复议触发点：跨缝执行通道技术方案立项时 |
| F-13 | 换测试机时「分支可达目标机」「目标机可跑入口」两条隐含前提未登记 | `.opencode/machines/active` → `machines/<名>.env`；`verify-standards.md §五` | 首次换机即可能踩空（取不到分支 / 无 kubectl） | 暂缓 | 复议触发点：更换测试机（改 `machines/active`）时 |
| F-14 | 内容面路由缺 `and-implementation-audit` / `and-upstream-audit`，且未记录是有意排除还是漏接 | `and-feature-qualify/SKILL.md:61`、`and-feature-admit/SKILL.md:56` 仅含 article/norm/design；`norms/AGENTS-docs.md:138` 取值闭集无对应面 | 「不够智能」仅闭环一半：实现/上游两类内容仍无审计编排 | 待修 | `complete-content-face-routing`（拟立） |
| F-15 | 已合并的存量远端分支无 skill 承接批量回收（`origin/feature/*` 113 条） | `git branch -r` 实测 113（2026-11-11，全部已合并）；admit 只删本次、discard [§五] 禁已合并 git 载体、env-tidy 不定义远端——admit 指向 discard 的指针互踢；fast-forward 合并（F-05）使分支不成为 admit 对象，远端永不进入「删除本次」 | 分支只增不减，远端仓库持续膨胀；存量无回收路径 | 待修 | `reclaim-merged-branches`（拟立） |
| F-16 | 「本地跑测试是否合规」的论证未留痕（原论据「本地只有 agent 运行时」已从规范消失） | `norms/` 检索该论据 0 命中；结论由 `carrier: local` 正名隐含给出 | 后人无法复述该结论的依据，改动载体语义时易反复 | 暂缓 | 复议触发点：下次改动 `carrier` 语义时 |
| F-17 | `and init` 的 `--target` 缺省恒为 `opencode`，不探测本机宿主、也不强制显式 | `cli/src/args.ts:88`（缺省 `target: "opencode"`）；实测 2026-11-11 在 dsh-plugins 未传 `--target` 即装出整套 opencode 面（本机并无 opencode） | 新项目易装错宿主，装出「用不了」的面 | 已关闭(migrate-self-host-face-to-dsh) | `migrate-self-host-face-to-dsh` |
| F-18 | 已装一个宿主后再 `init` 另一宿主会产出双声明面，触发 `declaration_root` 的「声明面分裂」fail-closed | `cli/src/commands.ts:338` 对「已安装」只 warn 后继续；`cli/src/opencode.ts:62` 声明面路径 = `<hostDir>/andops.yaml`；`declaration_root.py` split 分支 | 项目进入不可用态，且需手工删面才能恢复 | 已关闭(migrate-self-host-face-to-dsh) | `migrate-self-host-face-to-dsh` |
| F-19 | 迁面后 `registry-ui-surface.test.sh` 仍硬编码 `.opencode/machines`，systest 1/28 失败 | `skills/and-machine-manage/tests/registry-ui-surface.test.sh:26`（`MACHINES_DIR=.../.opencode/machines`）；同类残留另见 `read-face-contract.test.sh:29` / `check-host-baseline.test.sh:39` / `check-ingress-probe.test.sh:40` | 集成验证 systest 失败（本轮回传证据）；迁移面未收干净 | 已关闭(fix-declaration-residue) | `fix-declaration-residue` |
| F-20 | `wait --job` 对 async Job 的 rc 误报：Job 内 `runner rc=1`，wait 返回 `rc=0` | 本轮 async systest 作业目录 `~/.andops/tmp/andops/andops-master/andops-systest-andops-b9469192/rc.txt` = `runner rc=1`，而 `wait --timeout 900 --json` 输出 `{"phase":"complete","rc":0}` | 异步路径会静默放行失败；消费方只信 wait 则门禁失真 | 已关闭(close-async-evidence) | `close-async-evidence` |
| F-21 | 入口 `recycle` 七类负载快照采集失败即全停，ns / 镜像 tag 无法回收 | `deploy/deploy.sh:1135-1142`（任一采集失败 hard_stop）；2026-11-11 discard 轮 21/21 rc=2；admit 轮同报 | 已授权的派生残留只能「记账保留」，清理链断在最后一步 | 待修 | `fix-recycle-snapshot`（拟立） |
| F-22 | dsh 宿主缺操作面：会话清单、本地工作树删除、G1 门禁均依赖 OpenCode 面 | `dev-notes/governance/20261111-213115/report.md`：`session_source=api+cli-failed`、`worktree_source=db-failed`；`worktree_gate.py:86` 无 `session.directory` 即拒；W1/W2 删除 N/A | tidy/admit/discard 在 dsh 上无法按标准闭环；三 skill 实际跳过 G1，退回手工 git 校验 | 待修 | `port-dsh-ops-plane`（拟立） |
| F-23 | 归档就绪的 complete change 无入口回收入 `archive/` | `openspec list`：`iteration-as-declared-unit` / `add-dsh-target` 均 complete；admit 只归档本轮处理对象 | active 列表长期混入完成项，归档债累积 | 待修 | `reclaim-archive-ready-changes`（拟立） |
| F-24 | 目标机历史工作树带生成证据，`worktree remove` 被拒且无授权清理通道 | 2026-11-11 tidy 报告「卡死」12 个；git 拒绝（未 `--force`）；discard 不接已合并载体 | 目标机磁盘 / worktree 注册持续膨胀 | 待修 | `reclaim-dirty-target-worktrees`（拟立） |
| F-25 | 迁移残留未收干净：未跟踪 `.opencode/`、旧路径注释、per-person exec-env 未迁移 | `git ls-files .opencode`=0 但目录仍在（`skills/` 40 文件、node_modules）；`.dsh/machines/101.env:2` / `115.env:2`、`deploy/project.yaml:5` 仍写 `.opencode/machines/active`；`.dsh/exec-env.local.env` 曾缺失（本轮手工复制） | 新读者按注释找错面；R-4「`.opencode` 不存在」判据字面不成立；Windows 本机回退 bash 不可用 | 待修 | `sweep-migration-residue`（拟立） |
| F-26 | 无行尾策略：`core.autocrlf=true` 且无 `.gitattributes`，Windows 工作区常驻 CRLF 脏 | 12 个 `.dsh/skills` 文件 `git status` 为 M，而 `git diff --ignore-cr-at-eol` 为空 | master 被判「脏 → solidify」，准入反复做前置归一；易误判他人在途 | 待修 | `add-eol-policy`（拟立） |
| F-27 | master 集成证据不闭合：证据根按调用时刻取时间戳；T2 改动 `docs/roadmap.md` 后指纹失配 | target `20261111-172951`（unit）与 `.../173225`（systest）分目录；T2 证据指纹 `b9469192…` vs 当前 HEAD `33ef725c…`（`FINGERPRINT_EXCLUDES` 不含 `docs`） | 「一次 admit 一个目录 / 证据与最终树同指纹」不成立，复核需人工拼装 | 待修 | `fix-integration-evidence-integrity`（拟立） |
| F-28 | 盘面源不可得时空集被当作真实空集（fail-open） | inventory `sessions=[]` 且 `session_source=api+cli-failed`；`worktree_classify.py:227` 仍判 cleanup；gate 则拒绝 | 若绕过 G1（本轮即如此），可能误清理活跃 / 当前会话工作树 | 待修 | `fail-closed-degraded-source`（拟立） |
| F-29 | 测试 Job 无 TTL / 收证后不清理，Completed pod 与 Job 永久累积 | `deploy/deploy.sh:625-673` 的 Job 清单无 `ttlSecondsAfterFinished`；`job_run` 只在提交前删同名 Job；`test --collect` 与 `sweep_orphans` 只清 hostPath 域；101 实测 36 Completed / 46 Job / TTL 全空（master ns 6 个） | 每轮测试新增 2–4 个 Completed pod + Job；master ns 无上限累积；节点容器日志与 etcd 对象持续增长 | 待修 | `prune-completed-jobs`（拟立） |
| F-30 | 准入豁免无独立通道与人工确认：计划 `not_needed` 在合并门禁生效，但 master 集成验证不读该表态、仍三层全跑；缺「T1 人确认 → 记录 → T2 复用」机制 | `skills/and-feature-admit/references/integration-standards.md:23`（计划唯一通道）、`:142`（三层全跑）；`skills/_shared/worktree_merge_check.py:1462`（not_needed→skipped）；`dev-notes/governance/20261111-171845/report.md:27`（T1 systest skipped）vs `:75`（T2 systest 27/28 fail） | 同一轮两套豁免语义；计划被迫承担「欠账」；准入无人工确认点；T1/T2 结论可相反 | 待修 | `admit-waiver-confirmation`（拟立） |
| F-31 | 准入在 master worktree 以 `--ref` 评估分支时，迭代解析 / 计划读取 / 证据扫描仍绑定工作区：master 无分支迭代与证据 → 计划视为缺失（全层 needed）、证据全 missing | 实测 `--dir <master> --branch feature/fix-residue-and-merge-form --iteration … --ref …` → `docs_triad=ok`、`plan_source=null`、reasons「测试计划缺失」、`per_layer` 全 missing；`skills/_shared/worktree_merge_check.py:460`（resolve_iteration 目录遍历）、`:530`（plan_text_of 直读文件）、`:950`（证据 glob） | 按「dir=master + ref」跑门禁，任何未合并分支都判无计划 / 无证据；实际准入报告改用 feature worktree 回避，但 `integration-standards` 未写死该口径 | 待修 | `align-admit-ref-reads`（拟立） |

## 八、角色分工

- **用户（需求方）**：需求、验收反馈。
- **团队（交付方）**：方案拍板、证据评审、变更 / 事故决策、验收。
- **AI**：实现（写代码）、测试实现、依据报告修复缺陷、方案辅助、验证执行、报告生成、运维辅助。
- **系统**：自动执行验证、自动生成报告、自动监控、发布流水线。

## 九、范围边界

- **属于**：开发、测试、交付、部署、运维、监控全链路的流程与规范（跨项目通用）。
- **不属于**：具体项目的功能设计、技术选型、产品路线图。

## 十、治理约定

- 本文件由规范体系治理，修订经 change 驱动并版本化，不随意改写。
- 本文件为**上层参照系**（回答「往哪走」），规范为**契约层**（回答「具体怎么做」）；引用而非重写规范内容。
- **系统结构**见 `./architecture/business.md`；**名词定义**见 `../norms/AGENTS-glossary.md`（指针式索引）。
- **闭环红线**：能力以「`AGENTS-*.md` 规范 + `skills/` 执行 + 证据落点」三件闭环为准；对外文章（`articles/`）可引用本路线图，但不作权威来源承重。
- **§7.1 问题表定位**：是**状态快照**、不是路线承诺；状态与关闭以「去向」列为准，不参与门禁与验收（表 schema 见该节自身，此处不复述）。

**最后更新**：2026-11-12
**版本**：1.6
**相关文件**：./architecture/business.md（系统概览）、../norms/AGENTS-project.md §6.3（细化链）、../norms/AGENTS-glossary.md（名词索引）
