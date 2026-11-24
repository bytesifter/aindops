# Design

## Context

- 台账事实面 = `dev-notes/ledger/events/events-YYYY-MM.jsonl` append-only 事件流；`issues.md` / `backlog.md` 是 `ledger.py render` 产出的只读投影（`AGENTS-docs.md` §1.8）。
- 引擎现状：册闭集与文件映射写死在 `.dsh/skills/_shared/scripts/ledger/ledger.py`（`EVENT_LEDGERS = {"F","D"}` :554、`LEDGER_FILES` :563、`EVENT_ID_RE` :555），册元组 `("F","D")` 在 :112 / :150 / :168 / :225 / :730 / :924 / :934 处各写一份；`precommit` :531 固定跑两个 checker。
- 两本 checker（`check_issue_ledger.py` / `check_demand_backlog.py`）自带 `OPEN_HEADER` / 状态闭集 / 列数断言，并以 `ledger.py` 的 `render` 做「投影 ≡ render(events)」对拍。
- 见 `proposal.md` - Why：M 级事项在 D 册装不下。

## Goals / Non-Goals

**Goals**

- 第三册 M（`dev-notes/milestones.md`）可读、可写、可查询、可派发，与两册同一套写链（`append` 即渲染即提交）。
- 册集合成为**单点声明**：新增册只改注册表 + 该册 schema 常量 + 一个 checker，不再逐处改元组。
- 存量重定类型可机械复核（事件留痕 + 对拍），且不破坏历史事件。

**Non-Goals**

- 不在本 change 引入 T 册（由 `add-task-workitem-type` 承接，复用本 change 的册注册表）。
- 不改 F / D 两册列结构与状态闭集（父子关系单侧表达，见 D3）。
- 不改 `AGENTS-priority.md` 评分判据；M 行沿用同一五维原子记法。

## Decisions

### D1 册注册表替代散落元组

新增 `LEDGER_SPECS`（册键 → `{file, id_re, open_keys, status 闭集装饰, checker}`），`EVENT_LEDGERS` / `LEDGER_FILES` / `EVENT_ID_RE` 由注册表派生；`query` / `stats` / `dispatch-plan` / `render_ledgers` / `render_to_files` / `commit_event` 目标集全部按注册表遍历。

- 理由：现状 7 处 `("F","D")` 元组是逐册扩展的主要摩擦点，也解释 F-115 类「两侧口径不一致」为何反复出现。
- 备选：保留元组、逐处加 `"M"`——改点分散、下批加 T 再来一遍，否决。

### D2 新册而非在 backlog 增「类型」列（用户裁决）

新增 `dev-notes/milestones.md` 承载 M。列语义在文件头自述（单一权威），checker 按该 header 断言。

- 备选：`backlog.md` 增「类型」列（D/M）——单文件内混三类对象，评分可比性与单写者口径更易歧义；用户在派发时点选了新册方案。
- **改名记因（实施反馈，2026-11-24）**：`roadmap` 已在 `norms/retired-names.yaml` 中退役（旧名 → `charter`），`check_skill_contracts.py` 对活跃面全量拦截，首次落地即 31 处命中。故 M 册文件、checker 与全部引用统一改用 `milestone` 词根（`dev-notes/milestones.md` / `check_milestone_ledger.py` / `test_check_milestone_ledger.py`），中文名「里程碑台账」。语义不变：M = 跨迭代、分阶段、需多次派发的路线图级目标。

### D3 父子关系单侧（M → 子项）

M 行「子项」列写逗号分隔的子编号（形如 `D-23, F-59`）；子册不新增「父」列。

- 理由：双向列会让 F / D 两册 schema 与 checker 同时破损，收益仅是子行可读父；路线图视角的消费方只读 M 册即可。
- 备选：双向「父 / 子」列——破坏面大，否决。
- 约束：「子项」中的编号 [必须] 存在于对应册开放表或已关闭索引；由 M 册 checker 断言跨册引用可解析（允许「未登记占位」仅当值以 `待登记:` 前缀书写）。

### D4 `retype` 事件类型（append-only 改名）

重定类型 = 追加 `retype` 事件（`payload = {编号(new), from 前缀, to 前缀, 理由, 评分顺延}`），`render` 按事件把行从源册投影移到目标册；历史事件不改写。

- 理由：`close + register` 会把一条事项劈成两行、断掉 lineage 与评分连续性；改名事件保持单行履历。
- 约束：`retype` 的幂等键仍为 `(ts, id, type)`；目标册不得已存在同编号；源册投影行随之消失（投影对拍由 checker 复核）。
- 备选：新增「父/别名」列做软映射——查询与派发要处理两套编号，否决。

### D5 M 册 schema

开放表列：`编号 | 里程碑项 | 阶段 | 子项 | 证据（短指针） | 影响 | 评分 | 优先级 | 状态 | 去向`；状态闭集 `待立项` / `已立项(<change>)` / `暂缓` / `已交付(<change>)`；索引段列为 `编号 | 结果 | 一句话 | 依据（change / 理由） | 日期`。

- 与 D 册差异：多「阶段」「子项」两列，少「需求」一列（改称「里程碑项」）。
- 评分列沿用 `总分 [D1,D2,D3,D4,D5]`（`AGENTS-priority.md` §七 记法），避免第二套打分语义。
- 派发语义：M 行派发的是**一个阶段**的 change，「去向」仍写三段承接 + 阶段说明。

### D6 全量甄别判据（Retype rubric）

M 级判据（满足任一）：① 交付需 ≥2 个 change 或 ≥2 个迭代；② 存在阶段划分（先 A 后 B 的依赖顺序）；③ 产出含对外承诺或跨能力路线图（如 CI/CD 服务化、对象模型族）。不满足者为 D；现状缺陷为 F。

- 甄别范围：`issues.md` / `backlog.md` 全部开放行（当前 F 68 + D 22）。
- 判定结果 [必须] 以清单形式落 change `design.md` 附节或迭代 `design.md`，逐行带一句依据；重定以 `retype` 事件落库，人复核后执行。
- 约束：只重定明确 M 级；边界模糊者留 D 并在清单标「存疑待裁」，[禁止] 为凑数批量重定。

## Risks / Trade-offs

- [Risk] 新增册导致 `precommit` 三 checker 变慢、红树定位变难 → 每 checker 输出带册名前缀，`precommit` 汇总按册分组。
- [Risk] `retype` 与既有 `close` / `dispatch` 事件对同一编号交错，重放顺序错乱 → 重放按 `ts` 排序，`retype` 仅允许 `stage=pre-dispatch`，且 checker 断言目标册无同号。
- [Risk] 全量甄别主观、一次改动大 → 分批执行：先 M 级明确项（D-23 / D-27 等），其余留清单待裁；每批 `precommit` 复核。
- [Trade-off] 父子单侧使子行不自知父 → 需要反查时以 M 册「子项」检索，属可接受成本。

## Migration Plan

1. 引擎扩册注册表 + M 册空投影，两本既有台账渲染输出必须**零差异**（回归用例对拍）。
2. 新 checker 落地，`precommit` 覆盖三册；此时 M 册为空表，checker 绿。
3. 甄别清单产出并经人复核 → 逐条 `retype` 事件（每条即提交）。
4. 规范面同步（§1.8 白名单、`layout.dev_notes`、`objects.md`），收口前跑 `check_norms.py .` 与两本 checker。
5. 回滚：册注册表与 M 投影文件可 revert；`retype` 事件为追加，回滚需再追加反向 `retype`（[禁止] 改写历史事件）。

## Open Questions

无（M 册列语义与甄别口径已在上文钉死；T 册形态归 `add-task-workitem-type`）。
