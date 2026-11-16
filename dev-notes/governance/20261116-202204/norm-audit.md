# 规范体系审计报告（and-norm-audit · 准入时刻）

- 审计对象：feature 分支树 `feature/closeout-chain-hardening` @ `2a0ef57a`（worktree：`D:\code\andops\.agents\worktrees\closeout-chain-hardening`）
- 迭代：2026.11.16-closeout-chain-hardening（18 个提交；`norms/AGENTS-test.md` 是本轮唯一改动的规范文件，+3 行）
- 审计能力：`and-norm-audit` 八维度判据（`references/audit-standards.md`；只读，不自动修）
- 审计范围：**主面** = 根 `AGENTS.md` + `norms/AGENTS-*.md`（14 份）+ `norms/agents-defaults.yaml` + `norms/retired-names.yaml`；**附面** = 承载判据的随包标准（`skills/_shared/references/**` 与四份 skill 的 `references/**`），仅用于 ②③ 边界与指针判定（判据 `./norms/AGENTS-skill.md` §四）
- 审计时刻：2026-11-16；判定档位：delivery

## 一行结论

- 确定性：7 个检查器**全部 rc=0、findings 0**；八维度 = 通过 2（①⑦）· 不通过 1（③）· 待确认 4（②④⑤⑥）· 未验证 1（⑧）；确证 1 / 待确认 7 / 信息·通用项 3。
- **可复核 CRITICAL 数 = 1**。口径（按本 skill 标准）：本 skill [禁止] 引入严重度 / 优先级分级，故「CRITICAL」取等价口径 = **确证问题区条数** = 确定性脚本失败 + 证据强度 `语义·明确`（定义见 standards：能引一条**直接覆盖**该情形的依据、无需延伸解释）。本报告该值 = 1（详 §三）。

## 八维度判定板

| 维度 | 确定性 | 语义 finding | 判定态 |
|------|--------|-------------|--------|
| ① 归属与加载 | 0 | 0 | 通过 |
| ② 交叉引用 | 0（锚 / 目标可达；跨层清单 0 输出，见 P2） | 2 待确认 | 待确认 |
| ③ 边界与重复 | — | 1 确证 | 不通过 |
| ④ 内部一致性 | 0（章号连续） | 1 待确认 | 待确认 |
| ⑤ 可执行性 / 正确性 | 0（`norm-platform-hint` advisory 无命中） | 1 待确认 + 1 未验证 | 待确认 |
| ⑥ 元数据 | 0（14 份齐全、无重复行） | 1 待确认 | 待确认 |
| ⑦ 语言政策 | 0（模态 / SHALL-MUST / 中英夹杂均 0） | 0 | 通过 |
| ⑧ 时效性 | — | 1 未验证 | 未验证 |

## 一、确证问题区

| 维度 | 位置 | 事实 | 依据 | 证据强度 | 去向 |
|------|------|------|------|---------|------|
| ③ | `norms/AGENTS-deploy.md:56-60` ↔ `skills/_shared/references/safety-redlines.md:15` | 同一规则「目标机写操作三域分工（git 归 skill · runtime 归入口 · 机器供给归 and-machine-manage）」以**规则正文**形态在两处并存：deploy §二 的第 56/58/59/60 行与 safety-redlines §二 第 15 行同构（连小节标题的括注三元式都相同），两侧各自声明权威（deploy §二 为部署域唯一权威；safety-redlines 首段声明为「安全红线单一权威」）；且 safety-redlines:15 同句写「本节不复述其正文」，与其自身复述行为不符 | `./norms/AGENTS-skill.md` §四（`norms` 规则正文 [禁止] 复述进 skill 产物，判据 [必须] 一律指针 / 活读引用）+ 根 `AGENTS.md` §六.7（主题单一权威，`AGENTS.md:116`） | 语义·明确 | 确证问题区 · 须处置（人裁决保留哪侧正文：按 `AGENTS-skill.md` §四 的先例应保 norms 侧、skill 侧改指针） |

## 二、待人工确认区

| 维度 | 位置 | 事实 | 存疑理由 | 去向 |
|------|------|------|---------|------|
| ② | `norms/AGENTS-test.md:128` | 可验判据的锚写作「容器见 `./norms/AGENTS-deploy.md` §七」；§七 是「就绪三态」（`AGENTS-deploy.md:236-247`），全节只讲就绪态处置与破坏性动作门禁，不承载「证据不入工作树」判据，且「容器」在该节无对应概念 | 锚**可达**（脚本 0 报错，因 `§七` 在 deploy 存在），但语义指向不明；疑应为 §五（一次性域，`AGENTS-deploy.md:205-219`）或 §八（清理归属）——属延伸判断 | 待人工确认区 · 人裁决 |
| ② | `norms/AGENTS-test.md:127`、`:128`（同族形态见 `:18`、`:72`、`:133`、`:142`、`:193`、`:195`、`:203`、`:220`） | 程序项目层规范以「判据 / 落点」方式引用**触发层** `AGENTS-deploy.md`，且全部置于括号内（实测同类括号承载引用 13 处，其中 test → deploy 12 处）。根 §六.4（`AGENTS.md:113`）要求「A 加载 ⇒ B 加载」不成立时义务须**本地完整表述**，并把跨层承载引用交检查器清单化供 AI 复核；而检查器对括号内引用一律豁免（`skills/_shared/tests/check_norms.py:410-411`），故清单实测 **0 输出**。同一文件 `:203` 已附「本条义务已本地完整表述」注记，本轮新增的 `:127` / `:128` **未附**同类注记 | 「括号内条款定位引用」是否属承载义务、收口场景下 deploy 是否必然同时加载（其触发条件含「运行收口 / 看管 / 废弃 skill」），属语义判定；清单 0 输出使该义务未经复核 | 待人工确认区 · 人裁决 |
| ⑤ | `norms/AGENTS-test.md:128` | 判据为「目标机该分支工作树 `git status --porcelain -uall` 输出为空即合规」；该命令**不含** `--ignored`，证据若落在被忽略路径，输出为空 → 判据误判合规；同仓 `skills/_shared/references/safety-redlines.md:33` 的同类取证判据要求 `--ignored=matching -uall` 且对 `!! <目录>/` 二次展开 | 本条规则自称的范围是「未跟踪证据致 `git worktree remove` 被拒」，忽略件不在该致因内（且只含忽略件的现场移除会静默连带删除）；是否需扩展判据口径属裁决 | 待人工确认区 · 人裁决 |
| ⑤ | `norms/AGENTS-skill.md:4` | 断言「Anthropic 2025-10 发布；2025-12-18 起为跨平台开放标准」，所在出处为 `https://skill.md/`；实拉该 URL 现重定向至 `https://agentskills.io/home`，其页面仅述「originally developed by Anthropic, released as an open standard」，**未载**所述两个日期 | 依赖外部事实、无法据给定出处核实（非判定为假）；按 §六.6 事实纪律应附可核出处或标「未验证」 | 待人工确认区 · 人裁决 |
| ⑥ | `norms/AGENTS-test.md:224-225` | 本轮 `95831520` / `79699e51` 在该文件新增 `:127-128` 两行，而文末仍为「最后更新 2026-11-14 / 版本 2.14」（与 master 同值，未提升） | `AGENTS.md` §六.2 只规定字段**存在**与不重复，未规定内容变更必须同步更新；本仓既有审计实践（上轮 W3）按「改内容须更新元数据」处置，属口径延伸 | 待人工确认区 · 人裁决 |
| ④ | `norms/AGENTS-deploy.md:184` ↔ `norms/AGENTS-deploy.md:251` | 同一「`分支` 对象数」两处口径不一：§四 为「**四对象**」（目标机工作树 + `ns` + 镜像 tag + 外部入口 host）；§八 为「**三对象**」，而其下三款含「集群一次性负载」、不含 host | 「派生对象集」与「回收对象集」是否应同闭集无明文；`norms/agents-defaults.yaml` 与关键词清单已把「回收三对象」当稳定术语使用，读者无法判定哪个闭集权威 | 待人工确认区 · 人裁决 |
| ⑧ | `norms/AGENTS-skill.md:11` | 引用源 `https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices` 实拉出现**跨源重定向**到 `https://www.anthropic.com`，未取得所述「最佳实践」正文 | 疑权威源已迁移，但无法确认新地址即等价正文（核不了按事实纪律标注） | 待人工确认区 · 人裁决 |

## 三、信息·通用项区

| 维度 | 通用项 | 说明 |
|------|--------|------|
| ② | 锚解析的兜底口径 | `check_norms.py:242-250` 以「同句最近 `.md` 引用 + 根 `AGENTS.md` §六 列表」为候选集，任一命中即放行；这是 P1 类「锚可达但语义指向错位」在脚本侧无红的原因（**非不合规**，属检查器设计边界） |
| ② | 引用形式并存 | `safety-redlines.md:5` 声明「引用基准 = 仓库根（`./norms/...` 按仓库根解析）」，正文同用该形；`closeout-orchestration.md:15/26/43` 则用 `../../../norms/...`（真相对路径）。两形均可达、各自可解释，故按通用项记录（**非不合规**） |
| ⑦ | SHALL/MUST 整文件豁免 | `check_norms.py:64` 将 `AGENTS-writing.md` 整体列为豁免文件；该文件 `:197-204` 的 MUST/SHALL 均为翻译表词条（**非违规**），但豁免为文件级而非反引号 token 级，其后若该文件新增散文 MUST 不会被检出（**非不合规**，属检查器护栏宽度） |

## 附录 A：确定性检查器 rc

| 脚本名 | rc | 备注 |
|--------|----|------|
| `skills/_shared/tests/check_norms.py <分支树根>` | 0 | `findings=[]`、`errors=0`、`warnings=0`；13 条检查项全列（含 ⑪ 跨层承载引用清单，0 输出），参数传**仓库根**而非 `norms` 目录 |
| `skills/_shared/tests/check_skill_contracts.py` | 0 | 契约守卫 0 命中（四面 / 旧名 / 模态 / 章结构 / frontmatter / 模板声明 / 模式 / 收口链） |
| `skills/_shared/tests/check_contracts.py <根>` | 0 | `[contracts] OK` |
| `skills/_shared/tests/check_docs.py <根>` | 0 | `[docs] OK` |
| `skills/_shared/tests/check_no_action_verbs.py` | 0 | 共享契约危险动作字面 0 命中 |
| `skills/_shared/tests/check_lifecycle_object_list.py <根>` | 0 | A=26 对象类型 / B=24 动作 / 3 个实例文件 |
| `skills/_shared/tests/check_skill_copy_sync.py` | 0 | 副本同步 0 处不一致（本 worktree 仅 1 个宿主镜像 `.dsh/`；`.opencode/` 不在本树，未纳入镜像面） |

- 解释器：Windows `python` 3.12.10；全部检查器均为纯 Python，**无需 POSIX bash**，本轮无「不可执行」项。

## 附录 B：口径与边界

- 判定态词表、证据强度词表、rollup 与确证区准入均以 `and-norm-audit/references/audit-standards.md` 为唯一权威；本报告不引入严重度 / 优先级分级。
- **去向闭集**：本 skill 标准**未定义**「处置动作」闭集（明确「修改由人决策」），故去向以标准内唯一的处置词表——**三分区归属**——作闭集：`确证问题区 · 须处置` / `待人工确认区 · 人裁决` / `信息·通用项区 · 非不合规`。
- 只读声明：未修改分支树任何受跟踪文件；本轮唯一写入为本报告。

**最后更新**：2026-11-16
**版本**：1.0
