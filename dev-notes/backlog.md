# 需求台账

- 定位：对内、常驻、活的**需求池 + 全生命周期履历**台账；**不参与准出 / 准入门禁**；立项材料 `docs/charter.md` 只留项目定位与双指针（需求 / 问题均不入 charter）。
- **登记判据**：本册收「既有增改」——既有承载形态上的增量扩展（加方向 / 加功能 / 加守卫），一批 change 立项时可一次全部定义；四册判型问序（T→F→M→D）与硬判据、边界先例见 `ledger-standards.md` §二（单源）。是否需要修改立项材料是需求与任务的分界。
- **单写者**：[禁止] 在 feature worktree 修改本文件；feature / 会话侧先记「实施发现 + 待登记清单」，master 侧（人驱动或收口 skill 顺手）统一登记、派发、关闭。
- 状态闭集：`待立项` / `已立项(<change>)` / `暂缓`；`暂缓` [必须] 写可判定的复议触发点。终态移入「已交付 / 已拒绝（索引）」段：`已交付(<change>)` / `已拒绝`（[必须] 含理由）。
- 编号 `D-xx` 稳定、不复用、不重排；登记前先查重（同方向合并）。与 `R-x`（迭代内细化，每迭代重起）、`F-xx`（问题台账）三套编号各管一层。
- 定级：按 `norms/flow/AGENTS-priority.md` §七 台账需求行记法——开放表「评分」列写原子记法 `总分 [D1,D2,D3,D4,D5]`（checker 断言），「证据（短指针）」列只放证据指针与一句话理由；档位语义：台账需求 P0 = 下次立项优先。校准锚 = `openspec/changes/archive/2026-11-12-declare-priority-rules/design.md` §D9 需求样例。
- 首批 `D-01..D-05` 取数自立项材料 §六「半建 / 未建」清单（2026-11-12 迁出登记）。
- 关闭：移入「已交付 / 已拒绝（索引）」一行，完整证据与决策留在关闭它的 change / 报告。
- 本文件为只读投影：由 `ledger.py render` 从 `dev-notes/ledger/events/` 事件流生成，事实修改走 `ledger.py append`（[禁止] 直接编辑本文件——checker 以投影对拍守卫）。

## 开放需求

| 编号 | 需求 | 证据（短指针） | 影响 | 评分 | 优先级 | 状态 | 去向 |
|---|---|---|---|---|---|---|---|
| D-52 | `aind update` 固化机制：升级前固化目标项目安装面未提交现场 + 升级后固化升级产物（可选自动提交档，范围限安装面 `.opencode` / `.dsh` / `AGENTS.md`，固定提交前缀如 `chore(aindops):`，默认 commit 不 push）；立项裁决四件 = ① 固化时机（升级前 / 升级后 / 组合档）、② 固化范围边界（仅安装面 / 全部未提交内容）、③ 目标检出分支非 master 时提交纪律（只警告 / 照提交）、④ push 档位（默认不 push / 显式 --push） | `cli/dist/commands.js:505-508`（单项目 update：目标安装面 dirty 仅警告「CLI 不会执行 git commit / push」，不固化不跳过、继续 apply）、`:833-836`（--all 同款）、`cli/dist/git.js`（`checkTargetDirty` 只查 `.opencode` + `AGENTS.md` 两面）；2026-12-11 探讨（admit 后自动 update all 需求溯源）；查重：与 M-03 同域不同对象（M-03 = 发布环立项，本条 = update CLI 机制面，可独立交付）；accept 2026-12-11 受理（Q1 证据在 cli/ 实现面、Q3 指针可指认、Q4 无同源开放行；Q2 人判：自动 commit 固化属安装器机制面，不触碰 charter §二产品组织原则，无理念冲突）；定维：D1=3（每次 update 后需人工到各登记项目补提交，升级 diff 与本地改动混区不可复核）、D2=3（手动批量约周频，上次 2026-12-05）、D3=3（机制做错 = 错误提交卷入本地内容，git revert 可还原）、D4=2（解锁 M-03 发布环 deploy 动作语义完整一项）、D5=4（一个口径确认点：提交信息与固化范围边界，其余可机械验收） | 升级产物与目标项目未提交内容混在同一工作区：升级 diff 不可审计、前后状态不可区分；每次 update --all 后登记项目留 dirty 尾巴需人工逐项提交；下次 update 重复同一警告，永不收敛 | 59 [3,3,3,2,4] | P1 | 已立项(add-update-solidify-option) | 承接: 2026.12.13-open-ledger-sweep/open-ledger-sweep/feature/open-ledger-sweep；落地计划（原拟立）：`add-update-solidify-option`（拟立；裁决四件见「需求」列；与 M-03 发布环 deploy 动作衔接——本条先交付机制，发布环立项时消费） |
| D-53 | 变更-文档映射表（AGENTS-docs-flow §二）补「skill 增删」行：skill 新增 / 退役 / 重命名的文档映射落点（`docs/reference/skill-map.md` 与 `docs/reference/mode-matrix.md` 投影 + `norms/core/retired-names.yaml` 登记）；立项裁决 = 行内容与判断关键词、映射目标、与纯内部豁免声明及既有投影权威条款（AGENTS-skill.md:104 唯一投影）的分工衔接 | `norms/flow/AGENTS-docs-flow.md:57-68`（映射表十行无 skill 面）；`docs/reference/skill-map.md`、`docs/reference/mode-matrix.md`（实际承载投影的两文件）；实例 = 迭代 add-project-audit-system（审计 skill 9→2：skill-map / mode-matrix 更新靠 tasks 显式列项、映射表零触发）；报告 `dev-notes/analysis/2026.12.11-project-audit/README.md`（Q-1）；查重：D-41（已交付）对象为模板权威落点，本条对象为变更映射覆盖面，不同源 | skill 增删类迭代的文档同步靠 tasks 人工列项，映射表兜底为零；漏列时 propose / archive 两阶段的映射校验均不命中，投影漂移只能靠下一轮审计发现 | 35 [2,2,1,1,3] | P2 | 已立项(add-skill-lifecycle-doc-mapping) | 承接: 2026.12.13-open-ledger-sweep/open-ledger-sweep/feature/open-ledger-sweep；落地计划（原拟立）：`add-skill-lifecycle-doc-mapping`（拟立；映射表补 skill 增删行 + 豁免口径裁决；源 = 审计检查 D3 二轮；accept 2026-12-11 机械建议暂缓（Q1 证据在 norms/ 面），否决改受理：先例同 F-207 口径（规范 / 文档面缺陷的修复落点在 norms/，台账受理面含规范域）；Q2 人判：无理念冲突） |



## 已交付 / 已拒绝（索引）

| 编号 | 结果 | 一句话 | 依据（change / 理由） | 日期 |
|---|---|---|---|---|
| D-07 | 已交付 | 会话归档改为宿主工具通道直驱：admit / tidy 经 `archive_session` 归档（带 `wait_cleanup_ms`、cleanup 四态如实入报告）、discard 经逐对象授权 `delete_session`；工具缺失回退宿主 UI 并记 `blocked-host`，工作树删除前置不再是无通道死锁 | wire-session-ops（归档 2026-11-16-wire-session-ops，merge 6ac3b12e；收口报告 20261116-130618） | 2026-11-16 |
| D-09 | 已交付 | 循环拓扑单一权威：五环八项判据（`reference/loops.md`）+ 五类对象登记（`reference/objects.md`）交付「一处可引」的边界 / 终态 / 记录落点 | redefine-product-theme（归档 2026-11-17-redefine-product-theme；charter §六语义边界退役 5 线 / 8 缝 / 3 外环 / 9 单元旧词汇） | 2026-11-18 |
| D-14 | 已拒绝 | 产品定义修订（AI-native 理念定义句）被 3.0 反向裁决；环 / 迭代多义已由语义边界表交付 | redefine-product-theme（charter 3.0 §二「AI 是环中的执行者，不是产品的组织原则」+ §六旧说法映射表）；理由：AI-native 不作产品组织原则，产品身份由「活动闭环」承载，原提案定义句被取代 | 2026-11-18 |
| D-06 | 已拒绝 | 所有 skill 单 mode 化与 3.x 类型定案相反 | redefine-product-theme（`docs/technical/mode-system.md` §二「同一 skill 可同时有 flow 与 capability mode」）；理由（2026-11-18 修订：原引「类型属于 mode 不属于 skill」句已由 retire-skill-type-doctrine 撤除，拒绝理由改记**成本侧**）——全拆 27 skill 增益为负：命令面膨胀、契约重复、跨进程交接成本；3.x 以 mode 级声明 + checker 消解命令面问题（2.x D3 同向裁决不拆）；改判：D-20（split-skills-single-mode，2026-11-19 交付一 mode 一 skill 拆包 17→28），本行 2026-11-18 成本侧裁决被交付事实证伪——反转链经 change ledger-reversal-linkage 终态注记通道补写（2026-12-13） | 2026-11-18 |
| D-01 | 已交付 | 需求环节生产者：迭代 `requirements.md` 的 AI 直产落地（`and-iteration-draft` 从 change 工件派生三件套草案，人只确认分层表态） | add-iteration-draft（归档 2026-11-19-add-iteration-draft，合并 8c60c337；任务 3.1 记「已立项」，同轮归档按 ledger-contract §三 关闭复核） | 2026-11-19 |
| D-02 | 已交付 | 方案环节生产者：迭代 `design.md` 缺生产者补齐（同 `and-iteration-draft` 三件套派生） | add-iteration-draft（归档 2026-11-19-add-iteration-draft，合并 8c60c337；关闭复核同 D-01） | 2026-11-19 |
| D-13 | 已交付 | 三件套起草能力：change 工件 + diff 派生 requirements / design / test-plan 草案，分层表态为唯一人确认点（植入点取 C） | add-iteration-draft（归档 2026-11-19-add-iteration-draft，合并 8c60c337） | 2026-11-19 |
| D-20 | 已交付 | skill 粒度：一 mode 一 skill 拆包落地（17 → 28，含对偶 `inspect` 拆分、`act` 下沉、占位桩删除） | split-skills-single-mode（归档 2026-11-19-split-skills-single-mode，合并 8c60c337）；改判来源：D-06（2026-11-18 成本侧拒绝，被本行交付证伪）——反转链经 change ledger-reversal-linkage 终态注记通道补写（2026-12-13） | 2026-11-19 |
| D-21 | 已交付 | `norms/AGENTS-article.md` 增「人读面声音」条款（三类负向指纹正反判据 + 修辞豁免边界）+ §4.2 清单一项；存量 42 篇基线校验作 follow-up | add-article-human-voice-clause（归档 `openspec/changes/archive/2026-11-21-add-article-human-voice-clause`，merge 83e850a4） | 2026-11-21 |
| D-24 | 已交付 | `worktree_inventory.py` 增 `--only` / `--item` / `--since` 范围过滤 + 索引落盘 / 摘要 stdout / 按对象读的分片输出，既有参数与全量 stdout 形态兼容 | scope-and-shard-inventory-output（归档 `openspec/changes/archive/2026-11-21-scope-and-shard-inventory-output`，merge 768d7283） | 2026-11-21 |
| D-11 | 已交付 | 查询 / 派发吞吐动词面落地：`query`（台账 / 状态 / 领域 / 优先级 / 评分过滤，JSON 输出）+ `stats`（开放数 / 净增 / 在途 / 派发链）+ 派发面改由 dispatch 事件派生在途集 | ledger-query-dispatch（归档 `openspec/changes/archive/2026-11-21-ledger-query-dispatch`，merge 61bbff10） | 2026-11-21 |
| D-12 | 已交付 | 台账写动作一律经 `append` 即提交（committer = ledger CLI），提交失败自动回退事件行；单独调用不再留未提交改动 | ledger-event-store（归档 `openspec/changes/archive/2026-11-21-ledger-event-store`，merge 61bbff10） | 2026-11-21 |
| D-15 | 已交付 | 受理判定 `accept` 产出受理 / 合并 / 拒绝 / 暂缓四态 finding，`lineage` 承载复发计数（close 带 resolution、reopen 计数 +1），问题侧「已拒绝」落点与索引段落地 | ledger-query-dispatch（归档 `openspec/changes/archive/2026-11-21-ledger-query-dispatch`，merge 61bbff10） | 2026-11-21 |
| D-26 | 已交付 | raw 证据外置 `~/.andops/evidence/` + 仓内 `dev-notes/raw/manifest.jsonl` 记 sha256 / 原路径 / 字节量 + 四分项体积预算软线（治理报告机械测量，超线记台账不阻断）；tasks 11/13，4.4 基线句与 5.2 下一治理轮实测经人判按 archive 结转 | repo-volume-budget（归档 `openspec/changes/archive/2026-11-21-repo-volume-budget`，merge 61bbff10） | 2026-11-21 |
| D-27 | 已交付 | 台账系统化落地：仓内 append-only JSONL 事件源 + 生成式 md 只读投影 + 查询 / 派发 / 受理动词面 + 体积预算软监控；三 change 同批归档（ledger-event-store 主体，ledger-query-dispatch / repo-volume-budget 拆分交付） | ledger-event-store（归档 `openspec/changes/archive/2026-11-21-ledger-event-store`，merge 61bbff10；拆分为 ledger-query-dispatch / repo-volume-budget） | 2026-11-21 |
| D-31 | 已交付 | 环境环治理语义与宿主原生能力的边界显式重划落地：宿主边界表 host-boundary.md 交付「谁管什么」归属判据（动作级划线 + 三件套表头法默认值 + 触达区 6 行与非触达区 23 行零例外 + 能力槽位消费映射） | demarcate-host-native-boundary（归档 openspec/changes/archive/2026-11-23-demarcate-host-native-boundary/，merge 0b675ddb） | 2026-11-23 |
| D-29 | 已交付 | M/D/F 对象模型与里程碑册交付（M 重定 6 条交接待办） | add-workitem-roadmap-model；merge ae384296；归档 openspec/changes/archive/2026-11-25-add-workitem-roadmap-model；M 重定 6 条（D-03/04/05/23/30/33）master 侧交接待办未执行，去向见迭代 README「交接待办」；关闭日 2026-11-25 | 2026-11-25 |
| D-32 | 已交付 | 批次派发并行判据交付（触碰面冲突矩阵 + dispatch 并行元数据） | add-dispatch-parallel-criteria；merge ae384296；归档 openspec/changes/archive/2026-11-25-add-dispatch-parallel-criteria；关闭日 2026-11-25 | 2026-11-25 |
| D-37 | 已交付 | T 任务册与 retype 事件类型交付（T 重定 3 条交接待办） | add-task-workitem-type；merge ae384296；归档 openspec/changes/archive/2026-11-25-add-task-workitem-type；T 重定 3 条（D-34/35/36）交接待办未执行，去向见迭代 README「待交接」；关闭日 2026-11-25 | 2026-11-25 |
| D-33 | 已交付 | 规范类四层归属模型成文（内核 / 流程 / 默认值 / 项目扩展），作为通用性分层前置锚 | align-norm-tiers；merge bd1bc6f3ef30a71a5c67837f3bb591c3493b8332；归档 openspec/changes/archive/2026-11-25-align-norm-tiers；根 AGENTS.md §二 四层表锚；关闭日 2026-11-25 | 2026-11-25 |
| D-16 | 已交付 | 已交付：非程序改动短路测试与环境链（skip-tests-for-non-program） | skip-tests-for-non-program（归档 openspec/changes/archive/2026-11-28-skip-tests-for-non-program，merge d7ab04f2e716ca704640ded8d065d697851262f6） | 2026-11-28 |
| D-17 | 已交付 | 已交付：admit T2 同树短路 / 覆盖口径（skip-tests-for-non-program） | skip-tests-for-non-program（归档 openspec/changes/archive/2026-11-28-skip-tests-for-non-program，merge d7ab04f2e716ca704640ded8d065d697851262f6） | 2026-11-28 |
| D-18 | 已交付 | 已交付：准入三件套语义复判指纹承继（skip-tests-for-non-program） | skip-tests-for-non-program（归档 openspec/changes/archive/2026-11-28-skip-tests-for-non-program，merge d7ab04f2e716ca704640ded8d065d697851262f6） | 2026-11-28 |
| D-40 | 已交付 | 已交付：§3.10 代码引用可定位两形态（地址式 / 嵌入式）+ 机械候选 / llm 分层判据（add-article-code-ref-addressability） | add-article-code-ref-addressability（归档 openspec/changes/archive/2026-11-29-add-article-code-ref-addressability，merge 0a872c4e887a110a94b9a510cffbf85d017ec321） | 2026-11-29 |
| D-42 | 已交付 | 已交付：articles 产物形态 / 系列索引义务 / 存量豁免闭集与命名纪律（unify-articles-product-shape） | unify-articles-product-shape（归档 openspec/changes/archive/2026-11-29-unify-articles-product-shape，merge 0a872c4e887a110a94b9a510cffbf85d017ec321） | 2026-11-29 |
| D-25 | 已拒绝 | 原批次放弃：拆分计量→D-44 / 自有预算→D-45；本批未产出，worktree 回收 | 理由：原批 2026.11.30-budget-and-slim-skill-context（dispatch 60d4c07d）未产出任何 change 工件，按原 Why 验收拿不出数；拆分承接 D-44（计量）/ D-45（自有预算）；分析报告 dev-notes/analysis/20261130-token-cost-anatomy/README.md | 2026-11-30 |
| D-19 | 已交付 | 会话回收触发面（宿主定时 + 会话面增量轮 + reclaim_trigger 声明） | change add-session-reclaim-trigger @ merge 2f1fdc71；归档 openspec/changes/archive/2026-12-06-add-session-reclaim-trigger/ | 2026-12-07 |
| D-22 | 已交付 | 在途迭代主动废弃（aind-feature-abandon + phase abandon） | change add-iteration-abandon-skill @ merge 2f1fdc71；归档 openspec/changes/archive/2026-12-06-add-iteration-abandon-skill/ | 2026-12-07 |
| D-10 | 已交付 | worktree-audit 收敛为在途价值看板单产品 | change converge-audit-value-board（merge 07dce31e1938074d286f85a35e8c5be10441a723；归档 openspec/changes/archive/2026-12-08-converge-audit-value-board/） | 2026-12-08 |
| D-44 | 已交付 | DSH 会话日志派生上下文成本账（V0 基线 + 口径） | change derive-context-cost-ledger（merge 07dce31e1938074d286f85a35e8c5be10441a723；归档 openspec/changes/archive/2026-12-08-derive-context-cost-ledger/） | 2026-12-08 |
| D-46 | 已交付 | 活动闭环运营度量观测面（V0 基线 + 口径） | change derive-loop-ops-metrics（merge 07dce31e1938074d286f85a35e8c5be10441a723；归档 openspec/changes/archive/2026-12-08-derive-loop-ops-metrics/） | 2026-12-08 |
| D-47 | 已交付 | 目标机 AINDops 根收敛（新根 ~/.aindops 迁移 + 旧根别名兼容） | change unify-andops-home-root（merge 07dce31e1938074d286f85a35e8c5be10441a723；归档 openspec/changes/archive/2026-12-08-unify-andops-home-root/） | 2026-12-08 |
| D-50 | 已交付 | 台账四册判型标准可操作化（ledger-standards §二 能力轴判据 T→F→M→D + 边界先例表 + retype 清账规则 §2.0.1 + T2 边界裁决（交付形态未定 → T）+ glossary「里程碑台账」命名史注记 + register SKILL 判型口径四类型化） | change refine-ledger-typology（merge 433a679a9bbd4b4e225e52e05f43c9cbe5091f98；归档 openspec/changes/archive/2026-12-09-refine-ledger-typology）；存量 retype 首笔四笔（D-23→M-23、D-03→M-03、F-12→T-12、F-72→T-72）已于本轮收口顺手执行（§2.0.1） | 2026-12-09 |
| D-38 | 已拒绝 | 派发直出可并行批次计划（未实施，放弃） | 拒绝理由：承接批次 2026.12.05-converge-ledger-delivery-chain 失效（merge e302ecee 仅含证据件，落地计划 change streamline-dispatch-batch-plan 从未 propose）；经人裁决 2026-12-09 放弃，如需重启另行登记 | 2026-12-09 |
| D-39 | 已拒绝 | 独立切树 skill（未实施，放弃；aind-worktree-switch 未落地） | 拒绝理由：承接批次 2026.12.05-converge-ledger-delivery-chain 失效（merge e302ecee 仅含证据件，change 工件从未 propose；skills/aind-worktree-switch 不存在）；经人裁决 2026-12-09 放弃，如需重启另行登记 | 2026-12-09 |
| D-08 | 已交付 | 已交付：规范词表收敛：区分「程序构建 / 镜像构建 / 测试前置」三语义 | change `disambiguate-carrier-term`（归档 `openspec/changes/archive/2026-12-10-disambiguate-carrier-term`；merge `5c21d1f697a3802e8619d1ae1d3c1c5f87e4e820` / 迭代 2026.12.09-naming-term-convergence） | 2026-12-10 |
| D-48 | 已交付 | 已交付：AGENTS-article.md §3.10 增「全文级仓库定位声明」条款：文章可设一处全文级声明（文首或文末，列出全文行号引用所涉仓库的地址与版本 as-of，并声明覆盖范围） | change `add-repo-pin-declaration-clause`（归档 `openspec/changes/archive/2026-12-10-add-repo-pin-declaration-clause`；merge `5c21d1f697a3802e8619d1ae1d3c1c5f87e4e820` / 迭代 2026.12.09-naming-term-convergence） | 2026-12-10 |
| D-34 | 已交付 | 已交付：根 AGENTS.md §六 元规则按自身 Q2 注入阶梯下沉：逐条审计十条元规则 + 家族表 + 准入三问的注入档位——违反代价高（需硬保证）保留摘要常驻 | change `audit-norm-meta-injection`（归档 `openspec/changes/archive/2026-12-10-audit-norm-meta-injection`；merge `a05121a847b6de787520c03bcfc36ddb0b74bc1c` / 迭代 2026.12.09-admission-trigger-signals） | 2026-12-10 |
| D-35 | 已交付 | 已交付：触发层条件加载补机械信号：§二 触发层 6 文件的加载条件（articles/ 产物、飞书链接、openspec 操作、skills/ 修改、deploy/ 修改、登记定级动作）现仅靠 AI 自觉读路由表执行，Q2 阶梯「代价中等 → 钩子表检查」只覆盖 openspec 流程内检查点 | change `add-trigger-mechanical-signals`（归档 `openspec/changes/archive/2026-12-10-add-trigger-mechanical-signals`；merge `a05121a847b6de787520c03bcfc36ddb0b74bc1c` / 迭代 2026.12.09-admission-trigger-signals） | 2026-12-10 |
| D-30 | 已交付 | host 端口对照 AAIF 标准化重估：Agent Skills（SKILL.md 标准）已于 2026-10-22 由 Anthropic 捐入 Linux | change=reassess-host-port-aaif；merge=bef11ac6；归档=openspec\changes\archive\2026-12-10-reassess-host-port-aaif | 2026-12-10 |
| D-41 | 已交付 | 模版与规范分离——模版回归纯填空骨架（AI 照抄生成实例 + 门禁机械读取），结构权威 / 契约小节 / 判据收敛到规范侧单源；范围含 skill 报告模版（g | change=separate-templates-from-norms；merge=bef11ac6；归档=openspec\changes\archive\2026-12-10-separate-templates-from-norms | 2026-12-10 |
| D-43 | 已交付 | 产品命名重裁：`AndOps` 与展开式「AI native for DevOps」的取词关系观感差，且该取词会把 1.3 已撤下的 AI-native 身份叙 | change=reanchor-product-name；merge=bef11ac6；归档=openspec\changes\archive\2026-12-10-reanchor-product-name | 2026-12-10 |
| D-45 | 已交付 | AndOps 自有 28 个 skill 加加载面预算与 checker——SKILL.md ≤3KB、description ≤200 字、reference | change=budget-own-skill-surface；merge=bef11ac6；归档=openspec\changes\archive\2026-12-10-budget-own-skill-surface | 2026-12-10 |
| D-49 | 已交付 | `norms/agents-defaults.yaml` layout 段补 `local_private` 条目——`.local/` 私有学习面兜底默认 + | change=add-local-private-layout-default；merge=bef11ac6；归档=openspec\changes\archive\2026-12-10-add-local-private-layout-default | 2026-12-10 |
| D-51 | 已交付 | 台账条目前置复效与颗粒度约束——三面收束：① 「证据（短指针）」列无形态约束、登记 checker 无断言，台账结论不可机械复核（实测 233 条开放行中 19 | change=harden-ledger-entry-freshness；merge=bef11ac6；归档=openspec\changes\archive\2026-12-10-harden-ledger-entry-freshness | 2026-12-10 |


**最后更新**：2026-12-13
**版本**：e719
