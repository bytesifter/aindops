# 规范体系审计报告（norm 面 + skill 面正文）

## 报告头

- **时间**：2026-12-10 09:25 +08:00
- **entry_fingerprint**：`worktree = D:\code\andops\.agents\worktrees\naming-term-convergence` / `branch = feature/naming-term-convergence` / `session = N/A（子代理会话，宿主未暴露）` / `host = dsh`
- **对象**：本 worktree 的树（分支 `feature/naming-term-convergence` HEAD `b587f8fc`，merge-base master = `cb527d79`）。审计为只读：未做任何 git 写动作，除本报告外未修改任何文件。
- **范围**：
  - 规范面（本轮 diff 命中 20 件）：`norms/agents-defaults.yaml`、`norms/core/{AGENTS-docs,AGENTS-glossary,AGENTS-skill,AGENTS-test,AGENTS-writing,closeout-orchestration,evidence-contract,gate-rubric,inventory-contract,lifecycle-object-contract,reclaim-contract,safety-redlines,verification-pipeline}.md`、`norms/flow/{AGENTS-deploy,AGENTS-test-flow,discard-standards,governance-standards,readiness-standards}.md`（5 件）、`norms/team/AGENTS-article.md`；另对 `norms/**`、`skills/**/references/**` 存量为八维度覆盖面。
  - skill 面（本轮 diff 命中 37 件）：20 件正文（`SKILL.md` / `references/*.md`）+ 17 件代码 / 测试 / 模板（`loop_ops_metrics.py`、`ledger.py`、`worktree_merge_check.py`、4 件 `tests/*.py`、`templates/governance-report.md` 等）。`.dsh/skills/**` 为 `skills/**` 的部署镜像，逐件比对。
  - 不在本报告范围：`docs/architecture/system-model.md`、`docs/reference/objects.md`（docs 面由 design 审计承担，本报告只记与规范侧的跨面术语冲突）；`dev-notes/**`、`openspec/**`（工作台产物，不作判定依据）。
- **确定性检查执行**：
  - 声明位置：根 `AGENTS.md` §六「规范一致性检查器」——`skills/_shared/tests/check_norms.py` 与 `skills/_shared/tests/check_skill_contracts.py`（按仓库根解析为绝对路径）。
  - `check_norms.py <worktree 根>`：**rc=0**，`summary = {errors: 0, warnings: 11}`，`findings = 11` 条（全部 `norm-ref-direction` 跨层承载引用清单，`severity=warning`，advisory）。
  - `check_skill_contracts.py`：**rc=1**，命中 2 处（旧名 2；四面 / 模态 / 章结构 / 引擎绑定 / 入口锚点 / frontmatter / 模板声明 / 模式 / 收口链 均 0）。注：内置 Python 缺 PyYAML，改用系统 Python 3.12.10 + PyYAML 6.0.3 运行同一脚本。
  - 辅助守卫（非根 AGENTS.md 声明的检查器，仅作旁证、不产判定态）：`check_core_snapshot.py` rc=0（core 契约快照 19 件对拍 OK）；另以 sha256 逐件复算 19 件快照头，全部与 `norms/core/*.md` 正文一致。
  - 复核限制：docs 面未审；代码文件只做术语一致性 grep，不审实现正确性；本轮无外部事实断言，未使用 web 核实。

## 一行结论

- 确定性：`check_norms` rc=0、errors=0（warnings 11 均 advisory）；`check_skill_contracts` rc=1、旧名 2 处；八维 **通过 2（⑥⑦）/ 不通过 3（③④⑤）/ 待确认 3（①②⑧）/ 未验证 0 / 不适用 0**；确证 7 条、待人工确认 10 条、通用项 5 条。本轮「术语五义收敛」在规范↔skill 快照与 `.dsh` 镜像上已全部落地且无漂移，但**新引入 2 处术语对撞**（`通道` 同节双义、机器键 `CARRIER` 被标为「执行载体」）与 **1 条新纪律自违约**（词表 §四 要求新词先登记，本轮五个限定词全部未登记），另留 3 类冻结面裸用「载体」的未成文豁免。

## 八维度判定板

| 维度 | 确定性 | 语义 finding | 判定态 |
|------|--------|-------------|--------|
| ① 归属与加载 | 0（`norm-layer-membership` 无命中；20 件均在根 §二 表内） | 1 条：术语纪律节落在「指针式名词索引」内，与根 §2.2 声明的用途不符（存疑） | 待确认 |
| ② 交叉引用 | 0（`norm-ref-exists` / `norm-anchor-resolves` 无命中）；跨层承载清单 11 条 advisory | 4 处义务整体外置给触发型加载文件（存疑）；2 条通用项（1 条死引用 + 7 处导航注记豁免） | 待确认 |
| ③ 边界与重复 | —（无确定性检查项） | 3 条明确：`CARRIER` 标注与 `carrier` 唯一落点直接冲突；同义自造词准入两处权威强度不一（另有 1 条存疑：`carrier` 单义断言三处重复） | 不通过 |
| ④ 内部一致性 | 旧名 2 处（守卫 rc=1，确定性失败）；章号连续性 0 命中 | 2 条明确：§四「新词先登记」自违约；`通道` 同节双义。另 4 条存疑（冻结裸用 / 承载对象方向 / 在途活跃感知误用 / roadmap 映射） | 不通过 |
| ⑤ 可执行性 / 正确性 | advisory 0（`norm-platform-hint`） | 1 条明确：三份流程层标准仍自称「位于 `skills/<skill>/references/`」，该路径实为指针桩。另 1 条存疑：「已实证」断言未附出处 | 不通过 |
| ⑥ 元数据 | 0（`norm-metadata` / `norm-type-metadata` 无命中；19 件 AGENTS-*.md 文末元数据齐全且无重复） | — | 通过 |
| ⑦ 语言政策 | 0（`norm-bold-modal` / `norm-shall-must` / `norm-en-emphasis` 无命中；skill 守卫模态 0） | — | 通过 |
| ⑧ 时效性 | —（无确定性检查项） | 1 条存疑：7 个 skill 指针桩仍引「覆盖公式」，根 §二 已明写「偏离权取代覆盖公式」 | 待确认 |

## 确证问题区

| 维度 | 位置 | 事实 | 依据 | 证据强度 |
|------|------|------|------|---------|
| ④ | `norms/core/AGENTS-glossary.md:63` | 退役名 `roadmap` 在活跃面出现（说明性提及：历史词「里程表 / roadmap」已退役）。`check_skill_contracts.py` rc=1、旧名 2 处之一 | 根 `AGENTS.md` §2.3（`norms/core/retired-names.yaml` 用途：退役名登记，活跃面 0 命中）+ `retired-names.yaml` `roadmap → charter`；守卫 rc=1 | 确定性 |
| ④ | `skills/aind-workitem-register/references/ledger-standards.md:51` | 同上第二处（「里程表 / roadmap」为退役历史词） | 同上 | 确定性 |
| ④ | `norms/core/AGENTS-glossary.md:77-80` | §四自设「新词准入：确需新术语时 [必须] 先在本表登记（术语 + 类型 + 一句话辨识 + 权威指针），再在权威文件定义正文」，但 §四同条列举的五个限定词（承载形态 / 执行载体 / 承接态 / 行为面 / 迭代载体）**在 §二「名词索引」均无对应行**（逐行核对 46 条索引条目）；本轮新造的「承载对象」「对象类」「在途活跃感知」亦未登记 | `AGENTS-glossary.md` §四「新词准入」 | 语义·明确 |
| ④ | `norms/core/safety-redlines.md:68`、`:76`（对照 `:71-:74`） | `通道` 同一节内双义：`:71-:74` 定义「三条删除通道」（通道 1/2/3，按内容可还原性分档）；`:68` 用「通道」指两种删除工具（`git worktree remove` vs 宿主受控入口），并写「选定一个通道后 [禁止] 混用……[禁止] 回落到另一通道」；`:76`「换通道绕过」所指不明（删除工具 or 处置通道 2/3）。本轮由「载体」改为「通道」时落进既有术语位 | `AGENTS-glossary.md` §四「[必须] 一术语一概念」；④ 已声明通用项口径（术语通篇一致） | 语义·明确 |
| ③ | `norms/flow/readiness-standards.md:69` | `CARRIER` 被标为「**执行载体**属应用 runtime」（本轮由「载体属应用 runtime」改写而来）；而 `norms/flow/AGENTS-deploy.md:356` 明写「本体系 `carrier` 只指此义（执行载体），**本键（`test_units`）是其唯一落点**；其余义另有其名」。`CARRIER` 是机器面待移出的应用 runtime 域键，不属测试执行载体——两件流程层正文就同一词给出并列冲突 | `AGENTS-deploy.md` §10.1（carrier 唯一落点）+ `AGENTS-glossary.md` §四 | 语义·明确 |
| ③ | `norms/core/AGENTS-writing.md:360` 对照 `norms/core/AGENTS-glossary.md:80` | 同一主题（同义自造词准入）两处权威、强度不一：写作规范「映射表外的同义自造词 [禁止] 新增」（无例外路径，范围=三面词表）；词表 §四「新增同义自造词 [禁止]；确需新术语时 [必须] 先在本表登记」（含例外路径，范围=全体系）。在两规则的交集（三面同义词）上强度不一致 | 根 `AGENTS.md` §六.7「权威文件之间不得就同一主题给出强度不一的重复规则」 | 语义·明确 |
| ⑤ | `norms/flow/discard-standards.md:4`、`norms/flow/governance-standards.md:4`、`norms/flow/readiness-standards.md:4` | 三份流程层标准仍自称「本文件随 skill 分发（位于 `skills/<skill>/references/`）」，而该路径实际为 661 / 1175 / 678 字节的指针桩（桩内首行写「唯一权威是 `../../../norms/flow/<同名文件>`……本文件只保留调用差异，[禁止] 复述正文」）。规范正文并不位于其所声称的路径，事实性描述已不成立 | 根 `AGENTS.md` §六.6「规范事实纪律」（未核实 / 已不成立的事实性判断不得作规则） | 语义·明确 |

## 待人工确认区

| 维度 | 位置 | 事实 | 存疑理由 |
|------|------|------|---------|
| ① | `norms/core/AGENTS-glossary.md:75-82` | 新增「同名词消歧纪律」是约定性规则（含 [必须]/[禁止] 三处），住在一个自称「体系名词的唯一索引（指针式）……不复述定义正文」的文件内；根 `AGENTS.md` §2.2 把该文件用途声明为「体系名词索引（指针式：术语 → 权威文件 + §锚，不复述定义）」，词汇纪律的另一承载面是 `AGENTS-writing.md` §十 / §11.3 | 语义·存疑：把索引扩为「索引 + 纪律」是否属有意设计（迭代 design D7 有说明，但非规范依据）；按主题归属更像 core 写作规范的地盘 |
| ② | `norms/core/verification-pipeline.md:48`、`:64`；`norms/core/closeout-orchestration.md:16`；`norms/flow/governance-standards.md:137` | 义务 / 判据整体外置：`up` 未就绪处置「按 `AGENTS-deploy` §七 处置」、G0 三态「见 §七」、迭代↔change 判据「本文件不复述判据」、集群侧三态「判据指针引用 §七，本文件不复述」。被引方为触发型加载文件（`AGENTS-deploy` / `AGENTS-workbench`），§六.4 引用方向条件「A 加载 ⇒ B 加载」并不必然成立 | 语义·存疑：脚本已将四处列为跨层承载引用嫌疑（advisory），本地是否算「已完整表述」需人判；建议逐处补「本地完整表述 / 产物分工」注记 |
| ③ | `norms/core/AGENTS-test.md:73`、`norms/flow/AGENTS-deploy.md:356`、`norms/core/AGENTS-glossary.md:58` | 「本体系 `carrier` 只指此义（执行载体）」同一断言在三个权威文件各写一次；三处口径一致、无强度冲突 | 语义·存疑：§六.7「其他文件不得复述该规则正文」的边界——是复述，还是必要消歧；按单一权威宜由词表单点承载、余处只留指针 |
| ④ | `norms/flow/discard-standards.md:8`、`:29`、`:40`、`:147`；`norms/core/reclaim-contract.md:20`；`norms/flow/governance-standards.md:47`、`:53`、`:123`；skill 侧 `aind-feature-admit/references/integration-standards.md:89`、`_shared/templates/governance-report.md:62`、`:70`、`aind-env-inspect/SKILL.md:64`、`aind-env-tidy/SKILL.md:73`、`aind-worktree-audit/references/audit-standards.md:60`、`_shared/scripts/ledger/ledger.py:101` | 冻结面仍裸用「载体」，与 §四「[禁止] 裸用同词」相抵：稳定小节名「已合并载体残留（无主）」（交接面契约，`governance-standards.md:123` 明写 [禁止] 改名）、列名「载体 / 进度」、诊断串「承接失效（载体已回收）→ 可重派」。本轮冻结表只记在迭代 design D6 / tasks §7.2（工作台产物），规范正文未声明豁免 | 语义·存疑：保留稳定接口名是合理的工程裁决（改名即 BREAKING 报告消费方），但豁免未成文；需人判「补进 §四 豁免」或「后续 change 按 BREAKING 收敛接口名」 |
| ④ | `norms/core/reclaim-contract.md:1`、`:25`；`norms/core/closeout-orchestration.md:15`；`norms/core/gate-rubric.md:47`、`:52`；`norms/core/safety-redlines.md:68`；`norms/flow/discard-standards.md:73`、`:105`、`:119`；`skills/aind-feature-admit/references/integration-standards.md:70` | 「承载对象」作泛称替换「载体」（本轮新增，未登记）：`:25`「判据与承载对象无关；承载对象只决定『用哪个命令执行』」——若「承载对象」读作「被承载者」，则与「决定命令」自相矛盾；若读作「载体」，则与 §四「不设泛称、须带限定」相抵；§四自身也用「承载对象不同的同族概念」里的同一词表示「限定轴」 | 语义·存疑：词形方向（承载者 / 被承载者）与所指需人判；建议改回限定词（迭代载体 / 承载形态）或补登记 + 一句辨识 |
| ④ | `norms/flow/AGENTS-deploy.md:93` | `smoke` 被描述为「**在途活跃感知**的快速档读面」，而「在途活跃感知」是 inventory 可选键专名（`last_activity` / `stale_days`，`norms/core/inventory-contract.md:146`）；`smoke` 回答的是环境与主链路存活，不感知在途活跃。本轮由「载体感知的快速档读面」改写而来 | 语义·存疑：是否误植借词（旧表述本身亦弱），需人判改为「环境存活感知」或直接去掉定语 |
| ④ | `norms/core/AGENTS-glossary.md:63`、`skills/aind-workitem-register/references/ledger-standards.md:51` | 两处把「里程表 / roadmap」写成「里程碑台账（M-xx）」的退役历史词；`retired-names.yaml` 的映射是 `roadmap → charter`（`docs/roadmap.md` 改名 `docs/charter.md`，文件级旧名），与「里程碑台账」不是同一对象。与确定性命中同一位置但语义问题不同 | 语义·存疑：需史实裁定——`roadmap` 退役后指向 `charter`（文档）还是「里程碑台账」；两处表述与台账映射不一致，至少应统一 |
| ⑤ | `norms/core/AGENTS-glossary.md:77` | 「本仓已实证：`carrier` 曾同时指五义（承载形态 / 测试执行载体 / 承接态 / 行为面 / 迭代载体）」为事实性断言，未附出处；台账 F-88 只记两义，五义实测依据在迭代 proposal（工作台产物） | 语义·存疑：§六.6「必要时附出处」的「必要」判断；建议补台账 / change 指针 |
| ⑧ | `skills/aind-env-diagnose/references/readiness-standards.md:3`、`aind-env-fix/…/readiness-standards.md:3`、`aind-env-warm/…/readiness-standards.md:3`、`aind-env-tidy/references/governance-standards.md:3`、`aind-feature-discard/references/discard-standards.md:3`、`aind-env-inspect/references/inspection-standards.md:3`、`aind-feature-inspect/references/inspection-standards.md:3`（7 件） | 指针桩写「（流程层正文；**覆盖公式**见 `../../../AGENTS.md` §二）」；根 `AGENTS.md` §二 已明写「**偏离权**取代覆盖公式」，§2.1 只有「偏离权」列 | 语义·存疑：指针落点仍正确（§二 仍管层归属），属术语过时；是否按不合规处理需人判（存量，本轮未触） |
| ③ / ④ | `docs/architecture/system-model.md:56` | 文档侧仍声明「『载体』是 §2 的正式术语（skill / entry / CLI）；[禁止] 把引擎脚本 / 声明面 / 规范 / 契约称作载体」，而规范侧 `norms/core/AGENTS-skill.md:80`、`:84` 已将同一义全部改为「承载形态」且不再用 `carrier`（「载体（carrier）」在 `norms/**`、`skills/**` 0 命中）。两面就同一词的权威表述相反 | 语义·存疑：docs 面归 design 审计，本报告只记跨面冲突；需两面同批收敛或由 design 审计裁 |

## 信息·通用项区

| 维度 | 通用项 | 说明 |
|------|--------|------|
| ② | 跨层承载引用 7 处：`norms/core/safety-redlines.md:51`、`verification-pipeline.md:54`、`:60`、`:65`、`norms/flow/discard-standards.md:116`、`norms/flow/governance-standards.md:81`、`norms/core/AGENTS-test.md:15` | **非不合规**：本地义务已完整表述，引用为分工 / 落点导航，按 §六.4「纯导航注记（不承载义务）豁免」处理 |
| ② | 死引用：`norms/flow/AGENTS-test-flow.md:121` 的 `../defaults/agents-defaults.yaml`（解析为 `norms/defaults/`，该目录不存在） | **非不合规**：② 可达类通用项。同文件 `:53` 已用正确形式 `./norms/agents-defaults.yaml`；`check_norms` 的引用正则不覆盖 `../` 形式，故未由脚本判定（存量，本轮未触该行） |
| ⑥ | 版本号跳号：`verification-pipeline` 1.2→1.4、`AGENTS-deploy` 5.1→5.3、`AGENTS-glossary` 1.7→1.9、`AGENTS-skill` 3.2→3.4、`AGENTS-test` 2.17→2.19、`team/AGENTS-article` 4.7→4.9 等 | **非不合规**：§六.2 只规定「最后更新 + 版本（x.y）」的存在与唯一，不约束连续性；跳号与迭代内多次落笔一致 |
| ⑦ | 语言政策复核 | **非不合规**：本轮新增段落无中英夹杂强调词、无 `SHALL`/`MUST`、无加粗承担模态；`[必须]` 等三档标记用法合规（两脚本 0 命中） |
| ④ | 快照面与镜像面 | **非不合规（供准入复核）**：8 件改动的 core 契约与 `skills/_shared/references/<同名>.md` 逐字节一致、19 件快照 sha256 头全部新鲜；35 件改动 skill 文件与 `.dsh/skills/**` 逐字节一致（0 漂移） |

---

## 本轮改动复核（专项）

**复核面**：20 件规范面 + 20 件 skill 面正文（另 17 件代码 / 测试 / 模板只做术语一致性 grep）。**结论**：改名面在规范↔skill 两侧一致、无遗漏；但本轮**引入 2 处新术语对撞**、**1 处纪律自违约**、**1 处借词误用**，并保留 3 类冻结裸用且豁免未成文。

| # | 文件 | 本轮改动摘要 | 复核结论 |
|---|------|-------------|---------|
| 1 | `norms/agents-defaults.yaml:440` | 「行为载体例外」→「行为面例外」（`fingerprint` 段注释） | 合规（「行为面」为新造限定词未登记，并入 ④ 自违约条） |
| 2 | `norms/core/AGENTS-docs.md:154` | 「行为载体」→「行为面」（纯文档豁免段） | 合规 |
| 3 | `norms/core/AGENTS-glossary.md:35/46/58/63/75-82/85` | 新增 §四「同名词消歧纪律」；`carrier` 辨识补「只指此义」；版本 1.7→1.9 | **引入问题**：§四自违约（五个限定词未登记）、位置存疑（①）、与 `AGENTS-writing.md:360` 强度不一（③）、`roadmap` 说明与台账映射不一致（④） |
| 4 | `norms/core/AGENTS-skill.md:80/84` | §七标题「载体与 mode 类型」→「承载形态与 mode 类型」；§7.1 去掉英文 `carrier` | 合规（`carrier` 全件 0 命中）；与 `docs/architecture/system-model.md:56` 的「载体」权威表述冲突（跨面，待 design 面裁） |
| 5 | `norms/core/AGENTS-test.md:73/109` | 执行载体加粗定性 + 「其余四义另有其名」+ 指向词表 §四；「载体语言」→「执行载体语言」 | 合规；同一断言在三处重复（待确认） |
| 6 | `norms/core/AGENTS-writing.md:345/366` | 三面表列名「典型载体」→「典型落点」；「账本载体」→「账本」 | 合规；但与词表 §四 构成同主题双权威（③ 确证） |
| 7 | `norms/core/closeout-orchestration.md:15` | 「载体交 `aind-env-tidy`」→「承载对象交 `aind-env-tidy`」 | 合规（承载对象 泛称存疑，待确认） |
| 8 | `norms/core/evidence-contract.md:26/73` | `carrier` 表头补「执行载体」注 | 合规 |
| 9 | `norms/core/gate-rubric.md:47/52/61/73` | 「行为载体」→「行为面」；「载体」→「承载对象」；`carrier` 注 | 合规（同上承载对象 / 行为面登记问题） |
| 10 | `norms/core/inventory-contract.md:67/68/146/310` | 「载体感知活跃」→「在途活跃感知」；「（载体活跃）」→「（在途活跃）」；变更记录同步改写 | 合规（该词被误用于 `smoke`，见待确认） |
| 11 | `norms/core/lifecycle-object-contract.md:212/234/247/260` | 「已合并载体」→「已合并迭代载体」；「载体被进程占用」→「目录被进程占用」 | 合规 |
| 12 | `norms/core/reclaim-contract.md:1/20/25` | 标题「跨载体」→「跨对象类」；「判据与载体无关」→「承载对象」；`blocked-shell` 处置「换载体」→「换通道」 | **引入问题**：`:20` 仍裸用「已合并载体残留」；`承载对象` 语义方向存疑；「对象类」新造未登记 |
| 13 | `norms/core/safety-redlines.md:59/68/76` | 「数据载体本体」→「数据本体」；「删除载体无关」→「删除与承载对象无关」；「选定一个载体…回落另一载体」→「通道」（两处） | **引入问题**：`通道` 与同节 `:71-:74` 的三条删除通道对撞（④ 确证） |
| 14 | `norms/core/verification-pipeline.md:22/56-58` | 三处补「执行载体」限定；`e2e` 补「即无执行载体」 | 合规 |
| 15 | `norms/flow/AGENTS-deploy.md:73/89/93/174/356` | 「宿主自有载体」→「宿主自有通道」；`smoke`「载体感知」→「在途活跃感知」；`test_units` 补「`carrier` 唯一落点 + 词表 §四 指针」 | **引入问题**：`:93` 借词误用；`:356` 唯一义断言与 `AGENTS-test.md:73`、词表 `:58` 重复（待确认） |
| 16 | `norms/flow/AGENTS-test-flow.md:12/119-120` | 「测试方案的文档载体」→「文档落点」；版本 1.1→1.2 | 合规（`:121` 的死引用为存量、未触该行，入通用项） |
| 17 | `norms/flow/discard-standards.md:8/29/40/73/89/105/116/118/119/147` | 「git 载体」→「git 对象」；「载体无关」→「与承载对象无关」；「载体 / 残留二分」→「迭代载体 / 残留」；乙档序列标题改「已合并迭代载体」 | **引入问题**：`:8/:29/:40/:147` 冻结小节名仍裸用「载体」；`:73`「选定一个后」指代失主（删掉「载体」后「一个」无先行词） |
| 18 | `norms/flow/governance-standards.md:53/91` | 「删除代码载体」→「删除代码对象」；会话回收段同步 | **引入问题**：`:47/:53/:123` 稳定小节名「已合并载体残留（无主）」仍裸用「载体」（冻结面，豁免未成文） |
| 19 | `norms/flow/readiness-standards.md:56/57/69` | 「同一载体」→「同一机器」；`CARRIER` 标注「载体属应用 runtime」→「执行载体属应用 runtime」 | **引入问题**：`:69` 与 `AGENTS-deploy.md:356` 唯一落点直接冲突（③ 确证） |
| 20 | `norms/team/AGENTS-article.md:47/54/99/104/253/259/261-262/264/275-291/332` | 「题眼」4 处归零（改「核心观点」/ 反例改「延伸思考」）；§3.10 新增第三形态「全文级声明（`repo-pins`）」及其例外链；版本 4.7→4.9 | 合规（自洽：三种形态与两条 [禁止] 例外同向；「首版不为此改引擎」与 `engine.py` 无 `repo-pins` 实现一致；反例替换后仍属被禁元信息块） |

**skill 面复核要点**：

- 20 件 skill 面正文与本轮规范改名逐项一致：`已合并迭代载体`（abandon / discard / lifecycle 侧）、`git 对象`（discard / admit）、`与承载对象无关`（admit / discard）、`行为面`（gate-rubric / verify-standards）、`承载对象`（admit / qualify）、`assignment_state`（workitem-register / dispatch）。
- 代码面：`skills/_shared/scripts/ledger/ledger.py` 对外键已全改 `assignment_state`（`:753`、`:764`、`:850`、`:880`、`:897`、`:945`、`:1075`、`:2239`），无 `carrier_state` 残留；内部函数名按任务书保留（不属对外契约）；诊断串 `:101` 仍含「载体已回收」（冻结面）。
- 镜像一致：35 件改动 skill 文件与 `.dsh/skills/**` 逐字节一致；8 件改动的 core 契约对应的 `skills/_shared/references/**` 快照 sha256 全部新鲜（`check_core_snapshot.py` rc=0，19 件全量对拍）。
- 未引入不合规的 skill 改动：`aind-feature-abandon`、`aind-feature-qualify`、`aind-localenv-clean`、`aind-localenv-migrate`、`aind-machine-*`（4 件）、`aind-workitem-dispatch`、`_shared/templates/governance-report.md`（仅「已合并 git 载体」→「已合并 git 对象」两处）；`aind-worktree-audit` 正文只改「在途活跃感知」，其 `references/audit-standards.md:60` 冻结列名「载体 / 进度」保留（并入待确认条）。

**专项问答（术语五义收敛是否两侧一致、是否留双义对撞残留）**：

1. **一致**：五义各自独立命名已同时落到规范与 skill 正文（承载形态 / 执行载体 / 承接态 / 行为面 / 迭代载体）；英文 `carrier` 与「载体（carrier）」在 `norms/**`、`skills/**`（含 `.dsh/skills` 镜像）0 命中；`test_units.carrier` 为唯一落点并在 `AGENTS-deploy.md:356`、`AGENTS-test.md:73`、词表 `:58` 三处一致声明（三处重复本身列为待确认）。
2. **对撞残留（本轮新引入）**：`通道` 同节双义（safety-redlines）；机器键 `CARRIER` 被标为「执行载体」（readiness ↔ deploy）。
3. **对撞残留（收敛不彻底）**：冻结面裸用「载体」3 类（小节名 / 列名 / 诊断串），豁免只在工作台；`承载对象` 泛称未登记且方向可疑；「在途活跃感知」被借到 `smoke`。
4. **纪律面**：§四 是新立的 [必须] 级纪律，但其列举的五个词本身未按该纪律登记——纪律与其首日样本不自洽，建议优先补登或收窄纪律句。

**对准入的可用性**：上述确证项中，仅 2 处旧名命中为**确定性**失败（且为存量说明性提及）；本轮新引入的 2 处术语对撞与 1 处纪律自违约属**语义·明确**，可由人一键裁决（补词表登记 / 改两处措辞 / 补豁免句），不影响「技能与规范正文快照一致性」这一准入核心事实。

---

**报告体例说明**：结构按 `skills/_shared/templates/norm-audit-report.md`（分区与列语义唯一权威），并按本次任务要求前置「报告头 / 一行结论」与后置「本轮改动复核」。判定态词表、rollup 与证据强度词表依 `aind-norm-audit/references/audit-standards.md`。判定依据一律引自规范正文（根 `AGENTS.md` §二/§六、`AGENTS-*.md` 条款、`retired-names.yaml`），不引 openspec 工作台产物。
