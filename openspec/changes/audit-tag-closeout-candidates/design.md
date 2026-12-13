# Design

## Context

动机与问题现场见 proposal.md §Why。现状要点（决定实现形态的约束）：

- `skills/aind-project-audit/scripts/tag_closeout.py` 现免核判据为纯词面：`RE_SYNC_HINT`（:23，三词）+ 源分支名白名单 `master` / `origin/master`（:30-31），两轮审计实证漏检（`merge(strata): 合入 master 305ec66`、`merge: master 融合`、`merge master（机械合成…）` 等变体在三词面外），产出 46 条「台账：未核」候选（台账 F-211，已派发承接）。
- 脚本为审计非门禁：退出码恒 0、纯标准库、只出候选不改文件（脚本 docstring :9 与审计纪律一致）；共享 checker（check_norms 等）与本脚本无引擎耦合。
- 口径权威在 `norms/core/AGENTS-audit.md` §3.3 C6 行（:105 附近），判据换型后矩阵行注记须随行，否则引擎与规范口径不一（审计 N3 单源纪律）。

## Goals / Non-Goals

**Goals:**

- 免核判据换型为 git 拓扑主判据 + 词面降级兜底（已定案裁决 C 案），消除词面漏检。
- 闭环复核判据可执行：归档目录匹配 ∧ 台账承接反查，两者齐备方可「未核」→「闭环」。
- 46 条候选逐条复核，产出可指认的复核结论报告与剩余人工核清单。

**Non-Goals:**

- 不动共享 checker、不改脚本门禁语义（退出码恒 0 不变）。
- 不在本 change 内写 master 侧台账（承接行闭环 / 关闭随收口经 admit 归口）。
- 不追溯修改历史审计报告与归档 change。

## Decisions

### D1 免核主判据：p2 ∈ 主干一阶父链（2026-12-13 lead 裁决修正；原 `--is-ancestor` 形态被对拍锚证伪）

免核 ⇔ 合并提交 M 的对方父 p2（`git log --format=%P` 第二父；单父提交不属合并，不入判）∈ HEAD 主干一阶父链——机械形态：`git rev-list --first-parent HEAD` 全量输出取集合，p2 逐一做集合成员判定。语义等价：p2 在主干一阶父链上 ⇔ 该合并未把侧支内容引入主干 ⇔ 主干同步 / 收敛合并，无独立准入 change 可核。

- 判定序：拓扑优先（p2 ∈ 主干链 → 免核「主干同步」；p2 ∉ 主干链 → 非免核）；拓扑不可用（p2 为空 / 主干链不可得——`rev-list` 异常或输出空）→ 降级词面：`RE_SYNC_HINT` 保留并扩「合入 master / master 融合 / merge master」；两判均不中 = 准入合并候选。
- **记因（2026-12-13 lead 裁决修正）**：原定案形态「p2 可达区间基准 tag（`merge-base --is-ancestor`）」被首跑对拍锚证伪，三向破坏实证：①机理为区间内合并 M 恒可达右端基准、其父 p2 亦恒可达 → rc 恒 0 无区分力，已发布区间（1.0.0..1.1.0 / 1.1.0..1.2.0）12 条候选全被吞没，含 8 条真准入合并（p2 = feature 尖端）；②末段 42 条词面免核的真同步合并（p2 为 1.2.0 后主干尖端的 `Merge branch 'master' into feature/X` 类）反翻为候选；③末段词面漏检形态（7405cca3 / e0faea5b）照旧漏免。证据锚：对拍基线与 195 行逐条明细随本 change 复核报告存档（`dev-notes/analysis/2026.12.13-tag-closeout-review/` 下 `baseline-c6-before.json` / `criterion-probe.json` / `after-c6.json` / `review-worktable.json`，apply 会话 2026-12-13 只读 git 采集）。
- 备选与否决：维持纯词面（漏检实证在案，否决）；按提交主题正则穷举同步形态（形态不可穷举，smoke 报告已证，否决）；p2 可达区间基准（`merge-base --is-ancestor`，对拍锚证伪见记因，否决）；对区间内每个合并跑 `git log` 反查归档 change 关联提交（成本 O(n²) 且归档不含 commit id，否决）。
- 引擎改点随行：`list_merges` 增 parent 采集（`--format` 增 `%P`）、新增 `mainline_chain`（主干链集合）与拓扑成员判定、`classify` 换主判据（签名增 p2 与主干链入参）、输出行增判定依据注记（拓扑 / 词面 / 不可用降级 / 非合并），JSON 与 text 两格式同步。

### D2 判据与区间基准解耦（2026-12-13 lead 裁决修正：原末段裁量随 D1 修正消解）

主判据 p2 ∈ HEAD 主干一阶父链与区间基准无关（主干链单调增长，历史任一时刻的主干尖端都在链上）：已发布区间与末段（t_last..HEAD）用同一形态判定，原「已发布区间右端 tag / 末段区间左端 tag」裁量不再需要。

- 对拍锚（更新）：改后脚本候选全表与现存 46 条对拍——免核收敛差集恰为词面漏检的 5 条同步形态（a9b2952b 合入 master / bf06dbf9 master 融合 / f1fd57f5 merge master 机械合成 / 7405cca3 origin/master into / e0faea5b 同步 master 至，预对拍实测在案），新增 0 条；边界项 a1f60565（收敛远端旧历史，p2 = bcd1c8d 非主干尖端）如实留候选入人工核清单。差集形态不支持时回本 design 复议，不得静默改判据。
- 原裁量存档：原 D2 裁量「末段基准取区间左端 tag」针对 `--is-ancestor` 形态设计（避免末段取 HEAD 时父提交恒为祖先、末段全免核）；该形态整体证伪（D1 记因）后裁量随之消解，本节保留裁决轨迹供审计回溯。

### D3 闭环复核判据：机械面出候选，承接反查落复核环节

- 机械面（脚本）：维持「只出候选 + 归档存在匹配（现有 `match_archive`）」职责边界；输出注记标明复核条件（归档匹配 ∧ 台账承接行），台账列不机械判定闭环（现状语义延续，避免脚本耦合台账 markdown 格式）。
- 复核面（apply 阶段逐条执行）：归档目录匹配 **且** 对应归档 change 在台账两册（`dev-notes/issues.md` / `dev-notes/backlog.md`）承接列反查命中，两者齐备方可由「未核」转「闭环」；任一缺失 → 剩余人工核清单。
- 备选与否决：脚本内实现台账文本反查（格式耦合进审计引擎，台账格式演进即断，否决；如后续需要可另立取数契约）。

### D4 复核结论落点：`dev-notes/analysis/2026.12.13-tag-closeout-review/README.md`

- 形态循先例（`dev-notes/analysis/2026.12.11-project-audit-smoke/README.md`、`dev-notes/analysis/2026.12.11-project-audit/README.md`）：一行结论 + 46 条候选逐条复核表（commit / 区间 / 拓扑判定 / 归档匹配 / 承接反查 / 结论态）+ 剩余人工核清单 + 五态循环对账表，页脚「最后更新 / 版本」。
- 目录名取 `2026.12.13-tag-closeout-review`（`<YYYY.MM.DD>-<主题>` 布局，与 `layout.dev_notes` 分析产物形态一致）；apply 阶段若与同日其他分析产物撞名再加后缀区分。

### D5 master 侧台账写不进本 change

46 条复核若命中需闭环 / 关闭的台账行，写动作属治理线单写者职责，随收口经 `aind-feature-admit` 归档阶段按承接反查归口；本 change tasks 只产出复核结论与人工核清单（D4 报告承载），不直接写台账。

## Risks / Trade-offs

- [判据与区间基准解耦（D2 修正）后的对拍风险] → 首跑对拍锚已更新并经预对拍实测命中（差集恰为 5 条词面漏检同步形态、新增 0）；终跑偏离时回 design 复议，不静默改判据。
- [拓扑判定依赖 git 环境（浅克隆 / 对象缺失时 `rev-list` 异常或输出空）] → 异常降级词面路径保底；输出注记携带判定依据字段，降级现场可观测、可审计。
- [判据换型改变候选面口径，与历史报告数字（46 条）不可直接续算] → D4 报告逐条复核表以 commit 为锚重放判定，历史数字仅作对拍基线不作结论。
- [历史合并确属真缺归档（对账债为实）] → 逐条复核不强行闭环：闭环 / 剩余人工核清单两态如实分列，处置经 D5 归口，不在审计面造闭环。
- [`%P` 多父（章鱼合并）防御] → 拓扑判定取第二父；父数 < 2 不属合并形态，按候选处理并注记，不静默免核。

## Migration Plan

单脚本 + 单矩阵行注记，无数据迁移：随本迭代 `aind-feature-qualify` → `aind-feature-admit` 主链收口（`.dsh/` 镜像同步随迭代常规动作）；回滚 = 还原 `tag_closeout.py` 与 `AGENTS-audit.md` 两文件至改前版本，无下游持久化状态。

## Open Questions

无——判据形态经预对拍实证定案（D1 修正 / D2 解耦，2026-12-13 lead 裁决）；承接反查脚本化（D3）留待后续取数契约另议，不影响本 change 方案与任务分解。
