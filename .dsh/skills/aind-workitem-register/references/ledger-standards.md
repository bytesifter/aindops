# 台账操作标准（aind-workitem-register 内部权威）

本文件是 `aind-workitem-register` 的**操作标准**：登记 / 定级 / 派发 / 关闭 / 查重 / 索引。台账 schema / 状态闭集在 `dev-notes/issues.md` / `backlog.md` 文件头；定级判据在 `norms/flow/AGENTS-priority.md`；本文件只写操作面，不复述上述正文。

> 引用基准：AINDops 仓库根（`norms/...` 按仓库根解析）。

## 一、输入

| 输入 | 来源 | 说明 |
|---|---|---|
| 待登记清单 | 收口 / 治理报告「实施发现 + 去向 / 待登记清单」 | 每条有去向 |
| 台账 | `dev-notes/issues.md` / `backlog.md` | 单写者，master worktree |
| 定级标签 | AI 逐维判断 | 每条标签带证据 |

## 二、判型与查重

### 2.0 四类型判据（能力轴，T→F→M→D 首中即入册）

拿到一条待登记事项，按 **T → F → M → D** 顺序依次测试硬判据，**首中即入对应册**；[禁止] 混记（一行只属一册）。全不中 → 停，交人裁决，[禁止] 猜册。harvest 等上游只给**建议类型**，最终类型由本 skill 判定。

| 序 | 类型 | 本质 | 硬判据（命中即入） |
|---|---|---|---|
| 1 | T 任务（`tasks.md`） | 还没到要交付 | T1 产出是学习 / 探索结论或素材，不是可交付能力；T2 **交付形态未定**：处置存在「修（拉回应然）vs 建（新机制）」两案待裁，尚未到立项时机（实现层面的方案未定不触发 T——怎么修已知是修仍按 F/D）。T 不参与定级与派发 |
| 2 | F 问题（`issues.md`） | 坏了拉回 | F1 存在可指认的现状缺陷 / 债务（规范说 A、实际是 B）；F2 交付物是「把现状拉回应然」的修复，不新增能力、不改承载形态 |
| 3 | M 里程碑（`milestones.md`） | 建新换形 | M1 从无到有：charter 环级能力或全新子系统，现状无承载形态；M2 改换形态：既有能力的承载形态转换，交付后出现新的长生命周期运行对象（常驻服务 / 引擎 / 对外接口）。命中任一即 M，按「阶段」派发（一批承载一个阶段的 change，§八） |
| 4 | D 需求（`backlog.md`） | 既有增改（兜底） | 既有承载形态上的增量扩展（加方向 / 加功能 / 加守卫），承载形态不动；一批 change 立项时可一次全部定义 |

- **典型征兆（佐证非判据）**：M 类立项常伴 ≥2 个互斥架构方案待拍板、后阶段设计依赖前阶段产物——征兆不作独立判据，作登记时「阶段草案」的组织线索。
- **排除句**：体量、token、change 条数不作为判型依据——AI coding 容量不定，容量不构成分阶段的必要性（裁决口径 2026-12-09）。
- **反例锚**：一批 6 个 change 若立项时可一次全部定义 → 是 D 批，不是 M（先例：converge-ledger-delivery-chain）。
- **T2 保护闸（防 T 吞缺陷）**：① F1 事实确凿且处置明显在「拉回应然」范围内 → 照常 F，不进 T；② 进 T 的行 [必须] 证据列留缺陷证据、任务文本写复议触发点（补偿 T 册无闹钟义务）；③ 形态揭晓 → retype 回 F 或升 M（编号保留）。

**边界案例裁决记录**（先例，登记时指针引用；新裁决按时间追加）：

| 案例 | 判 | 依据 |
|---|---|---|
| D-23 CI/CD 服务化 | M | M2：脚本入口 → 常驻服务，产生新长生命周期运行对象 |
| D-28 应用编译进 k8s Job | M 子项 | 执行位换承载，依赖 D-23 形态裁决 |
| D-03 发布环 | M | M1：charter 环级能力从无到有 |
| D-30 host 端口 AAIF 重估 | D（裁决后重判） | 仅裁决征兆不足以判 M；裁决落定若换形态再走 retype |
| D-35 触发层机械信号 | D | 既有加载形态内加信号 |
| D-41 模版与规范分离 | D | 权威落点重组，运行对象不变 |
| F-170 runner spawn flaky | F | 缺陷拉回应然 |
| F-12 跨缝 ssh 拼接脆弱 | T（2026-12-09 重判） | 交付形态未定：修 quote vs 建统一执行通道，两案待裁 |
| F-72 无主 feature 态固化悬空 | T（2026-12-09 重判） | 「建固化流程 vs 补登记前提」待裁，缺陷证据随行、复议触发点写进任务文本 |

### 2.0.1 判型变更与清账（retype）

- 判型错误或演进致类型变化：走 `retype` 事件（§十：编号保留、前缀改），[禁止] 删行、[禁止] 重排编号。
- **存量欠账清账**：判型标准合入后，由**收口轮**（admit 归档阶段或 master 侧治理动作）顺手执行存量 retype（首笔 = 2026-12 `refine-ledger-typology` 合入后的 D-23→M-23、D-03→M-03、F-12→T、F-72→T）；retype 对象闭集 = **未关闭行**，已关闭行以关闭时点状态为准、不追溯。
- 记因：`add-workitem-roadmap-model` design 遗留「父 = D-27（待重定类型）」已随 D-27 关闭清账，无存量交叉；M 册行对象名 = **里程碑**，「里程表」为退役历史词（英文旧名记入 `norms/core/retired-names.yaml`；add-workitem-roadmap-model 因退役名约束改名，见 `AGENTS-glossary.md` 条目）。

- 同证据 / 同影响面 → 合并，不新增行。
- 证据指针 [必须] 可指认；无证据的待登记项 [禁止] 登记。
- 编号稳定、不复用、不重排；新增取当前最大编号 +1（F-xx / D-xx）。

### 2.1 受理判定（assess 非 gate，change ledger-query-dispatch）

登记前 [必须] 跑 `ledger.py accept --candidate <json>` 预检（四问：范围归属 / 理念冲突 / 证据强度 / 在途同源），消费 `disposition`：

| disposition | 处置 |
|---|---|
| `受理` | 正常登记（`lineage` 非空时 = 复发：编号取新、payload 带 `lineage: {first, count}`，[禁止] 改旧行编号） |
| `合并` | 不新增行：把发现追加到 `merge_into` 指向行的证据列（经 `update` 事件），并记「合并来源」 |
| `拒绝` | 不落任何事件：判定理由写回报告（findings 记账），候选作废 |
| `暂缓` | 不登记：按 rationale 的复议触发点记 `暂缓`（机械面只产出候选，落不落暂缓行由人确认） |

- `accept` 是评估不是门禁：disposition 是**建议**，人可否决（否决记录写报告）。
- Q2（理念冲突，锚 charter §二）是显式人判字段——机械面透传 `human_fields`，登记动作前 [必须] 逐条处置并留痕。

## 三、登记（register）

1. 读待登记清单；逐条查重。
2. 选目标台账：现状不对 = 问题（issues）；方向 / 能力缺失 = 需求（backlog）。
3. 逐维落标签（D1-D5），按 `AGENTS-priority.md` §四选闭集。
4. 算总分 + 保底，写「评分」列 `总分 [D1,D2,D3,D4,D5]`；「优先级」列按分带。
5. 写状态 / 去向：`待修` / `待立项` / `已派发(<change>)` / `暂缓(<复议触发点>)`。
6. 调用方报告写登记结果（编号 / 评分 / 档位 / 去向）。
7. **证据列形态**（D-51）：至少一个**仓根相对**可定位锚——`` `path` `` / `` `path:line` `` / `` `path:start-end` ``，或 7–40 位 commit；`../X`、`.local/`、命令行、纯文字结论都不算证据。注册日 ≥ 2026-12-10 的行由 `check_issue_ledger` / `check_demand_backlog` 断言；存量行由 `ledger.py evidence-audit` 出四态清单（不阻断）。
8. **合并判据（收紧）**：只有「同一证据指针 + 同一影响面」才可并条；跨文件 / 跨条款的发现 [必须] 分行，不得合为一条。部分修复后条目半真半假、派发时拆不动的，按本判据拒绝合条。

## 四、定级（grade）

- 用 `scripts/ledger.py score` 复算：权重 / 保底 / 分带取 `agents-defaults.yaml` 的 `priority` 段。
- 只改当前行；[禁止] 整批重算、跨条目比较式打分。
- `P0 + 暂缓` 非法；`暂缓` 必须写复议触发点。

## 五、关闭（close）

- 关闭依据 = change / commit / 报告；日期 `YYYY-MM-DD`。
- 移入「已关闭（索引）」/「已交付 / 已拒绝（索引）」，写一句话 + 依据 + 日期。
- 归档 change 时 [必须] 复核其派发的台账项并关闭。
- 完整证据留在关闭它的 change / 报告，台账只留索引。

## 六、校验

- `check_issue_ledger.py` / `check_demand_backlog.py` 必须 rc=0。
- 评分列原子记法、P0 状态、暂缓复议点由 checker 断言；`已派发` / `已立项` 行「去向」须含 `承接:`（同 checker 断言）。
- 台账门禁与参与口径唯一权威 = `../../../norms/core/AGENTS-docs.md` §1.8「常驻台账页」条；分数语义判据 = `../../../norms/flow/AGENTS-priority.md` §六，本文件不复述。

## 七、边界

- 只写台账；不改代码、不做 gate、不合并。
- 不替代收口 / 治理主流程；由调用方触发。
- 跨台账分数不可比；只在同一台账 / 同一迭代内排序。

## 八、派发（dispatch，流程）

全程在 **master worktree / master 分支**执行。**派发单位是「批次」，不是「单件」**：一次派发把 N 条台账项（可跨 `issues.md` / `backlog.md`）锁进同一迭代、同一工作树、同一分支；批次条数由人挑，无硬上限（`pick_n` 只作推荐提示，不截断取数）。取数判据消费 `norms/flow/AGENTS-priority.md` §五-§六，数值取 `agents-defaults.yaml` `priority` 段，脚本内置兜底同值。

### 8.1 六步序列

1. **取数（机械）**：`scripts/ledger.py dispatch-plan --ledger dev-notes/issues.md --ledger dev-notes/backlog.md --ledger dev-notes/milestones.md`——可派发项**全量**按总分降序出表；在途集从台账 `已派发` / `已立项` 行的 `承接:` **自动派生**（`in_flight_source=ledger`）。承接按**承接态四态**判定（`assignment_state`，判据 change `fix-inflight-carrier-closure`）：`live`（worktree 在）/ `dangling`（树不在但 `feature/<feat_dir>` 分支在）/ `stale`（树与分支均不在）/ `legacy`（`承接: 历史…`）；[禁止] 只看状态列、[禁止] 静默当在途——`dangling` 与 `stale` 都记 `anomalies`。**候选 = 可派发状态 ∪ `stale` 行**：`stale` 候选带 `assignment_state: "stale"` 与理由「承接失效（载体已回收）→ 可重派」，并保留原状态；`dangling` 仍算在途（工作未丢，[禁止] 双派）；弃选理由仍只有「暂缓未触发复议点」「在途」两类。输出另含 **`stale_in_flight`** 与 **`legacy_in_flight`** 两段：前者逐条 `{id, change, archived, recommendation, archive_path}`——承接 change 已归档 → `recommendation=close`（交 `aind-workitem-close`），未归档 → `redispatch`（本 skill 重派）；后者列存量 legacy（[禁止] 新增，见 §十）。引擎只出建议，[禁止] 自动改台账（单写者 + 人门）。每个候选另带 **`freshness`**（D-51 四态）：`fresh`（路径锚全部可达）→ `dispatch`；`partial`（部分可达）→ `redispatch_after_fix`；`broken`（全不可达）→ `close_review`；`unverifiable`（无可定位锚）→ `manual_review`；人门 [必须] 参考该状态，`broken` 先复核是否已过时再派。M 行按「阶段」派发：一批承载该阶段的一个 change。输出另含 **`parallel` 段**（并行维度）：`in_flight`（活批次的触碰路径集，来源 `declared` / `payload` / `derived`；活批次 = `assignment_state` 为 `live` / `dangling` 者，`dangling` 批次带 `tree_missing: true`，`stale` / `legacy` 不计）、`candidates`、`conflicts`（候选 × 在途批次）、`batch_conflicts`（在途批次互查）、`suggestion`（`parallel_ok` / `conflict_hint` / `undeclared`）。路径集来源优先 change 工件的「触碰路径」小节，其次 dispatch 事件 payload 的 `触碰路径集`，否则从台账行证据列派生；排除面 = `dev-notes/` 与 `openspec/changes/`（`dev-notes/feature/` 保留）。判定只提示、不阻断，冲突时由人决定合批 / 拆批。
2. **候选呈现 → 人确认**（门）：呈现候选与理由；人挑任意 N 条或全拒。全拒 = 结束，无台账写入。
3. **写台账（锁定）**：逐条经 `ledger.py append` 落 `dispatch` 事件（type 映射 §十）——payload 记 `状态=已派发(<change_i>)`（需求侧 `已立项(<change_i>)`）与「去向」三段承接 `承接: <批次>-<feat_dir>/<feat_dir>/feature/<feat_dir>`——迭代名在派发时按「批次日期 + `feat_dir`」派生，[禁止] 写占位值；同一批次全部同值。`change_i` 取该行原「去向」的拟立名，无拟立名者不入批。
4. **落库（锁定成功判据）**：append 即自动提交（`docs(ledger): dispatch <id> -> <change_i>`，committer = ledger CLI）→ `precommit` 复核（投影对拍 + 结构断言）→ 领先 `origin/master` 即 push。失败即停（引擎已回退事件行），[禁止] 手工补救提交。
5. **建树**：`git worktree add .agents/worktrees/<feat_dir> -b feature/<feat_dir>`（[必须] 只建**一棵**；openspec 侧宿主建树口径与「批次派发例外」见 `norms/flow/AGENTS-workbench.md`「分支兜底」段，本步不复述）；失败 → 异常记账，**台账行保留**（名字确定性派生，排除障碍后重试）；确要放弃由 master 侧追加更正行。
6. **迁入**：会话工作目录切至该树；终态复核 `dispatch-verify --feat-dir <feat_dir> --item <编号…> --ledger … --require-worktree`；交回 `/openspec-propose` 立本批 change（迭代页脚 `**change 清单**` 声明本批全部 change）。

### 8.2 顺序不变量

**锁定先于建树**：台账提交已推送 = 锁定成功；建树失败不算锁定失败（异常记账）。[禁止] 在第 4 步完成前建树——杜绝「台账说已派发、树不存在」的假状态。

### 8.3 终态

**已派发并承接就绪** = 锁定提交已推送 + **一棵** worktree 已建且注册 + 会话已迁入。三件任一不满足即未达终态，按失败矩阵处置。

## 九、落库（全部写 mode 的提交义务）

register / grade / close / dispatch 的写动作结束 [必须] 已落库：事件写入由 `ledger.py append` **自动提交**（committer = ledger CLI，D-12 裁决），调用方与人不承担提交记忆义务。判据依据：`base-definition.md` §二「产物必达」。

### 9.1 序列（事件面口径，change ledger-event-store）

1. **写入口**：每条写动作 [必须] 经 `scripts/ledger.py append --event <json>` 落一条事件（type / payload 映射见 §十）；[禁止] 直接编辑 `issues.md` / `backlog.md`（只读投影，checker 以「投影 ≡ render(events)」对拍守卫）。事件 schema / 幂等 / check-aind-set 由引擎裁决（冲突即停交人）。
2. **提交即落库（append 即渲染）**：append 的在提交前 [必须] 先重渲染两本投影（事件文件 + 两本 md 同一次 add + commit，消息 `docs(ledger): <type> <id>[ -> <change>]`）——投影与事件同事务，[禁止] 让调用方手工补渲染；渲染失败或提交失败，引擎自动回退本次事件行并报错，[禁止] 手工补救提交。
3. **checker 复核**：提交后跑 `scripts/ledger.py precommit`（投影对拍 + 结构断言），红即停——事件与投影失配 [禁止] 靠改投影修复，只能修复事件侧。
4. **推送（引擎执行，change `wire-ledger-push-after-append`）**：`commit_event` 成功后由引擎在同一写动作内执行 `git push`——目标 = **当前分支 upstream**（[禁止] 硬编码 `origin/master`；无 upstream → `skipped_no_upstream`）。判据 = `rev-list --count @{upstream}..HEAD > 0`（与 admit 收口提交的发布判据同源，不另造口径）；每次写动作都尝试一次，早先 `deferred` 的提交被同一条命令顺带推出（[禁止] 建补推队列 / 后台进程）。**失败分两档**：完整性失败（渲染 / `git add` / `git commit`）→ 回退事件行并报错；**可见性失败**（push 非 fast-forward / 无权限 / 不可达）→ **不回退**，记 `push: {status: "deferred", reason}`，写动作仍判落库成功。离线 / 无凭据场景用 `--no-push` 或 `AINDOPS_LEDGER_NO_PUSH=1` **显式关停**（记 `skipped_by_request`），[禁止] `--force`。

### 9.2 纪律

- **独立提交**：append 天然一笔事件一提交；一次批次派发（N 条）由同一 change 承接、各自 append 即各自提交，revert 粒度对齐事件粒度，事件历史本身即履历。
- **落点**：register / grade / close / dispatch 的写产物 [必须] 在 **master 侧独立提交**；[禁止] 经 feature 分支承载进收口链（引擎 `closeout_eligibility` 检出 `dev-notes/issues.md` / `backlog.md` / `milestones.md` 改动即判冲突并阻断合并）。
- **幂等**：引擎按幂等键（ts+id+type）查重，重放同事件返回 `duplicate` 不重复落盘；无新事件即无提交。
- **落库验收**：动作结束后 `git status --porcelain dev-notes` 为空且 `git log -1` 形如 `docs(ledger): <type> <id> …`；推送面以 `git rev-list --count @{upstream}..HEAD` 为 0 为验收——`push.status = deferred` 时记「本地已提交、远端待补推」，**不构成落库失败**（下一写动作补推）。

## 十、写入口（事件面，type 与动作映射）

台账事实 = `dev-notes/ledger/events/` 的 append-only JSONL 事件流；两本 md 是 `render` 产出的只读投影。四个写 mode 的事件映射：

| 动作（本标准节） | 事件 `type` | `stage` | payload 要点 |
|---|---|---|---|
| 登记（§三） | `register` | `pre-dispatch` | 全行字段（列名与 checker `OPEN_HEADER` 一致） |
| 定级（§四） | `grade` | `pre-dispatch` | 变更列（评分 / 优先级） |
| 更新状态 / 去向（§三.5 / 复议） | `update` | `pre-dispatch` | 变更列（状态 / 去向 / 评分 / 优先级 / 关联 / 子项 / 证据（短指针）） |
| 派发锁定（§八） | `dispatch` | `dispatch` | `编号` / `状态` / `去向`（三段承接）/ `change` |
| 关闭（§五） | `close` | `post-merge` | 按册取值：F = `编号` / `一句话` / `关闭依据` / `关闭日`；D / M / T = `编号` / `结果` / `一句话` / `依据` / `日期` |
| 拒绝（问题侧，D-15 落点） | `reject` | `governance` | 按册取值：F = `编号` / `一句话` / `关闭依据` / `关闭日`；D / M / T = `编号` / `一句话` / `理由`（`结果` 缺省写 `已拒绝`） |
| 重定类型（§二 判型变更） | `retype` | `pre-dispatch` | `编号`（源编号）/ `to_id`（新编号）/ `to_ledger`（目标册）/ `row`（目标册开放行内容）/ `理由` |

- **payload 必含 `编号` 键**（值 = `id` 同值；引擎 `validate_event` 必填校验——`ledger.py` 事件 schema 校验函数，缺键即拒）。历史事件为迁移前形态（无编号键），以现状校验为准，[禁止] 改写事件流。

- **`dispatch` 事件 [禁止] 写 `承接: 历史…`**：引擎 `validate_event` 对该形态拒收（`invalid`）。`历史` 只对迁移前存量成立（只读语义不改），存量 legacy 行由 `dispatch-plan` 的 `legacy_in_flight` 段一次性处置——原去向点名的 change 已归档 → `close`，否则 `redispatch`。

- **close / reject 键名兼容（F-189）**：各册 `closed_header` 不同，引擎按册取键；标准表给出的是**通用键**，引擎另接受 `关闭依据` / `关闭日` / `依据` 的同义写法并映射到目标册列（例：D 册 `依据（change / 理由）` ← `依据` 或 `关闭依据`；`日期` ← `关闭日`）。写事件时仍 [推荐] 按目标册列名落键，避免跨册误读。

- **retype 结构化引用改写（F-190）**：`retype` 重放时，M 册 `子项` 与 T 册 `关联` 两列中的编号 token 按 `旧编号 → 新编号` 自动改写（只改这两列，不改 `问题` / `证据` / `影响` 等自由文本）；`update` 事件可写 `关联` / `子项` 以补齐手工修复。自由文本里的旧编号悬空仍由 checker 报红，须用 `update` 或新登记修正。

- `ts` = 写入时刻 ISO 形态；`actor` = 当前 skill 名；`id` = 台账编号；`lineage`（复发：`first` / `count`）为预留字段，语义归 `ledger-query-dispatch`。
- 迁移前的事件流为空（`ledger.py migrate` 一次性生成初始流，[禁止] 二次迁移）。

**最后更新**：2026-12-10
**版本**：0.10.0
**相关文件**：`../../../dev-notes/issues.md`、`../../../dev-notes/backlog.md`、`../../../norms/flow/AGENTS-priority.md`、`scripts/ledger.py`
