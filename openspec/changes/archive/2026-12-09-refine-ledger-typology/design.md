# Design

## Context

判型权威现落在 [ledger-standards.md §二](../../../skills/aind-workitem-register/references/ledger-standards.md)（四句散文）；四册册头由 `ledger.py render` 从引擎内嵌 `doc_header` 配置生成（motivation 见 proposal.md——Why）。既有约束：`openspec/` 不设 specs（`AGENTS.md` §六.9）；册头禁写 skill 名（`test_ledger_doc_header.py`，deembed-ledger-doc-header-names 交付）；M 册有独立结构校验（`check_milestone_ledger.py`）；`retired-names.yaml` 守卫 `roadmap` 词根（add-workitem-roadmap-model 即因此由「里程表/roadmap」退让为「里程碑」，记因 design.md:35）。

## Goals / Non-Goals

**Goals:**

- 四类型判据可判定化：每类型给出「硬判据集」，同批附边界案例裁决记录（可指针引用的先例）。
- 判型判定顺序确定化：登记人不再临场解释 D/M 边界。
- M 册定位词裁决落定并同步册头与标准。
- `retype` 欠账清账规则写进标准（谁在什么时机执行存量重定）。

**Non-Goals:**

- 不改台账 schema / 列结构 / 评分与派发判据（§三/§四/§八 现行正文不动，只核对 M 阶段派发指针）。
- 不做 M 册阶段字段的结构增强（「阶段」列已存在，够用）。
- 不在本 change 内执行任何 retype 写动作——执行归属见 D5，属收口侧动作。

## Decisions

**D1 判据落点：`ledger-standards.md` §二 单源，册头只留指针级摘要。**
判型是 register skill 的操作判据，作者集单一（§六.8 Q1）→ 归随包标准，不进 norms/flow。册头是投影生成面：若判据正文住 `doc_header`（引擎内嵌串）会造成「规则正文住引擎」的倒挂与双源漂移——因此册头分工句压缩为一句 + 「判据见 ledger-standards §二」指针，[禁止] 在册头复述判据集（§六.7）。Alternative（判据进 norms/flow/AGENTS-priority.md）否决：定级判据在 norms 是因为评分跨项目通用，判型是台账机制私语。

**D2 判定顺序：能力轴三分 + T 前置排他。**
判型问序固化为：① 探讨/学习/未到立项 → T；② 建设性 / 修复性事项按**能力轴**归类——**F 坏了拉回**（可指认的现状缺陷/债务，交付物是把现状拉回应然，不加能力）；**M 建新换形**（**M1 从无到有**：charter 环级能力或全新子系统，现状无承载形态；**M2 改换形态**：既有能力的承载形态转换，交付后出现新的长生命周期运行对象——常驻服务 / 引擎 / 对外接口；命中任一即 M，按阶段派发，架构裁决是第一阶段交付物）；**D 既有增改**（既有承载形态上的增量扩展——加方向 / 加功能 / 加守卫，形态不动，兜底）。典型征兆（佐证非判据）：M 类立项常伴 ≥2 互斥方案待拍板、后阶段设计依赖前阶段产物。**排除句显式入标：体量 / token / change 条数不作为判据**（AI coding 容量不定——用户口径 2026-12-08：「只要 token 足，哪有搞不定的」；同轮裁决：M/D 分界 = 对象轴「没有 / 换形态 vs 现有 / 增量」，裁决门征兆不作独立判据）。边界案例记录（先例直接入库：D-23→M（脚本→常驻服务，M2）、D-28→M 子项（执行位换承载）、D-03→M（发布环从无到有，M1）、D-30→D 裁决后重判、D-35→D（既有形态加信号）、D-41→D（权威重组，运行对象不变）、F-170→F；反例锚：converge-ledger-delivery-chain 一批 6 change = D 批非 M）。Alternative（纯枚举式「系统建设」标签 / 裁决门结构判据）否决：用户已裁判型分界取能力轴——「m 是没有或者改换形态，d 是现有或者增量修复」，不新增第五分类、不以征兆代本质。

**D2.1 T2 边界裁决（2026-12-09 用户采纳 B + 保护闸）：交付形态未定 → T。**
「方案未定」精确化为**交付形态未定**——处置存在「修（拉回应然）vs 建（新机制）」两案待裁的事项判 T（T2）；实现层面的方案未定不触发 T（怎么修已知是修，仍按 F/D）。保护闸三条：① F1 事实确凿且处置明显在「拉回应然」范围内 → 照常 F，不进 T（防 T 吞缺陷）；② 进 T 的行 [必须] 证据列留缺陷证据 + 任务文本写复议触发点（补偿 T 册无闹钟义务）；③ 形态揭晓 → retype 回 F 或升 M（编号保留）。先例表追加活案例：**F-12 → T、F-72 → T**（跨缝 ssh 修 quote vs 建统一通道待裁；无主工作固化「建流程 vs 补登记」待裁）。该裁决同时消除问序（T 最先）与实践（F-12/72 曾判 F+暂缓）的潜在矛盾——存量两行由收口轮 retype 对齐。

**D3 M 定位词：保持「里程碑」，「里程表」标为退役旧词。**
复名「路线图」撞 `roadmap` 退役名约束（需动 retired-names.yaml + 全量改语），收益纯命名、零能力；「系统规划」等新词与 charter 五环语言脱节。决定：行名保持 `里程碑`（编号 M-xx 已分发且稳定），两处补定位——① `doc_header` M 册句强化「路线图层级」措辞（现文已有，核对后保留）；② `AGENTS-glossary.md` 增「里程碑（M 册）」条目并记命名史一句（历史词「里程表 / roadmap」，add-workitem-roadmap-model 因退役名约束改名——正是「里程表这个描述不对」困惑的根源）。**裁决已确认（2026-12-09 用户拍板）：判据定稿 + 保持「里程碑」、明确不叫「里程表」——glossary 注记将「里程表」标为退役旧词。**

**D4 册头同步机制：ledger.py 改写 + render 重渲染四册，落成 master 侧独立提交（deembed D2 先例序列）。**
判据摘要句更新 `ledger.py` 三册 `doc_header`（D/M/T；F 册头本无判型句）；勘察结论：四 checker 只断言列结构、不触册头文本，唯一守卫 = `test_ledger_doc_header.py`（禁 skill 名与旧名 token → 册头用泛称「登记 skill / 台账操作标准」，[禁止] 具体名）。**落库通道（先例强制）**：四册投影 md 被 `closeout_eligibility` 按路径禁止经 feature 分支承载——故 ledger.py 改写 + `render` 四册 + precommit / 守卫 / 三 checker 绿后，**同一次 master 侧独立提交**落库（实现：`74c29e37`，推送对拍计数 0）；feature 分支还原本地 ledger.py 改动并 rebase 到该提交，不承载 ledger.py / 投影差异。弃「feature 承载 + 合并后补渲染」：合并后到补渲染之间 master 必红（投影 ≠ render）、分支质检先红——全量套件实测验证（对拍用例 `test_repo_backlog_passes` 在承载态红、rebase 后绿）。`.dsh/skills/` 装配副本与 `skills/` 正本同批同改，SHA256 对拍零漂移。

**D5 retype 欠账归属：标准合入后、本 change 归档前，收口轮顺手执行。**
retype 是 master 侧登记动作（append 事件即提交），不是开发工作，无需 change 承载——随收口轮执行四笔：D-23→M-23（子项 D-28、阶段草案三段）、D-03→M-03（子项 D-04/D-05，保持暂缓与复议点）、**F-12→T、F-72→T**（交付形态未定，缺陷证据随行、复议触发点写进任务文本）。D-27 遗留的「待重定类型」已随其关闭清账（close 事件在流），与本次无交叉，记因一句即可。Alternative（另批派发）否决：登记动作不值得一个迭代。

## Risks / Trade-offs

- [判据过严漏捕 / 过松误捕] → 边界案例裁决记录随标准留痕；判型争议走 `retype` 可逆（编号保留），错判成本可控。
- [册头摘要与标准正文漂移] → 册头只留一句 + 指针（D1），正文单源标准；render 后 grep 对拍任务化。
- [checker / 守卫对册头有隐性断言] → D4 的守卫复跑清单前置到改动前先读断言面（tasks 首项）。
- [`.dsh` 副本漂移] → 正本副本同批改 + 对拍断言（已有 F-147 类先例教训）。
- [M 首行落成后 dispatch-plan 语义未验证] → 收口验证项：重跑 `dispatch-plan`，断言 M 行按「阶段」出候选且 `rejected` 理由不变。

## Migration Plan

标准与引擎串随 feature 分支一次合入（qualify 收口）→ master 侧收口轮执行 retype 两笔（独立提交）→ `dispatch-plan` 复跑验证 → M 册路线图视图生效。回滚：retype 可逆（retype 回 D），标准文本 git 还原即回滚。

## Open Questions

无——M 定位词已裁决（D3，2026-12-09 确认）。
