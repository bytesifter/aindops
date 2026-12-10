# 规范体系审计报告（docs-norms-conformance 准入时刻）

## 时间与 entry_fingerprint

- **时间**：2026-12-10 09:29（Asia/Shanghai）
- **entry_fingerprint**：worktree = `D:\code\andops\.agents\worktrees\docs-norms-conformance` / branch = `feature/docs-norms-conformance` / session = N/A（子代理会话，宿主未暴露）
- **对象冻结点**：HEAD = `fbdf1118d97a2d5e5e06c1d28bdf749aeab04e4c`；merge-base(master) = `cb527d790547fa7fbbd0b3a730198c73e3eeb9e5`
- **锚点域**：`object`（只读审计：未做任何 git 写动作；除本报告外未修改任何文件）

## 对象与范围

- **审计对象** = 本 worktree 的树（分支 HEAD），规范体系 = 根 `AGENTS.md` + `norms/` 47 个文件（含 `agents-defaults.yaml`、`core/retired-names.yaml`）+ skill 侧同名快照（`skills/_shared/references/`，19 件）+ 根 AGENTS.md §六「规范一致性检查器」声明所指的校验面。
- **本轮改动命中面**（merge-base..HEAD 实际命中，共 9 件）：`norms/agents-defaults.yaml`、`norms/core/AGENTS-docs.md`、`norms/core/AGENTS-project.md`、`norms/core/closeout-orchestration.md`、`norms/core/gate-rubric.md`、`norms/flow/AGENTS-priority.md`、`.dsh/skills/_shared/references/closeout-orchestration.md`、`.dsh/skills/_shared/references/gate-rubric.md`、`.dsh/skills/_shared/tests/check_docs.py`。
- **方法**：加载 `aind-norm-audit` 并按其 `references/audit-standards.md` 全量执行（确定性检查 + 八维度语义判定 + 三分区报告口径）；确定性项只取声明脚本的机器结果，AI 不作确定性假判；语义项逐维取证（文件 + 条款锚）。另以只读方式运行 `check_core_snapshot.py`、`check_skill_copy_sync.py`、`check_docs.py` 作旁证。
- **覆盖面限制（如实声明）**：`norms/core/` 与 `norms/flow/` 全文读取；`norms/team/` 以头与非空小节抽读为主（`AGENTS-article.md` 仅核 §3.4 与关键判据），未逐行复核其全文；`skills/` 只复核声明面与命中面相关文件。

## 确定性检查记录

| 检查器 | 解析绝对路径 | 调用 | rc | 结果 |
|---|---|---|---|---|
| 规范一致性检查器 | `D:\code\andops\.agents\worktrees\docs-norms-conformance\skills\_shared\tests\check_norms.py` | `python <脚本> <worktree 根> --format json` | **0** | `summary = {errors: 0, warnings: 11}`；`findings` 共 **11** 条，全部为 `norm-ref-direction`（⑪ 跨层承载引用清单，v1 半机械 / advisory，供 AI 复核） |
| skill 契约守卫 | `D:\code\andops\.agents\worktrees\docs-norms-conformance\skills\_shared\tests\check_skill_contracts.py` | `python <脚本>`（默认仓根） | **1** | 2 处命中：`norms/core/AGENTS-glossary.md:63`、`skills/aind-workitem-register/references/ledger-standards.md:51`，均为「旧名 `roadmap` → `charter`」；其余各类 0 命中（四面 / 模态 / 章结构 / 引擎绑定 / 入口锚点 / frontmatter / 模板声明 / 模式 / 收口链） |

旁证（不属声明检查器，只作复核）：`check_core_snapshot.py` rc=0（权威对拍 OK，快照 19 件）；`check_skill_copy_sync.py` rc=0（副本同步 0 处不一致）；`check_docs.py` rc=0（含本轮新增的技术方案义务与产品 tag 命名断言，当前树全绿）。

11 条 advisory 已逐条 AI 复核（结论见「信息·通用项区」I-01）：均在引用方已本地完整表述义务、或所引文件的加载条件在对应流程成立，判非不合规（`closeout-orchestration.md:16` 的判据指针加载条件说明见 I-01）。**不把 advisory 直接判为确定性不合规，也不以 AI 结论替代脚本**。

## 一行结论

- **check_norms rc=0（errors 0 / warnings 11，advisory 已逐条复核）+ 契约守卫 rc=1（旧名 2 处）；八维度 2 通过（①⑦）/ 4 不通过（②③④⑧）/ 2 待确认（⑤⑥）；确证问题 5 条（本轮 2、存量 3）、待人工确认 7 条（本轮 6、存量 1）、信息·通用项 5 条——本轮命中面存在 2 条本轮引入的确证（内容面闭集双向指针、host 内部结构双处维护）与 6 条待确认，建议准入前处置或由人明示接受后放行。**

## 八维度判定板

| 维度 | 确定性 | 语义 finding | 判定态 |
|------|--------|-------------|--------|
| ① 归属与加载 | check_norms 层成员双向一致 0 命中；层成员仅 §二 一处声明 | 22 份 `AGENTS-*.md` 的归属头与 §2.2 加载条件逐份一致，无不加载列表冲突 | 通过 |
| ② 交叉引用 | check_norms 目标存在 / 章节锚 0 命中；跨层承载 11 条 advisory（已复核） | P-01（环）、Q-01（引用方向）、I-01、I-02 | 不通过 |
| ③ 边界与重复 | —（语义维度） | P-02（同主题双处维护）、Q-02、I-03 | 不通过 |
| ④ 内部一致性 | check_norms 章号连续 0 命中；契约守卫旧名 2 命中 | P-03（旧名，确定性）、P-04（同文件闭集不一致）、Q-03 | 不通过 |
| ⑤ 可执行性 / 正确性 | check_norms platform-hint advisory 0 命中 | Q-04（条款空转）、Q-05（校验断言收窄）、I-04、I-05 | 待确认 |
| ⑥ 元数据 | check_norms 元数据齐全且不重复 0 命中 | Q-06（内容已变而元数据未刷新） | 待确认 |
| ⑦ 语言政策 | check_norms 加粗模态 / SHALL-MUST / 中英强调词 0 命中 | 无 | 通过 |
| ⑧ 时效性 | —（语义维度） | P-05（官方链接失准）、Q-07（工具链版本未逐一核实） | 不通过 |

## 确证问题区

| 维度 | 位置 | 事实 | 依据 | 证据强度 |
|------|------|------|------|---------|
| ② 交叉引用 | `norms/core/AGENTS-docs.md:144` ↔ `norms/core/closeout-orchestration.md:46` | 同一主题「内容面取值闭集与审计能力」两处互指：§1.8 本轮改为「取值闭集…见 closeout §三，本节不维护第二份列表」；closeout §三第 46 行仍写「取值闭集与路由义务的判据指针见 AGENTS-docs §1.8」。§1.8 已不再维护该闭集，故形成双向指针 / 环，且 §三 的指针失准。**本轮引入**（§1.8 为本轮改动；§三 该行为存量上下文）。 | 根 `AGENTS.md` §六.7「主题单一权威」（环判定口径：`aind-norm-audit/references/audit-standards.md` §②） | 语义·明确 |
| ③ 边界与重复 | `norms/core/AGENTS-docs.md:149` ↔ `norms/agents-defaults.yaml:166-172` | 同一 host 内部结构树在两处各写一遍：AGENTS-docs §1.8 列「`runs/<YYYYMMDD-HHMMSS>.md` / `rollback/<时间戳>-<动作>.sql` / `<主题>.md` / `ledger.jsonl`+`result.json`+`suggestions.json`」；`layout.dev_notes.host` 子树写同一组落点与文件名模式。结构变更须双改。**本轮引入**（两处均为本轮新增）。 | 根 `AGENTS.md` §六.5「默认值分离」（默认目录结构集中 `agents-defaults.yaml`，规范只引用不写死）；§六.7 | 语义·明确 |
| ④ 内部一致性（旧名 / 术语） | `norms/core/AGENTS-glossary.md:63`；`skills/aind-workitem-register/references/ledger-standards.md:51` | 声明的「skill 契约守卫」`check_skill_contracts.py` rc=1，报「旧名 `roadmap` → `charter`」两处；两处均系历史词说明，但未登记 `retired-names.yaml` 的 `allow`。八维无单独旧名维度，按术语一致归 ④。**存量**（两文件本轮未改）。 | 根 `AGENTS.md` §2.3「`retired-names.yaml`：旧名台账（退役名登记，活跃面 0 命中）」+ `retired-names.yaml` 规则 I2 | 确定性 |
| ④ 内部一致性 | `norms/core/mode-schema.md:18` ↔ `norms/core/mode-schema.md:60` | 同文件两处契约族闭集不一致：§一 `contracts` 取值列含 `readiness`，§四 checker 规则 8 的闭集漏 `readiness`；实现面 `check_skill_contracts.py` 的 `VALID_CONTRACTS` 实际含 `readiness`，且现有 3 个 skill 已在 mode 表声明 `readiness`（`aind-env-diagnose` / `aind-env-fix` / `aind-env-warm`）。按 §四 文字这些声明应被判错。**存量**。 | ④ 内部一致性（审计方法已声明通用项口径：文件内不自相矛盾） | 语义·明确 |
| ⑧ 时效性 | `norms/core/AGENTS-skill.md:12` | Agent Skills「最佳实践」链接写为 `platform.claude.com/docs/en/agents-aind-tools/agent-skills/best-practices`，中段 `agents-aind-tools` 非现行文档路径；现行 canonical 为 `…/en/agents-and-tools/agent-skills/best-practices`（写错路径被重定向到官网首页，不可达对应页）。疑为产品改名批量替换（and → aind）残留。**存量**。 | ⑧ 时效性 / 正确性（外部事实核实口径，`aind-norm-audit/references/audit-standards.md` §⑧）；根 `AGENTS.md` §六.10（引用权威源 + 链接） | 语义·明确（已核实来源） |

## 待人工确认区

| 维度 | 位置 | 事实 | 存疑理由（含依据与证据强度） |
|------|------|------|------------------------|
| ② 交叉引用 | `norms/core/AGENTS-docs.md:144` | 程序项目加载的核心层规范正文，把「内容面取值闭集」判据委托给 §2.3 的契约 `closeout-orchestration`（消费方式「skill 指针 + 快照」，并非常规加载文件）。 | §六.4「引用方向条件」要求「A 加载 ⇒ B 加载」成立，否则义务须在 A 内本地完整表述。本情形是否成立取决于「§2.3 契约是否随规范体系始终可得」的解释（路由表加载条件 vs 物理可达）。**本轮引入**。依据 根 `AGENTS.md` §六.4。证据强度 语义·存疑。 |
| ③ 边界与重复 | `dev-notes/README.md:14` | 本轮修改的 host 行摘要为「内部：`runs/` 运行记录 + `<主题>.md` 文档 + 台账副产物」：漏第四类 `rollback/`；生产者仍写 `and-localenv-govern`（退役名，现为 `aind-localenv-clean` / `aind-localenv-migrate`）。 | 该页是 `AGENTS-docs.md` §1.8 指定的「各类唯一生产者总账」静态页，且本轮按同 change 同步改动了该行（未改全）；旧名在 retired-names 扫描排除面（`dev-notes/**`），不构成守卫违规，但读者会按旧名找能力。**本轮引入（行被改，摘要不全）**。依据 §1.8。证据强度 语义·存疑。 |
| ④ 内部一致性 | `norms/core/gate-rubric.md:15`（与同表 `:16`） | 同表 `:16` 本轮已改为「闭集与审计能力路由见 `closeout-orchestration.md` §三」，`:15`「审计报告」行的取值仍写 `article / norm / design / mixed`，未含本轮新纳入闭集的 `implementation` / `upstream`。 | 该单元格可能是「已知消费面示例」而非闭集声明；但本轮目标为「三处闭集同词、只留指针」，该行未按同一口径处理，形成同表内强度不一的第二份子集。**本轮相关**。依据 根 `AGENTS.md` §六.7。证据强度 语义·存疑。 |
| ⑤ 可执行性 | `norms/core/closeout-orchestration.md:48` | 本轮新增「排除留痕」条款写「**上表任一取值**若经评审决定**不纳入**路由，[必须] 在本节写明排除理由…」。表中每个取值均已配审计能力（即已被路由），条件在字面上无法成立，义务空转；按设计意图应约束「未进表的内容面候选」。 | 条款是否存在可执行触发点取决于「上表」是否被读作「闭集候选」；按字面读则空转。**本轮引入**。依据 ⑤ 可执行性口径（`audit-standards.md` §⑤：有无不可判定 / 空洞表述）+ 根 `AGENTS.md` §六.6。证据强度 语义·存疑。 |
| ⑤ 可执行性 | `skills/_shared/tests/check_docs.py:36,39-57` | 本轮新增的 `check_technical_docs` 以 `system-model\.md[^\n]*?§\s*\d` 判「上游架构章节锚」，只认 `system-model.md`；规范义务为「每篇[必须]引用其**上游架构文档**章节」（未限定文件）。技术方案的上游合法地可能是其他 architecture 文档（`deployment.md` / `compatibility.md` 等），会被误报。 | 若团队约定 `docs/architecture/system-model.md` 为技术方案的唯一上游总览，则成立；否则断言过窄（误伤），需人工裁决。**本轮引入**。依据 `norms/core/AGENTS-docs.md` §1.7 + §六.4。证据强度 语义·存疑。 |
| ⑥ 元数据 | `norms/core/AGENTS-docs.md:161-162`、`norms/core/closeout-orchestration.md:89-90`、`norms/core/gate-rubric.md:112-113`、`norms/core/AGENTS-project.md:303-304`、`norms/flow/AGENTS-priority.md:142-143` | 5 份规范本轮均有内容变更（提交日 2026-12-09），但「最后更新」仍为 2026-11-16 / 11-20 / 11-23 / 11-26 / 11-29 旧日期，版本号亦未升（如 closeout 0.1、gate-rubric 2.3）。 | §六.2 只规定字段存在与格式，未明写「内容变更必须刷新」；`check_norms` 只查形态不查时效；仓内既有文件亦存在日期落后于提交日的先例。若团队约定在准入提交时统一刷新则不构成问题。**本轮相关**。依据 根 `AGENTS.md` §六.2。证据强度 语义·存疑。 |
| ⑧ 时效性 | `norms/agents-defaults.yaml:9-15` | `toolchain` 段取值（go 1.27 / java 25 / typescript 7.x / python 3.14 / bun 1.4.x / node 26.x）未逐一核实其与 2026-12 现行生态的一致性（是否存在已 EOL 或尚未发布 / 已更版）。 | 属外部生态事实；本次只核实了 Agent Skills 相关一处链接，未逐项查证各版本发布状态，按事实纪律标「未验证」，不臆断。**存量**。依据 ⑧ 外部事实核实口径。证据强度 未验证。 |

## 信息·通用项区

| 维度 | 通用项 | 说明 |
|------|--------|------|
| ② 交叉引用 | 11 条 `norm-ref-direction` advisory 的复核结论 | **非不合规**（advisory，非确定性不合规）。逐条按 §六.4 复核：`AGENTS-test.md:15`、`safety-redlines.md:51`、`verification-pipeline.md:48/54/60/64/65`、`discard-standards.md:116`、`governance-standards.md:81/137` 中义务本体均在引用方本地表述，被引文件（`AGENTS-deploy.md` / `AGENTS-test-flow.md`）在「开发/修改 deploy 或运行收口/看管/废弃」路径下加载条件成立；`closeout-orchestration.md:16` 的判据指针所向 `AGENTS-workbench.md` §六 在四类收口均涉及 worktree 操作时加载成立，本地亦已给出双向清单判据，判断为可接受，不再单列待确认。 |
| ② 交叉引用 | `norms/core` 下 docs 相对路径三套深度不一致，且存在目标形态失准 | **非不合规**（可达性属审计通用项）。同层内并存 `../docs/...`（`AGENTS-skill.md:6`）、`../../docs/...`（`norm-ownership-contract.md:56`）、`../../../docs/...`（`mode-schema.md:4,72`、`host-boundary.md:102`、`declaration-contract.md:47`）；按引用方所在目录解析，`../docs` 与 `../../../docs` 均不可达（按声明的「仓库根」基准方可解析）。另 `declaration-contract.md:4,53` 的 `../../application.md` 目标不存在（死引用，全仓无此文件）；`AGENTS-skill.md:102` 指向 `docs/technical/mode-system.md`，实际落点是 `docs/technical/mode-system/README.md`；`AGENTS-test-flow.md:121` 指向 `../defaults/agents-defaults.yaml`（实为 `norms/agents-defaults.yaml`）。建议归一为仓库根相对 + 实体路径。 |
| ③ 边界与重复 | 概念文档出处闸门（`AGENTS-docs.md` §1.3）与文章出处闸门（`AGENTS-article.md` §3.4）两处表述 | **非不合规**。复核结论：三类断言语义一致（可核实 / 观点·观察 / 文内推理）；`AGENTS-docs` 已按 §六.4 先例「本地完整表述」并注明「articles 权威仍是 §3.4、按产物分工」，属两个产物面的分工闸门；`AGENTS-article` 多的「共识 / 量化断言紧口径」为 articles 产物增量，不在概念文档闸门内。 |
| ⑤ 可执行性 | `AGENTS-test-flow.md:15`「按 §1.2 三层逐层表态」未带文件指针 | **非不合规**（信息项）。三层定义在 `AGENTS-test.md` §1.2，本文件 §1.2 是「测试证据」；句内后续又写「见 §1.1」（本文件测试计划），锚指对象不一致，建议补文件级指针。 |
| ⑤ 可执行性 | `ledger-contract.md:20`「master 侧（admit / tidy / discard / workitem-ledger）」 | **非不合规**（信息项）。`workitem-ledger` 已拆为 register / grade / close / dispatch 四 skill；该名不在旧名台账命中面（台账旧名含 `and-` 前缀），故守卫未报，但读者会找不到该能力，建议改为四件套或能力泛称。 |

## 本轮改动复核（逐文件）

| 命中面文件 | 本轮改动 | 合规判断 | 依据 / 备注 |
|---|---|---|---|
| `norms/agents-defaults.yaml` | `layout.dev_notes` 的 `host/<hostname>/` 子树补 4 类落点（`runs/`、`rollback/`、`<主题>.md`、`ledger.jsonl` 等） | **部分不合规**（P-02：与 AGENTS-docs §1.8 重复维护同一结构） | §六.5；结构本身与 `dev-notes/host/LAPTOP-54A5IK37/` 实况一致（23 份 runs、2 份 rollback、4 份主题 md、3 份台账副产物，`windows-frontdoor/` 已消除），迁移正确 |
| `norms/core/AGENTS-docs.md` | ① `**内容面**` 取值改为指向 closeout §三；② host 条补内部结构与豁免 | **不合规**（P-01 环指针、P-02 结构双写）；**待确认**（Q-01 引用方向、Q-06 元数据） | §六.7 / §六.5 / §六.4 / §六.2；新增的「`runs/` 与 `rollback/` 内按文件名时间戳区分实例，属本层豁免」为规范性规则，写法本身正确，问题仅在结构枚举的双写 |
| `norms/core/AGENTS-project.md` | §5.3 产品 tag 由 `v<主>.<次>.<补>` 改为 `<主>.<次>.<补>`（无前缀） | **合规**（元数据待确认 Q-06） | 与 `docs/architecture/compatibility.md` §7（本轮同改）同词；全仓检索无 `v<主>` 残留；`check_docs.py` 新 tag 断言对现有 3 枚 tag（1.0.0 / 1.1.0 / 1.2.0）通过；`deploy/v1` 等为端口契约版本，不属产品 tag |
| `norms/core/closeout-orchestration.md` | §三 路由表新增 `implementation` / `upstream` 两行；新增「排除留痕」段 | **部分不合规**（P-01 的反向指针仍留在 `:46`）；**待确认**（Q-04 条款空转、Q-06 元数据） | 两行能力名与 `skills/` 实有目录、`safety-redlines.md` §一入口表一致（各 1 项，映射正确）；快照同步见下 |
| `norms/core/gate-rubric.md` | 输入表「内容面」行由 5 值列举改为「闭集与审计能力路由见 closeout §三」 | **待确认**（Q-03：同表「审计报告」行仍留 4 值子集）；**合规**（指针落点正确：§三 存在） | §六.7 + check_norms 锚解析通过；快照同步见下 |
| `norms/flow/AGENTS-priority.md` | §一「取数上限」→「取数提示位」 | **合规**（语义与 §六「全量展示 / 无硬上限」及 `agents-defaults.yaml:410-412` 同词；`norms/` / `skills/` / `docs/` 检索「取数上限」0 命中；`ledger.py` 头注释同轮改为「取数提示位」） | §六.5 / §六.7；元数据 Q-06 |
| `.dsh/skills/_shared/references/closeout-orchestration.md` | 生成快照同步（对应源 `aaa427fbf9ca`），内容含新两行与排除留痕段 | **合规**（快照逐字节等于源 + 头注释；`check_core_snapshot.py` rc=0，快照 19 件） | 根 `AGENTS.md` §二「快照 [禁止] 手改」；P-01 / Q-04 的文本缺陷随源一并存在于快照，修复须改源后重生成 |
| `.dsh/skills/_shared/references/gate-rubric.md` | 生成快照同步（对应源 `04acd070f1c2`），内容含新指针行 | **合规**（快照逐字节等于源 + 头注释） | 同上；Q-03 的行同样存在于快照 |
| `.dsh/skills/_shared/tests/check_docs.py` | 新增 `check_technical_docs`（决策摘要 + `system-model.md` §锚）与 `check_product_tag_naming`（有产品 tag 才校验、`v` 前缀禁） | **待确认**（Q-05：技术方案断言收窄）；**合规**（tag 断言与 §5.3 一致且当前树 rc=0；目录/无 tag 时 skipped 的降级设计符合 F-146 教训） | §1.7 / §5.3；`docs/technical/` 五篇 README 已补 `## 决策摘要` 与「上游锚：… §N」，当前树全绿 |

**本轮专项结论**：本轮 diff 引入了 **2 条确证问题**（P-01 内容面闭集双向指针、P-02 host 结构双写）与 **6 条待人工确认**（Q-01 引用方向、Q-02 host 页摘要不全、Q-03 gate-rubric 子集残留、Q-04 排除留痕空转、Q-05 校验断言收窄、Q-06 元数据未刷新）。其余改动（tag 口径、`pick_n` 措辞、路由表接线、快照再生成、新校验器落地、存量 host 迁移）经复核未引入不合规。存量确证 3 条（P-03 旧名守卫、P-04 mode-schema 闭集、P-05 官方链接）与本轮无关，但在同一树内，准入放行时须与人确认是「带病接受」还是另行登记。

## 边界与复核说明

- 本报告只读；判定态与证据强度均为合规状态 / 证据属性，非严重度或优先级分级；不引入规范外标准与豁免，修改由人决策。
- 确定性项可复跑：`python skills/_shared/tests/check_norms.py <本 worktree 根> --format json`（应得 rc=0 / errors=0 / warnings=11）；`python skills/_shared/tests/check_skill_contracts.py`（当前 rc=1 / 旧名 2，需处置或登记 `allow` 后复跑）。
- 语义判定均可人工覆核：每条 findings 已给「文件:行 + 依据条款」；P-04 / P-05 / Q-03 涉及「同一主题是否构成第二份正文」「外部链接是否现行」的解释性判断，若复核人采用更窄口径，可降为「信息·通用项」。
- 报告依据一律引自规范正文（根 `AGENTS.md` §六 与各 `AGENTS-*.md` 条款），未引 openspec 工作台产物作为判据（change/design 仅用于本轮改动意图对照，未作为合规依据）。
