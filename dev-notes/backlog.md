# 需求台账

- 定位：对内、常驻、活的**需求池 + 全生命周期履历**台账；**不参与准出 / 准入门禁**；立项材料 `docs/charter.md` 只留项目定位与双指针（需求 / 问题均不入 charter）。
- **登记判据**：现状不对（缺陷 / 债务）= 问题，去 `dev-notes/issues.md`；方向 / 能力缺失 = 需求，进本表；是否需要修改立项材料是需求与（将来）任务的分界。
- **单写者**：[禁止] 在 feature worktree 修改本文件；feature / 会话侧先记「实施发现 + 待登记清单」，master 侧（人驱动或收口 skill 顺手）统一登记、派发、关闭。
- 状态闭集：`待立项` / `已立项(<change>)` / `暂缓`；`暂缓` [必须] 写可判定的复议触发点。终态移入「已交付 / 已拒绝（索引）」段：`已交付(<change>)` / `已拒绝`（[必须] 含理由）。
- 编号 `D-xx` 稳定、不复用、不重排；登记前先查重（同方向合并）。与 `R-x`（迭代内细化，每迭代重起）、`F-xx`（问题台账）三套编号各管一层。
- 定级：按 `norms/AGENTS-priority.md` §七 台账需求行记法——开放表「评分」列写原子记法 `总分 [D1,D2,D3,D4,D5]`（checker 断言），「证据（短指针）」列只放证据指针与一句话理由；档位语义：台账需求 P0 = 下次立项优先。校准锚 = `openspec/changes/archive/2026-11-12-declare-priority-rules/design.md` §D9 需求样例。
- 首批 `D-01..D-05` 取数自立项材料 §六「半建 / 未建」清单（2026-11-12 迁出登记）。
- 关闭：移入「已交付 / 已拒绝（索引）」一行，完整证据与决策留在关闭它的 change / 报告。

## 开放需求

| 编号 | 需求 | 证据（短指针） | 影响 | 评分 | 优先级 | 状态 | 去向 |
|---|---|---|---|---|---|---|---|
| D-01 | 需求环节生产者（规范 + skill）：迭代 `requirements.md` 缺 AI 依据模板直产的生产者 | `docs/charter.md` §六「半建」；D1=3 每次立项人工补一步、D2=4 每迭代、D3=1 只误导判断、D4=3 解锁方案生产者、D5=2 需设计决策 | 立项前置手工、需求结构漂移无守卫 | 55 [3,4,1,3,2] | P1 | 待立项 | 未立项（与 D-13 同源，立项时合并裁决） |
| D-02 | 方案环节生产者 skill：迭代 `design.md` 缺生产者 | `docs/charter.md` §六「半建」；D1=3 同上、D2=4 每迭代、D3=1 只误导判断、D4=2 弱解锁测试计划、D5=2 需设计决策 | 立项前置手工、方案结构漂移无守卫 | 52 [3,4,1,2,2] | P1 | 待立项 | 未立项（与 D-13 同源，立项时合并裁决） |
| D-03 | 发布能力：`and-version-release` 实现（版本 / tag / 发布流水线） | `docs/charter.md` §六「未建」（现为占位桩）；D1=2 能力空缺、D2=2 发版低频、D3=3 发布错误可由 git 还原、D4=2 解锁生产部署前提、D5=1 发布需人工授权 | 交付止于测试机，发布全手工 | 42 [2,2,3,2,1] | P2 | 待立项 | 未立项 |
| D-04 | 生产部署：审批 / 回滚 / 生产密钥 / 高可用 | `docs/charter.md` §六「未建」；D1=2 能力空缺、D2=1 尚无生产、D3=5 生产破坏不可还原、D4=1 不解锁他项、D5=0 需外部条件 | 无生产部署能力 | 40 [2,1,5,1,0] | P2 | 待立项 | 未立项 |
| D-05 | 运维 + 运营：监控 / 事故 / 运营 | `docs/charter.md` §六「未建」；D1=2 能力空缺、D2=2 低频、D3=4 生产事故需重跑还原、D4=1 不解锁他项、D5=0 需外部条件 | 无生产运维能力 | 41 [2,2,4,1,0] | P2 | 待立项 | 未立项 |
| D-06 | 所有 skill 单 mode 化：当前 17 skill / 28 mode，全拆约 27 skill；或建 mode 预算（>3 触发对象复核，不自动拆） | W6 归档 proposal `:7`、`:47`；当前 `docs/reference/mode-matrix.md` 17 skill；2.x D3 明确“不拆 machine-manage / env-ready（拆只增命令面）”；与 2.x D3 冲突 | 方向性重构；无在途 change；D1=2 记录/口径、D2=1 一次性、D3=1 只误导判断、D4=1 仅自身、D5=2 需设计决策 | 28 [2,1,1,1,2] | P2 | 待立项 | 未立项 |
| D-08 | 规范升级：区分「程序构建 / 镜像构建 / 测试前置」三语义，并把多节点演进拆成两条独立线（测试载体 vs 构建机拓扑）；明确「构建引擎不因集群多节点而必然进 k8s」 | `skills/_shared/references/verification-pipeline.md:22`（`build` = 构建生产镜像）vs `deploy/README.md:42` + `cli/test/args.test.mjs:1`（`npm run build` 是测试前置、产物就地不出 Job）；`norms/AGENTS-deploy.md:39`（`buildkitd` 属平台服务）；`openspec/changes/archive/2026-10-25-add-deploy-domain/design.md:25`（hostPath 单节点限制）；`.dsh/machines/101.env:17`（`BUILD_HOST` 与 `HOST` 分离）；D1=2 同词两义、D2=1 本会话复现一次、D3=1 可 git 还原、D4=3 解锁两条决策线、D5=2 改规范正文消费方 ≥3 | 同一 `build` 词在 Mode A（无镜像，如本仓 CLI）/ Mode B（镜像化）指两件不同的事，构建路线讨论口径漂移；多节点压力被误归到 buildkit，实际落在 hostPath 测试载体 | 34 [2,1,1,3,2] | P2 | 待立项 | 未立项 |
| D-09 | 循环拓扑单一权威图：5 线/8 缝已有，但 3 外环（交付/环境/治理）+ 9 单元（qualify/admit/audit/tidy/discard/ledger 等）的边界、终态输出、记录落点、阶段锚点分散在各 skill/标准/线文档，无一处可引 | `docs/architecture/system-model.md:28-33`（5 线）、`docs/architecture/lines/delivery.md:9-14` / `environment.md:9-14` / `governance.md:9-14`（各线状态链）；本次盘点（3 活实例 / 2 断头） | 每次审计/主题收敛都要重新推导拓扑；同一对象在不同文档叫法不一，主题句难收敛 | 53 [3,3,1,4,2] | P1 | 待立项 | `map-closeout-loops`（拟立） |
| D-10 | and-worktree-audit 收敛为「在途价值看板」单产品：结论页只答「什么还在途、值不值得、下一步」；E1-E4/ns/镜像残留移附录或交 tidy 自跑；「有价值」与四象限含「不值得」的措辞冲突需裁决 | `skills/and-worktree-audit/SKILL.md:30-35`（在途+残留扩面双产品）、`skills/and-worktree-audit/references/audit-standards.md:9-13`（在途定义）/ `:173-189`（结论页含残留清单与四象限）、`docs/architecture/lines/environment.md:27-37`（盘点单源契约） | 主题稀释：5 秒结论页混入对账；主题句与四象限自相矛盾；tidy 的盘点单源契约悬空 | 49 [2,4,1,3,2] | P2 | 待立项 | `converge-audit-value-board`（拟立） |
| D-11 | 台账派发/关闭吞吐机制：42 条开口 F（34 待修/2 已派发/6 暂缓）、7 条 D 全部待立项；「已派发」只是状态值，无派发动作/节奏/上限；开口净增长 | `dev-notes/issues.md:15-56`（42 条开口）、`dev-notes/backlog.md:16-22`（7 条待立项）、`skills/and-workitem-ledger/SKILL.md:29-31`（无 dispatch mode）、`norms/AGENTS-priority.md:98-101`（在途不进分） | 台账只进不出；记录环吞吐被交付环卡住；下一批取数总在旧项里打转 | 59 [3,5,1,2,3] | P1 | 待立项 | `schedule-ledger-dispatch`（拟立） |
| D-12 | and-workitem-ledger 增提交/推送义务或明确提交 owner：单独调用（register/grade/close）后台账改动必须落 master；明确 committer（skill 自动提交 / 调用方提交 / 人提交）、提交时机与推送判据；未提交行可被 reset/checkout 丢失，只能按报告重登记 | `dev-notes/issues.md` F-76（问题侧同源；51 [2,4,1,3,3] P1）、`skills/and-workitem-ledger/SKILL.md:41-54`（义务止于登记结果输出）、`skills/and-workitem-ledger/references/ledger-standards.md:21-41`（无提交步）、`skills/_shared/references/ledger-contract.md:15-24`（无提交义务）、`norms/AGENTS-docs.md:140`（只写「可由 admit/tidy/discard 直接更新」）、`eb82b1bc`（本轮人工补提交，证明缺口） | 单独调用后台账不落库；未提交行可丢；单写者无 committer；需人工记得提交 | 51 [2,4,1,3,3] | P1 | 待立项 | `commit-ledger-writes`（拟立） |
| D-13 | 迭代三件套起草能力（requirements / design / test-plan）：缺件时由能力从 change 工件（proposal / design / tasks）与 diff 派生三件套草案，人只确认分层表态；植入点候选 A 独立生产者 skill / B 准出前置门禁自动补 / C 能力化起草 + 钩子（推荐 C） | `openspec/changes/archive/2026-11-05-institute-iteration-doc-triad/proposal.md:5`（「规范声明了产出，流程没有任何环节负责产出」）、`design.md:17`（产出时机不钉死，门禁只认时刻快照）；`dev-notes/backlog.md:16-17`（D-01 / D-02 同源缺口）；`skills/_shared/worktree_merge_check.py:56-59`（`docs_triad` 只判存在 + 互引，不判谁产出）；D1=3 每次迭代人工补三件套、D2=4 每迭代、D3=1 只误导判断、D4=3 解锁 D-01·D-02 与 qualify、D5=2 需能力归属设计决策 | 三件套产出全人工、缺件靠人发现；起草与表态时机散落，事后豁免无守卫；A / B / C 三种植入点未裁决，与 D-01 / D-02 存在重复立项风险 | 55 [3,4,1,3,2] | P1 | 待立项 | 立项时先与 D-01 / D-02 合并裁决（推荐 C：能力化起草 + qualify 前置钩子；起草在取证前完成、分层表态为唯一人确认点） |
| D-14 | 产品定义修订：把「AI-native 理念下的迭代循环」确立为产品定义句（理念 / 机制 / 证据三层），并裁决「迭代」「环」多义（阶段时间盒 vs 交付单元实体；全流程环路 vs 迭代环 vs 一轮闭环） | `README.md:3`、`docs/charter.md:5`（定位句只有「全链路」，无循环 / 迭代）、`docs/charter.md:11-14`（环路 = 团队方法论愿景，非产品定义）、`docs/charter.md:25,28,42`（迭代作阶段名）、`norms/AGENTS-glossary.md:33`（迭代 = 交付单元实体）、`docs/getting-started/quick-start.md:28-30`（迭代环 = 交付段）、`docs/user-guide/operator.md:21`（一轮闭环 = 环境段）、`dev-notes/backlog.md:23`（D-09「主题句难收敛」）；D1=2 口径不一致、D2=2 缓慢累积、D3=1 只误导判断、D4=2 解锁 D-09、D5=2 需设计决策且消费方 ≥3 | 产品只能被描述为「工具集 + 全链路」，理念不可引用；三种环无父子关系，主题句不收敛 | 36 [2,2,1,2,2] | P2 | 待立项 | `redefine-product-theme`（拟立） |
| D-15 | 台账受理与复发语义：增「受理判定」（类型之外判范围 / 理念冲突 / 证据强度 / 在途同源 → 受理、合并、拒绝、暂缓；assess 非 gate），增「复发计数」（保留首次编号、次数与证据追加、关闭后 lineage 承接，次数作 D2 证据锚），补问题侧拒绝落点 | `skills/and-workitem-ledger/references/ledger-standards.md:17`（查重即全部过滤）、`skills/_shared/references/ledger-contract.md:24`（同证据 / 同影响面合并不记录）、`skills/and-workitem-ledger/scripts/ledger.py:42`（`evidence in ledger_text` 串匹配，语义同源漏检）、`dev-notes/issues.md:29-30`（F-38「F-24 复发」/ F-39「F-18 复发」只有散文无计数）、`dev-notes/issues.md:4`（问题侧状态闭集无「已拒绝」）、`docs/architecture/system-model.md:33`（治理线 Gate=无 → 受理只能 assess）、`norms/AGENTS-priority.md:28`（D2「每轮必现 / 净增长」无计数支撑）、`dev-notes/backlog.md:28`（D-14 产品定义未定 → 理念判据依赖）；D1=3 每轮登记临场补判、D2=4 每次收口 / 治理产生待登记清单、D3=1 只误导判断、D4=2 解锁 D-11 取数可信度、D5=2 需设计决策且消费方 ≥3 | 受理 / 合并 / 拒绝全凭临场；复发次数跨关闭行丢失；D2 标签不可复核；问题侧拒绝无落点 | 52 [3,4,1,2,2] | P1 | 待立项 | `ledger-intake-and-recurrence`（拟立；立项时裁决：理念判据依赖 D-14，计数落列（推荐 A）） |

## 已交付 / 已拒绝（索引）

| 编号 | 结果 | 一句话 | 依据（change / 理由） | 日期 |
|---|---|---|---|---|
| D-07 | 已交付 | 会话归档改为宿主工具通道直驱：admit / tidy 经 `archive_session` 归档（带 `wait_cleanup_ms`、cleanup 四态如实入报告）、discard 经逐对象授权 `delete_session`；工具缺失回退宿主 UI 并记 `blocked-host`，工作树删除前置不再是无通道死锁 | wire-session-ops（归档 2026-11-16-wire-session-ops，merge 6ac3b12e；收口报告 20261116-130618） | 2026-11-16 |

**最后更新**：2026-11-16
**版本**：2.0
