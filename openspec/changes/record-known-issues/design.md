# Design：record-known-issues

## Context

见 `proposal.md`「Why」。这里只记影响方案取向的现状与约束：

- `norms/` 全目录检索「待修 / 遗留 / 技术债 / 问题台账 / 实施中发现」命中 0 —— 落点从未被定义，不是「定义得不好」。
- 现有三类可承载记录的容器（验证报告 / 一致性 findings / 偏差记账）语义都不覆盖缺陷（见 proposal）。
- `docs/roadmap.md` 已有 §七「未完成清单」，其自述口径是「已识别、**待排期**的方向，不是本次承诺」——即它承载**方向**，不承载**缺陷**。
- `docs/roadmap.md` §十 治理约定：本文件由规范体系治理，**修订经 change 驱动并版本化**；文件尾 [必须] 有 `最后更新` 与 `版本`（根 `AGENTS.md` §六.2）。
- `openspec/` 的定位是**变更工作台**（根 `AGENTS.md` §六.9），且 [禁止] 承载流程编排（`norms/AGENTS-openspec.md` §二）——问题台账属流程面，不能以 `openspec/changes/<x>/tasks.md` 为事实源。
- `norms/AGENTS-docs.md` §1.8 的四层文档分层已覆盖 `docs/`（顶层规划层），本次落点**不需要新增目录类别**。

## Goals / Non-Goals

**Goals：**

- 给「实施中发现的问题」一个**唯一、可读、可关闭**的落点，且不新增目录、不引入门禁联动。
- 让一条问题在报告里出现时有**稳定引用键**（`F-xx`），报告与后续 change 可以互指。
- 把「发现即登记」变成可执行的义务（否则下次仍只会躺在报告里）。

**Non-Goals：**

- 不修表中 12 条问题本身；不把它们塞进本 change 的 tasks（单主题原则，`norms/AGENTS-openspec.md` §二）。
- 不新建 `dev-notes/findings/`、不建 `ledger.jsonl`、不建派生视图、不接门禁。
- 不改 `norms/` 正文（本次落点已由 §1.8 的 `docs/` 层覆盖）。

## Decisions

### D1 落点 = `docs/roadmap.md` §七.1，而不是别的三处

| 候选 | 不选的理由 |
|---|---|
| `dev-notes/findings/` 新目录 | 需要新增动作类 + 账本 schema + 关闭判据 + 视图；与 §1.8「不开常设收容目录」正面冲突，成本最高 |
| `openspec/changes/<x>/tasks.md` | 违反 `norms/AGENTS-openspec.md` §二「[禁止] 承载流程编排」；openspec 是**可替换的加工过程**，而问题是**成果物**（§二「成果物 vs 加工工具」） |
| `dev-notes/analysis/<日期>-<主题>/report.md` | 是「一次分析动作」的快照，无状态、无关闭判据，正是当前失效形态的变体 |
| **`docs/roadmap.md` §七.1**（选） | 零新增目录；§七 已是「已知待排期」清单，语义相邻；roadmap 是成果物层，换掉 openspec 仍存在；版控义务已有现成条款 |

后果：roadmap 会被日常修复牵动 → 用「快照 + 状态以去向为准 + 不参与门禁」三句声明兜住（D6）。

### D2 粒度 = 按**修复面**合并，12 行（不是按现象 16 行）

判据：**一行 = 一次可交付的修复**。同一处代码/文档故障的多个症状合并；同一记录问题拆出的多个症状合并。

| 编号 | 问题（一句话） | 证据（短指针） | 影响 | 状态 | 去向 |
|---|---|---|---|---|---|
| F-01 | `test --collect` 只搬文件不派生 `summary.json`，异步证据不可被 G3 寻址 | `deploy/deploy.sh:786-830` vs `:939` | 异步链路不可用于准出，只能回退同步 | 待修 | `async-evidence-close`（拟立） |
| F-02 | 入口迭代解析仍以页脚 `**分支**` 为匹配键，声明制未落到执行面 | `deploy/deploy.sh:284` | 声明制与执行面不一致；根因：入口只有 `--branch`、缺迭代入参，声明制未落到落盘面（改分支名属临时对齐） | 待修 | `align-entry-iteration-parse`（拟立） |
| F-03 | e2e 演练 `up --env ${envname}` 未传 `--env` 时变空值 | `deploy/deploy.sh:949` | e2e 演练必失败（实测 11.1s 失败） | 待修 | `fix-e2e-env-default`（拟立） |
| F-04 | 根 `dev-notes/test-reports/` 回落收容与「不开常设收容目录」冲突；三处模板仍指旧路径 | `norms/AGENTS-docs.md:137/143/149`；`skills/_shared/templates/{qualify-report,test-report,integration-report}.md` | 允许「无主证据」进门禁扫描面 | 暂缓 | 复议触发点：证据归属模型（缺迭代目录时行为）定稿后复评 |
| F-05 | 准入链被绕过：master 已 fast-forward、门禁 `carried []` 空跑 | `git reflog master`；本轮回跑 `iteration_binding.status=ok` | 无合并提交、无归档、无收口报告 | 待修 | `enforce-admit-merge-form`（拟立） |
| F-06 | 验证报告体例脱模板：缺 `consistency-report.md`、两个 `## 5.`、缺「可复核 CRITICAL 数」与 `profile` | 报告 vs `templates/qualify-report.md` vs `verify-standards.md:141-145` | 记录不可机械核对、结论字段缺失 | 待修 | `conform-qualify-report`（拟立） |
| F-07 | qualify 模板缺「内容面审计」节，而 SKILL 要求写入；closeout 4.3 记 `[x]` 但模板未改 | `and-feature-qualify/SKILL.md:61` vs 模板（最后修改 2026-11-08） | skill 契约与模板不一致 | 待修 | `complete-content-face-section`（拟立） |
| F-08 | closeout 5.2 未闭环，且报告与任务口径不同（「需目标机」vs「本地一次」） | `closeout-chain-gaps/tasks.md` 5.2 vs 报告 §2 | change 差一条未交付 | 已派发(closeout-chain-gaps) | `closeout-chain-gaps` 补 5.2 |
| F-09 | 推送记录含混：`origin/feature/add-dsh-target` 已 = `f973215`，报告 §7 无结论 | `git branch -vv`；报告 §7 | 无法从记录判定真实状态 | 已派发(closeout-chain-gaps) | `closeout-chain-gaps`（记录修） |
| F-10 | `dev-notes/README.md` 总账过期（仍称 `**分支**` 为迭代身份唯一权威） | `dev-notes/README.md` §二 与 `norms/AGENTS-docs.md:138` 冲突 | 总账与规范不一致 | 待修 | `refresh-dev-notes-ledger`（拟立） |
| F-11 | **问题无记录落点**（本主题） | 本 change 即其修复载体 | 待修缺陷无归属、无关闭判据 | 已派发(record-known-issues) | 本 change（`record-known-issues`） |
| F-12 | 跨缝执行手拼 ssh 引号脆弱（ind/for 被上层 shell 先解析） | 上一轮会话 23:19 实测 syntax error near unexpected token | 长链执行反复返工 | 暂缓 | 复议触发点：跨缝执行通道技术方案立项时 |
| F-13 | 换测试机时「分支可达目标机」「目标机可跑入口」两条隐含前提未登记 | `.opencode/machines/active` → `machines/<名>.env`；`verify-standards.md §五` | 首次换机即可能踩空（取不到分支 / 无 kubectl） | 暂缓 | 复议触发点：更换测试机（改 `machines/active`）时 |
| F-14 | 内容面路由缺 `and-implementation-audit` / `and-upstream-audit`，且未记录是有意排除还是漏接 | `and-feature-qualify/SKILL.md:61`、`and-feature-admit/SKILL.md:56` 仅含 article/norm/design；`norms/AGENTS-docs.md:138` 取值闭集无对应面 | 「不够智能」仅闭环一半：实现/上游两类内容仍无审计编排 | 待修 | `complete-content-face-routing`（拟立） |
| F-15 | 已合并的存量远端分支无 skill 承接批量回收（`origin/feature/*` 115 条） | `git branch -r` 实测；admit 只删本次、discard 只收未合并 C 类、env-tidy 管本地与目标机残留 | 分支只增不减，远端仓库持续膨胀 | 待修 | `reclaim-merged-branches`（拟立） |
| F-16 | 「本地跑测试是否合规」的论证未留痕（原论据「本地只有 agent 运行时」已从规范消失） | `norms/` 检索该论据 0 命中；结论由 `carrier: local` 正名隐含给出 | 后人无法复述该结论的依据，改动载体语义时易反复 | 暂缓 | 复议触发点：下次改动 `carrier` 语义时 |
| F-17 | `and init` 的 `--target` 缺省恒为 `opencode`，不探测本机宿主、也不强制显式 | `cli/src/args.ts:88`（缺省 `target: "opencode"`）；实测 2026-11-11 在 dsh-plugins 未传 `--target` 即装出整套 opencode 面（本机并无 opencode） | 新项目易装错宿主，装出「用不了」的面 | 已派发(migrate-self-host-face-to-dsh) | `migrate-self-host-face-to-dsh` |
| F-18 | 已装一个宿主后再 `init` 另一宿主会产出双声明面，触发 `declaration_root` 的「声明面分裂」fail-closed | `cli/src/commands.ts:338` 对「已安装」只 warn 后继续；`cli/src/opencode.ts:62` 声明面路径 = `<hostDir>/andops.yaml`；`declaration_root.py` split 分支 | 项目进入不可用态，且需手工删面才能恢复 | 已派发(migrate-self-host-face-to-dsh) | `migrate-self-host-face-to-dsh` |

### D3 表 schema（列语义固定，沿用报告模板「交接面固定列」纪律）

- `编号`：`F-xx`，**稳定引用键**，一次分配不复用、不重排（取消的条目留行标 `已关闭(obsolete)`）。
- `问题`：一句话缺陷陈述（≤ 60 字），不写修复方案。
- `证据（短指针）`：只写 `<file>:<lines>` 或命令/输出摘要，**不铺证据正文**（正文在 change / 报告里）。
- `影响`：一句话后果，回答「不修会怎样」。
- `状态`：`待修` / `已派发(<change>)` / `暂缓` / `已关闭(<change 或 commit>)`——四态闭集，不得自造取值；`暂缓` 行的「去向」列 [必须] 写可判定的复议触发点。
- `去向`：change 名（拟立用「（拟立）」标注）或 `暂缓` 的复议触发点。

### D4 「发现即登记」义务落到 skill 标准，而不是 norms

- 依据：`openspec/config.yaml` 的 context「产物规则归属 = 作者集」——验证报告与收口报告由 `and-feature-qualify` / `and-feature-admit` **单一能力**产出，故规则随包落各自 `references/`。
- 义务形态（两个 skill 各一条，互不复述）：「本轮发现的缺陷 [必须] 登记入 `docs/roadmap.md` §七.1（新增行或更新既有行状态）；无法入表时 [必须] 标 `暂缓` 并给复议触发点；[禁止] 仅在报告中留『实施中发现』而不给去向。」

### D5 与 openspec 的边界

本 change 只做**具体工作**（建表 + 加义务 + 版本化），问题数据本身是 `docs/` 成果物：换掉 openspec 只会丢 proposal/design/tasks 这份加工过程，表仍在。这是「不把流程记录押在可替换工具上」的直接落实。

### D6 关闭时点绑定到「去向」，不绑定到每次修复

表头三句声明（写在 §7.1 正文前）：状态是**快照**、判定与关闭以「去向」列为准、**不参与任何门禁与验收**。因此修复过程不强制实时改表；只在**去向 change 完成 / 归档**时刷新该行状态，把改表动作收敛到已有节点。

### D7 不引入机器读格式

表就是 Markdown 表格，不出 JSON/YAML 副本（避免第二事实源与守卫负担）。`F-xx` 键足以支撑人读与跨文档引用。

## Risks / Trade-offs

- [表长期漂移、无人维护] → 「发现即登记」义务在两个收口 skill 收尾时强制触发；且关闭动作绑定去向 change，改表时机与收口动作同频。
- [roadmap 体积膨胀，愿景文档被缺陷细节污染] → 一行一句 + 证据只留短指针；已关闭行在累计超过约 20 行时由后续治理折叠为「已关闭摘要」（不在本 change 实现）。
- [双事实源：表与 change tasks 各说各话] → 状态列**只允许指过去向**，表内 [禁止] 复制任务正文/方案；有冲突以去向 change 的 tasks 为准。
- [「暂缓」被当作「不做」的垃圾桶] → 四态闭集 + `暂缓` [必须] 带复议触发点（可判定的时点或事件），无触发点不得入表。
- [把缺陷写进对外愿景文档是否合适] → roadmap 已是本仓参照系且不随包分发为规则；表头声明其为内部状态快照、非路线承诺。

## Open Questions

无。落点、粒度、schema、义务归属均已定；只余写入与校验（见 `tasks.md`）。
