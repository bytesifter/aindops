# Design: converge-audit-value-board

## Context

- **现状产品面**：`aind-worktree-audit` 同时输出「在途价值看板」与「E1-E4 / ns / 镜像残留对账」。痕迹：`skills/aind-worktree-audit/SKILL.md:33-39`（2.x 扩面要求「除在途看板外」[必须] 输出残留对象 / 候选清单 / 三分节）；`references/audit-standards.md:95-107`（E 清单判据）；`:169-189`（结论页四块含残留清单与残留动作词）；`skills/_shared/templates/worktree-audit-report.md:18-31`（结论页残留清单表）。
- **现状措辞**：`audit-standards.md:1`、`:7-13`、`:73-93`——标准名「价值盘点」、看板名「在途价值看板」，四象限含「值得？=否 → 裁决 / 弃坑候选」。文本未交代「价值」是判定动作还是「对象都有价值」的集合断言，主题句与象限表面自相矛盾。
- **结构权威**：报告结构唯一权威 = `skills/_shared/templates/worktree-audit-report.md`；`audit-standards.md:161-163` 明示该文件只留规则 / 词表，结构以模板为准。模板与判据层必须同批改，否则实现层会按旧模板落盘。
- **单源契约现状**：台账 D-10 引用的 `docs/architecture/lines/environment.md:27-37`（「盘点读取单源 = aind-worktree-audit；tidy / discard [禁止] 自行盘点」）已随 3.x 文档骨架重构整文件删除（commit `6b537f36`，该文件 -53 行）。当前可执行契约 = `skills/aind-env-tidy/SKILL.md:66`（盘点读取委托 audit，复用优先、缺失自跑并记因），盘点 owner 仍登记在 `docs/reference/skill-map.md:114` 与 `docs/reference/objects.md:60`。本 change 不改 `docs/`，也不恢复旧条文。
- **同批指标**：D-46 `derive-loop-ops-metrics`（在途存量 / 在途时长等运营度量）与 D-44 `derive-context-cost-ledger`（每会话 / 每动作 token 成本）与本 change 同批起草，口径与产物均未落定；本 change 不以其工件现状作为消费前提（起草时 2026-12-05 D-46 仅有 `.openspec.yaml`、D-44 的 change 尚未建立）。看板当前数据面 = `worktree_inventory.py` 的 `last_activity` / `stale_days` / 勾选比分等字段。
- **约束**：本 change 只改 skill 文本与共享模板（含 `.dsh` 镜像），`skip_specs: true`；不碰盘点引擎、不碰 tidy / discard 文本；历史报告不追改；新增报告 schema 类型会触发 `docs/reference/` 登记链，本 change 不引入。

## Goals / Non-Goals

**Goals:**

- 把 `aind-worktree-audit` 的人读产品收敛为**一个**：在途价值看板结论页只答「什么还在途 / 值不值得 / 下一步」。
- 将 E1-E4 / ns / 镜像与候选清单整体移入证据附录「对账清单」，结论页不出现对账表、残留计数、残留动作词。
- 裁决「价值」措辞：价值 = 判定动作；「不值得 / 裁决 / 弃坑候选」是在途看板的合法答案，不是自相矛盾。
- 同批改 `audit-standards.md`、`worktree-audit-report.md`、`SKILL.md` 与其镜像，保证判据层、结构层、编排层与分发副本一致。
- 保留 `aind-env-tidy` 的「复用优先」路径与 `aind-feature-discard` 的候选来源，不扩大跨 skill 改动面。

**Non-Goals:**

- 不改 `worktree_inventory.py`、`worktree_archive_reconcile.py`、`worktree_mirror_check.py` 等引擎；不新增 / 删除 E 编号或判据。
- 不改 `aind-env-tidy` / `aind-feature-discard` / `aind-feature-qualify` / `aind-feature-admit` 的文本与行为。
- 不引入严重度 / 优先级；不改变象限、动作词表与 14 天政策线。
- 不消费 D-46 / D-44 的派生指标；不新增取数字段；不在看板内自行派生。
- 不新增报告 schema 类型，不修改 `docs/reference/report-schemas.md` 与 `docs/reference/contracts/report.md`。
- 不改 `docs/architecture/lines/environment.md`（该文件在 HEAD 已不存在）；不追改 `dev-notes/analysis/` 历史报告。

## Decisions

### D1 结论页只留三块，附录承接对账面

- **结论**：结论页从四块（头条计数 / 只读声明 / 动词要点 / 残留清单）收为三块（头条计数 / 只读声明 / 动词要点）。动词要点只收**在途行**的四象限去向（推进 / 先修可行 / 裁决 / 弃坑候选 / 待确认），[禁止] 出现「可回收 / 需固化 / 可弃」等残留动作词。头条去掉「残留 x 条」，只保留在途分组计数与待人工确认数。E1-E4 / ns / 镜像 / 候选清单全部进附录「对账清单」，逐条保留 `判据 / 对象 / 它是什么 / 处置 / 交谁 / 复核`。
- **理由**：结论页的判据是「5 秒内能回答三个问题」；对账表与残留动作词回答的是「环境脏不脏」，属另一个问题。把两者分开后，头条不再需要让读者分辨「在途 3」与「残留 12」哪个是主题。附录保留完整证据与复核命令，tidy / discard 的交接能力不降。
- **备选与否决**：① 只把残留表折叠成一行计数留在结论页——5 秒面仍被对账主题占据，否决；② 只移表、不动词——「可弃 / 可回收」仍占动词要点，仍是对账面，否决；③ 彻底删除残留输出、交 tidy 自跑——见 D2，会增加跨 skill 契约改动，否决。

### D2 残留面留附录，不改为「交 tidy 自跑」

- **结论**：E1-E4 / ns / 镜像继续由 audit 采集并写入**同一份报告**的附录对账清单；tidy 仍按 `SKILL.md:66` 的「复用优先、缺失自跑并记因」读取最近一份 audit 报告。audit 报告仍是盘点单源，只是对账信息不再进结论页。
- **理由**：① tidy 的复用判定只依赖 `report.md` 路径与头部标识，不机械解析结论页的节结构，附录搬家不影响复用；② 交 tidy 自跑会把「盘点唯一能力」拆成「在途由 audit、残留由 tidy」两源，需同步改 tidy / discard 文本与契约，超出本 change 的单主题边界；③ 附录保留每个残留对象的尖端 SHA / ns / tag 与复核命令，是 discard 甲 / 乙档可追溯性的上游。
- **备选与否决**：交 tidy 自跑——只在对账范围与频率变化时才值得，当前 tidy 已有「缺失自跑」兜底，不必在本 change 反转契约；如未来 tidy 需要窄口径盘点，仍可自跑并记 `inventory_scope`，附录不妨碍该路径。
- **单源契约的落点**：不恢复 `environment.md` 的「tidy [禁止] 自行盘点」句。该句与现行 tidy 文本（允许缺失自跑）冲突，且承载文件已删除；本 change 以现行 tidy 文本为操作口径，并在 Context 记录现行载体。台账证据列的修正属 master 侧单写者职责，不在 feature worktree 执行。

### D3 「价值」是判定动作，四象限含「不值得」是自洽的

- **结论**：统一术语——`在途` = 未完成 × 活跃（对象集合）；`值得？` = 双轴之一（判定）；`值得 / 不值得` = 判定结果，不改变对象的在途身份；`裁决 / 弃坑候选` = 「不值得」分支的去向。标题保留「在途价值看板」，并在首次出现处写明「价值 = 逐个对象判值不值得」；[禁止] 使用「有价值对象 / 无价值对象 / 都有价值」等集合表述。
- **理由**：矛盾的来源是把「价值看板」读成「有价值对象的集合」。看板的产物是判定，不是筛选；「不值得」正是它要交付的答案之一，隐藏或改称会让读者以为看板只报好消息。保留四象限与动作词表，同时把「正面侧」措辞统一为「值得 / 推进」，可从文本上消除「有价值 vs 不值得」的对立。
- **备选与否决**：① 把看板改名为「在途看板」并删「价值」——丢掉 D-10 的产品身份与「值不值得」的判定承诺，否决；② 拆成「有价值看板 + 残留看板」两产品——正是本 change 要消除的双产品结构，否决；③ 把「不值得」改叫「待复核」——掩盖判定结果，违反存疑纪律，否决。

### D4 报告模板同批改，且不新增报告类型

- **结论**：`skills/_shared/templates/worktree-audit-report.md` 同批改：结论页三块、删除 `### 残留清单`、附录按 `### 在途证据` / `### 对账清单（E1-E4 / ns / 镜像）` / `### 待人工确认` / `### 口径与记因` 组织；对账清单列 `R# | 判据 | 对象 | 它是什么 | 处置 | 交谁 | 复核`。填写规则同步说明「结论页只答三问」「残留只在附录」「`#` 与 `R#` 编号段分开」「零残留保留节与 0 条陈述」。模板版本记录追加一条，`.dsh` 镜像同步。
- **理由**：模板是结构唯一权威。只改 standards 不改模板，实现层会继续按旧结构落盘；只改模板不改 standards，判据层仍会把残留动作词写回结论页。两者必须同批。`#` 编号仍是在途行与结论页的唯一桥；对账清单用 `R<n>` 独立编号，属机械转录面，不要求结论页回指（否则会逼结论页重新引入对账）。
- **备选与否决**：① 新增 `worktree-audit` 报告 schema 以启用 `check_report_schema.py --type worktree-audit`——需新增报告类型并同步 `docs/reference/report-schemas.md` 与 `docs/reference/contracts/report.md` 的登记链，超出本 change 主题，否决；② 不改模板、仅靠 standards 约束——结构权威仍在旧模板，必然漂移，否决；③ 保留附录零残留时必须设节且允许空表——附录不受结论页「零条目节」禁令约束，保留节与一行 0 条事实即可，避免用缺节暗示干净，采纳为填写规则。
- **验证口径**：模板改动不新增 schema 类型，故 `check_report_schema.py --type worktree-audit` 不可用（该类型本就不存在）；用结构断言 + 既有守卫验证，具体命令见 tasks。若后续要把模板纳入 `--type` 机械校验，另立 change 完成报告类型登记。

### D5 D-46 / D-44 指标消费后置，不在本 change 预留伪字段

- **结论**：本 change 不消费 D-46 与 D-44。看板继续只用盘点引擎字段；附录「口径与记因」可记录「本轮未消费派生指标」。后续消费的前置条件：① D-46 / D-44 的口径与产物落定，且字段可机械复算；② 指标来源有版本化指针，不要求看板自行派生；③ 以独立 change 决定进附录字段还是进看板列，并同步 evidence / 复核命令。
- **理由**：D-46 / D-44 的口径与产物在本批内尚在起草（起草时 2026-12-05 D-46 仅有 `.openspec.yaml`、D-44 尚未建立），口径未定就加列，会把不可复核的数字带进 5 秒面。看板现有 `stale_days` 是逐现场活跃信号，D-46 的「在途存量 / 在途时长」是台账 + 注册表派生，两者不能混名；D-44 的 token 成本是会话 / 动作级，也与逐现场行不同粒度。先保持单一数据面，避免「看板自己算指标」破坏证据链。
- **备选与否决**：① 现在就加「在途时长 / 成本」列——无口径、无证据、无法复核，否决；② 在本 change 预留空列占位——空列会被误读为「不可得」，且违反「每条判定附证据」，否决；③ 把 D-46 / D-44 并入本 change——跨主题，违反 change 单主题边界，否决。

### D6 证据指针失效按事实记录，不在本 change 修 docs

- **结论**：台账 D-10 的 `docs/architecture/lines/environment.md:27-37` 指针在 HEAD 失效（文件已删除），本 change 不创建 / 恢复该文件，也不修改 `docs/`。Context 与 proposal 记录失效事实、删除提交与现行载体；tasks 只做只读核对，不改台账。
- **理由**：3.x 文档骨架已改为 `docs/architecture/system-model.md` + `docs/reference/`，恢复旧的 `lines/environment.md` 会逆着文档骨架；而「盘点单源」的现行可执行条款已在 tidy 文本里。台账是 master 侧单写者维护的只读投影，feature 侧改台账会触发投影对拍失败。把该问题留在本 change 之外，不等于忽略：proposal Impact 已显式登记，供收口 / 准入时转 master 侧处理。
- **备选与否决**：① 在 `docs/architecture/system-model.md` 增补「盘点单源」小节——正确方向但跨文档主题，且该文件不在本 change 初始触碰集，否决；② 在 feature worktree 直接改 `dev-notes/backlog.md` 证据列——违反台账单写者纪律，否决；③ 保持静默、只在对话里说——证据不可追溯，否决（本 change 采用「proposal + design 双处记录」）。

## Risks / Trade-offs

- `[Risk]` 结论页不再出现残留，读者可能把「无残留行」误读为环境干净。`→ Mitigation:` 附录对账清单固定保留节；零残留时写「本轮 0 条（E1-E4 / ns / 镜像均未命中）」，不以缺节表达干净；填写规则写明结论页不承载对账结论。
- `[Risk]` 残留动作词从结论页移除后，人工漏看可回收 / 可弃候选。`→ Mitigation:` 附录对账清单保留「处置 / 交谁 / 复核」三列，tidy 复用优先路径不变；报告落盘后由 tidy / discard 消费，不靠人扫结论页发现。
- `[Risk]` 措辞改动不彻底，仍有「有价值对象」类表述残留。`→ Mitigation:` standards 增加禁用词条与正面侧用词；tasks 用 grep / 结构断言检查；评审时按 D3 术语表逐项对照。
- `[Risk]` 模板、standards、SKILL.md 三处口径漂移（结构改了一处、规则没跟上）。`→ Mitigation:` 模板保持结构唯一权威、standards 只留规则 / 词表；三文件同批改 + 版本记录；`.dsh` 镜像同步后跑 `check_skill_copy_sync.py`。
- `[Risk]` D-41（模板与规范分离）后续会重排模板职责，与本 change 的局部改动冲突。`→ Mitigation:` 只做最小结构改动（删一节、加一节、改列），不重排模板层级、不改受众三面声明；版本记录保留可追溯的 diff 语义。
- `[Risk]` 存量历史报告与新口径不一致。`→ Mitigation:` 不回改历史报告；新口径只约束未来落盘；报告头部「口径版本」可区分新旧。
- `[Risk]` 附录对账清单与结论页的 `#` 桥断裂，下游误把 `R#` 当在途行。`→ Mitigation:` standards 与模板明确 `#`（在途 / 待确认）与 `R#`（对账）两个编号段；对账清单是机械转录面，不要求结论页回指。
- `[Risk]` 台账证据指针失效反复被当作本 change 的待办。`→ Mitigation:` proposal Impact 与 design D6 记录「已删除 + 现行载体 + master 侧修正职责」；tasks 只读核对，不生成 docs 改动任务。

## Migration Plan

1. **先改判据层**：`audit-standards.md` 定名、§一 / §三.3 / §四 / §七 的口径、动作词边界与编号规则；版本 0.8 → 0.9。
2. **再改结构层**：`worktree-audit-report.md` 结论页三块、附录对账清单、填写规则，并追加版本记录条目（模板无独立版本号，按版本记录递增语义）。
3. **再改编排层**：`SKILL.md` 描述 / 产品面段 / 义务 / 执行流程 / 版本（0.5.3 → 0.6.0）。
4. **同步镜像**：`.dsh/skills/` 三份副本与源一致；跑 `check_skill_copy_sync.py`。
5. **回归校验**：`check_skill_contracts.py`、`check_skill_copy_sync.py`、`check_contracts.py`、`check_report_schema.py --type qualify`、`openspec validate converge-audit-value-board`；模板结构断言按 tasks 执行。
6. **回滚**：纯文档改动，`git revert` 三份源文件与三份镜像即可；无运行时数据迁移，无引擎回滚。已落盘的历史报告不回滚、不追改；新报告回退到旧模板结构即可恢复旧口径。

## Open Questions

- D-46 / D-44 落定后，派生指标以「附录字段」还是「看板列」进入？本 change 已把消费条件与边界写死（D5），该选择不影响本 change 的任务切分，可后置。
- D-41 若推进「模板与规范分离」，对账清单段的规则归属是否迁移？本 change 保持模板只承载结构 / 列语义、规则留在 standards 的现行分工，不预判 D-41 的裁决。
