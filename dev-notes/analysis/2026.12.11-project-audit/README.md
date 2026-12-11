# 项目审计报告（全量点名 · 第二轮）

> 身份锚（entry_fingerprint）：branch = `master`；worktree = `D:\code\andops`（主检出，HEAD `a02bdce4`）；host = `LAPTOP-54A5IK37`；session = `session-d8fda88a-7994-4e76-84a0-14d570059a7f`
> 执行入口：用户点名 `aind-project-audit`（未带参数 → scope = 全量非 blocked 格，root = `D:\code\andops`）；审计窗口 = git 区间 `bef11ac6..HEAD`（329 文件）
> 工具：`skills/aind-project-audit/`（矩阵抽取自 `norms/core/AGENTS-audit.md` §三；机械脚本 footer_freshness / tag_closeout；确定性 checker check_norms / check_skill_contracts / check_docs 绝对路径运行）
> 日期：2026-12-11

## 一行结论

全量 25 格跑毕：22 格通过、3 格不通过（N2 新确证 1 处死锚；C1 / C2 / C6 为在途问题现场仍在或扩面）、3 格不适用（U1–U3 无活动 change）、1 格未验证（BC1 候选格仅完成抽查盘点）；6 格 blocked 照录；2026-12-10 两批关闭行 24 条复审全部通过、0 复发。

## 适用性结论（docs-face / code-face 三态）

- 文档面：**适用**——docs 层存在，审计窗口触及 docs/ 15 文件（依据：`git diff --name-only bef11ac6..HEAD` 含 docs/charter.md、docs/architecture/{system-model,technology}.md、docs/reference/{contracts/evidence.md, contracts/report.md, loops.md, mode-matrix.md, norm-map.md, objects.md, report-schemas.md, skill-map.md}、docs/user-guide/operator.md）。
- 代码面：**适用**——窗口触及 skills/（新增 aind-project-audit 全套、四审计 skill 退役、ledger.py 与守卫改动）与规范面。
- change 面：**不适用**——`openspec/changes/` 仅 `archive/`（2026-12-11 实测），无活动 change；存量 change 不回填（`skills/aind-project-audit/references/change-face.md` §适用范围）。

## 循环对账表（五态）

| 态 | 数量 | 说明 |
|---|---|---|
| 新发现 | 2 条 finding + 1 条存疑 | N2 死锚（AGENTS-docs.md:101 自指「本文件 §三」不存在）；C1 扩面候选 25 条（F-205 之外）；D3 映射表覆盖缺口入待人工确认区 |
| 在途 | 2 条 | F-205 → C1（待修，2026-12-11 登记）；F-206 → C2（待修，2026-12-11 登记）；台账开放行对拍一致 |
| 待复审 | 24 行通过 / 0 复发 | 2026-12-10 两批关闭行中归属 N/D/I/C 格的行逐条复跑（见复审批），关闭全部真实 |
| 已沉淀 | 0 | 无格子毕业（C7 沉淀归宿 = N3 机械层，仍 blocked） |
| 未检查面 | 6 格 + 1 候选 | C3（blocked_by=checker 自描述清单）/ C4（孤儿判定标准）/ C5、C11（与 N1 盘点）/ C7（白名单）/ C9（blocked_by=F-206）/ BC1（候选格，本轮仅抽查盘点，立废待全量） |

上轮「待登记清单」遗留核对：smoke 报告（`dev-notes/analysis/2026.12.11-project-audit-smoke/README.md`）第 1 条（C6 46 条候选汇总登记）经台账全册检索 **0 命中，仍未登记**——本报告待登记清单重申。

## 各格判定板（每格一行判定态）

| 格 | 判定态 | 依据（一句话） | 关键证据指针 |
|---|---|---|---|
| N1 | 通过 | 机械 rc=0；路由表与仓现实一致，审计触发行与机械信号在场 | `check_norms.py` errors=0；`AGENTS.md` §二.2 审计行；`norms/agents-defaults.yaml:512-515` |
| N2 | **不通过** | 1 条确证死锚：AGENTS-docs.md:101 自指「本文件 §三」，文件内无 §三 | 见确证问题区 F-1 |
| N3 | 通过 | 有界抽查无双写现场：术语五义单源、内容面闭集单向分工、host 结构单源 | `AGENTS-glossary.md:84-92`；`closeout-orchestration.md:46`；`AGENTS-docs.md:149` |
| N4 | 通过 | 已知矛盾点修复后无复发；抽样范围 = priority / workbench / docs 三文件 | `AGENTS-priority.md:22,:101,:114`；`AGENTS-workbench.md:12-13` |
| N5 | 通过 | 示例与条款修复在场；抽样范围 = AGENTS-skill / mode-schema / retired-names | `AGENTS-skill.md:24`；`mode-schema.md:18,:60` |
| N6 | 通过 | 机械 rc=0；版本锚分派明确 | `AGENTS.md:152`（frontmatter 唯一锚 + 禁双锚） |
| N7 | 通过 | 模态 / 禁用词机械 0 命中；抽查模态由标记承担、加粗不承载模态 | `check_norms.py` 复述回潮 0；`safety-redlines.md:68-74` |
| N8 | 通过 | tag 命名 / Node 基线 / 官方链接与现行生态一致 | `compatibility.md:105`；`cli/package.json:23-24`；`AGENTS-skill.md:13` |
| D1 | 通过 | 窗口触及 docs 文件落点均在抽取模型内，无未定义类型 | architecture 枚举 `AGENTS-docs.md:33-47`；契约投影 `:46` |
| D2 | 通过 | 页脚组成、技术方案决策摘要、概念文档真值锚声明行均在场；check_docs 绿 | `check_docs.py` rc=0；5 篇 `docs/technical/*/README.md:9-10`；`docs/concepts/product-philosophy/README.md:3`（concepts 全量 1/1） |
| D3 | 待确认 | add-project-audit-system 映射义务履行存在两条语义·存疑 | 见待人工确认区 Q-1 |
| I1 | 通过 | 声明源间无同实体冲突：skill 计数 26 = mode-matrix 导语 26 = 目录实数 26 | `openspec/config.yaml:4-36`；`docs/reference/mode-matrix.md:5`；`skills/aind-*` 实数 26 |
| I2 | 通过 | 新 change 声称产物全部在场（空头设计 0） | `norms/core/AGENTS-audit.md`；`skills/aind-project-audit/**`；`retired-names.yaml:208-219`；四退役目录 Test-Path=False |
| I3 | 通过 | 新增文件落点均在 context 声明内；一处声明粒度不足注记 | 见待人工确认区 Q-2 |
| I4 | 通过 | 窗口改动与契约对齐（有界：ledger.py + 新 skill 面），无跑偏现场 | `ledger.py:1032,:1048`（F-189/F-190 修复注记） |
| U1 | 不适用 | 无活动 change 对象 | `openspec/changes/` 仅 `archive/` |
| U2 | 不适用 | 同上 | 同上 |
| U3 | 不适用 | 同上 | 同上 |
| C1 | **不通过** | 29 条候选：F-205 覆盖 4 篇在途未修 + 25 条面外扩候选 | 见确证问题区 F-2 |
| C2 | **不通过** | F-206 在途，现场仍在（D-06 / D-20 行零关联） | 见确证问题区 F-3 |
| C6 | **不通过** | 46 条缺归档候选未核，上轮登记候选悬空 | 见确证问题区 F-4 |
| C10 | 通过 | 产出 = 草案：行动面分布可由声明面判据解释 | 见证据附录 C10 |
| BC1 | 未验证 | 候选格首跑抽查 2 件产物在场（6/6 核对项通过），全量未盘 | 见证据附录 BC1 |
| C3/C4/C5/C7/C9/C11 | 未检查面 | blocked 格照录，不静默跳过 | 矩阵 `AGENTS-audit.md:93-99`（阻塞条件原样） |

rollup 依据：`audit-run-standards.md` §四（存在确定性失败 → 不通过；存在语义·存疑且无确证 → 待确认；存在未验证 → 未验证）。

## 确证问题区（T4 事实与 T1 判断分列）

### F-1（N2）AGENTS-docs.md 文件内死锚：自指「本文件 §三」不存在

- **T4 事实**：`norms/core/AGENTS-docs.md:101` 写「文档的修改时机……由本文件 §三 变更-文档映射规则定义」；该文件全文仅一个二级标题 `## 一、规范`（:8，§1.1–§1.8），无 §二 / §三。变更-文档映射规则实际在 `norms/flow/AGENTS-docs-flow.md:53`（§二）。确定性 checker（check_norms rc=0）未覆盖此类自然语言文件内自指，属机械覆盖缺口（如实记录，不作义务主张）。
- **T1 判定**：不合规——引根 `AGENTS.md` §六.4（引用用相对路径 + §x.y 锚，文件内小节亦然）与本格断言「引用格式合规、无死链」；引用目标在文件内不存在 = 死锚。
- **证据强度**：确定性（文件结构可数）。
- **复现**：`python -c "import re;print([l for l in open('norms/core/AGENTS-docs.md',encoding='utf-8') if l.startswith('## ')])"`；`grep -n "本文件 §三" norms/core/AGENTS-docs.md`
- **建议类型**：F（领域：规范）。

### F-2（C1）页脚「最后更新」落后候选扩面：29 条（F-205 覆盖 4 条，面外 25 条）

- **T4 事实**：`footer_freshness.py --root .` 扫 34 篇、候选 29 条；Top：`docs/architecture/technology.md`（21d）、`docs/user-guide/operator.md`（21d）、`docs/getting-started/quick-start.md`（20d）、`docs/reference/contracts/{evidence,report}.md` 与 `docs/reference/report-schemas.md`（各 19d）、三篇 technical README（各 17d）。F-205 证据 4 篇（quick-start + 三篇 technical）问题仍在（未修复）。
- **T1 判定**：不合规——引矩阵格子 C1 断言（`AGENTS-audit.md:89`「页脚『最后更新』≥ 最后实质修订日」）；「最后更新」日期语义钉死仍属 F-205 去向未交付项。
- **证据强度**：确定性（脚本判定）。
- **复现**：`python skills/aind-project-audit/scripts/footer_freshness.py --root .`
- **建议类型**：F（并入 F-205 扩面或另立，由人裁决）。

### F-3（C2）已拒绝决策与交付事实零关联：F-206 现场仍在

- **T4 事实**：`dev-notes/backlog.md:28`（D-06 已拒绝，理由句「3.x 以 mode 级声明 + checker 消解命令面问题」留行内）与 `:32`（D-20 已交付「一 mode 一 skill 拆包落地 17 → 28」）两行之间无交叉引用 / 反转链接；`norms/core/ledger-contract.md` 状态闭集无改判语义（F-206 证据指针经 HEAD 复核在场）。
- **T1 判定**：不合规——引矩阵格子 C2 断言（`AGENTS-audit.md:90`「已拒绝决策被交付须留可追溯反转链接」）；F-206（待修）未修复，问题现场与登记时一致。
- **证据强度**：确定性 + 语义·明确。
- **复现**：`git log -S "D-06 已拒绝" -- dev-notes/backlog.md`；读 `dev-notes/backlog.md:28` 与 `:32` 对拍。
- **建议类型**：无新登记（F-206 在途，保持待修）。

### F-4（C6）tag 区间合并缺归档闭环候选 46 条，上轮登记候选悬空

- **T4 事实**：`tag_closeout.py --root .`：tags 3 个（1.0.0 / 1.1.0 / 1.2.0），区间合并 194 条 → 主干同步免核后缺归档候选 46 条（1.0.0..1.1.0 区间 7 条、1.1.0..1.2.0 区间 5 条、1.2.0..HEAD 区间 34 条），台账列全部「未核」；上轮 smoke 报告建议的汇总登记行经台账全册检索 0 命中（issues.md / backlog.md / 事件流 2026-11、2026-12 均无）。
- **T1 判定**：不合规——引矩阵格子 C6 断言（`AGENTS-audit.md:91`「每个已发布 tag 区间的合并有归档与台账闭环」）；候选含历史合并形态多样性（smoke 已列口径复议点），逐条核验前按候选计数报告。
- **证据强度**：确定性（脚本判定，逐条 [未核] 标注）。
- **复现**：`python skills/aind-project-audit/scripts/tag_closeout.py --root .`
- **建议类型**：F（1 条汇总登记，沿用上轮建议）。

## 待人工确认区（语义·存疑与通用项，[禁止] 视为确证不合规）

- **Q-1（D3）变更-文档映射表无「skill 增删」行**：`norms/flow/AGENTS-docs-flow.md:57-68` 映射表十行均不含 skill 体系增删；add-project-audit-system（skill 新增 + 四 skill 退役）未触发任何映射行，实际以 `docs/reference/skill-map.md` 与 `mode-matrix.md` 投影更新承载（两文件窗口内已更新）。skill-map / mode-matrix 的更新义务各自有权威（`AGENTS-skill.md:104` 等），映射表不覆盖该变更类型是覆盖缺口还是豁免，需人裁。存疑理由：依赖「skill 增删属内部变更」的延伸解释，规范无明文。
- **Q-2（I3）skill 自带 scripts/tests 子结构的声明粒度**：`openspec/config.yaml:27` 声明「新增 skill 放 skills/<name>/（含 SKILL.md + references/）」；本次新增 skill 含 `scripts/` 与 `tests/` 子结构（仓内先例：`aind-article-validate` 等同形态）。判「声明粒度不足，需人工确认」，不判 I3 不合规。
- **通用项（N2）**：check_norms 输出 12 条「跨层承载引用嫌疑（v1 清单，供 AI 复核）」+ 2 条退役层名迁移记录 note——checker 自述为嫌疑清单供复核，按 norm-face N2 判定口径「可达命中报告为通用项，不表述为不合规」，原样移交复核清单（本轮抽查 `AGENTS.md:152` 等条，主义务均已在本地完整表述）。

## 复审批（关闭行所属格子本轮复跑，关闭真实性验证）

| 行 | 结论 | 证据指针 |
|---|---|---|
| F-14 | 通过 | 审计面入口闭集声明（`AGENTS-audit.md:23`）+ 路由表审计行 |
| F-37 | 通过 | `AGENTS-priority.md:114`（「两处时点不同，不构成矛盾」） |
| F-42 | 通过 | 审计面适用性三态声明（`docs-face.md:12-21`）+ 域外排除（`AGENTS-audit.md:101-103`） |
| F-58 | 通过 | `AGENTS-deploy.md:295,:299`（机器取值口径三态，覆盖 `openspec/specs/**`） |
| F-88 | 通过 | `AGENTS-glossary.md:84-92` 五义限定词表；`readiness-standards.md:69` CARRIER 限定标注 |
| F-106 | 通过 | `AGENTS-skill.md:24`（示例动作 = provision） |
| F-110 | 通过 | `compatibility.md:105`（tag 口径 `<主>.<次>.<补>` 无前缀，与实际 tag 一致） |
| F-111 | 通过（窗口注记） | 页脚 1.2.0；最后内容提交 fbcbeb73（2026-12-09）属未发布 1.3.0——按 `AGENTS-docs.md:92`「打 tag 前 [必须] 刷」，现处合规窗口；1.3.0 打 tag 前须补刷 |
| F-112 | 通过 | `AGENTS.md:152`（SKILL.md frontmatter 版本唯一锚 + 禁双锚） |
| F-113 | 通过 | `AGENTS-priority.md:22,:101`（全量展示 / pick_n 仅推荐提示位，两处一致） |
| F-146 | 通过 | `check_norms.py:627-647`（声明位取 mode-matrix 唯一投影，判据引 AGENTS-skill.md §7.2） |
| F-147 / F-178 | 通过 | `norms/flow/*.md` 内 `../core/` 层内基址 0 命中（基址统一完成） |
| F-148 / F-198 | 通过 | `AGENTS-skill.md:104`（唯一投影措辞）；`docs/getting-started` 个人绝对路径 0 命中；`docs/reference/norm-map.md` 页脚已刷 1.3.0（2026-12-11） |
| F-154 | 通过 | 5 篇 `docs/technical/*/README.md` 均含 `## 决策摘要`（:9-:10） |
| F-155 | 通过 | `dev-notes/host/` 均为 `<hostname>/` 形态（`LAPTOP-54A5IK37/`，主题文件居主机目录内） |
| F-189 | 通过 | `ledger.py:1032`（F-189 归一注记）+ `:1829,:1849,:1866,:1883` 分册 closed_header |
| F-190 | 通过 | `ledger.py:1048`（结构化引用列 retype 改写）+ `:1461-1464`（变更列白名单含 关联） |
| F-191 | 通过 | `check_lifecycle_object_list.py:40-42,:190`（FROZEN_STATES 豁免 + 别名归一注记） |
| F-192 | 通过 | glossary 五义表 + 新词准入（:79-:92）；safety-redlines 三删除通道单义（:68-:71） |
| F-193 | 通过 | `closeout-orchestration.md:46`（唯一权威声明 + AGENTS-docs §1.8 只声明「要写」）；`AGENTS-docs.md:149`（host 结构单源 defaults） |
| F-195 | 通过 | `AGENTS-workbench.md:12-13`（「不论规模」免 change vs「其余」阈值，互斥解消）；取值单源 `agents-defaults.yaml:520-521` |
| F-196 | 通过 | `AGENTS.md` §2.3 注记（机械信号只出「应加载清单」，§二 仍唯一权威） |
| F-197 | 通过 | 归档 design D1 裁决在场（`archive/2026-12-10-fix-retired-ledger-and-schema/design.md:18,:24-26`：不为 and-version-release 造映射，系未建能力拟定名；and-env-ready 已由 `retired-names.yaml:110-112` 单独覆盖）；mode-schema 闭集一致（:18 = :60）；链接已修（AGENTS-skill.md:13） |
| F-199 / F-200 | 通过 | 判据定义交付（`AGENTS-docs.md:151` 逐项引用 + 确认人格式）；存量不追溯（归档 tasks 1.4，两个历史 plan 不回改） |

## 待登记清单（稳定小节，登记由人触发 `aind-workitem-register`）

| # | 一句话 | 证据（短指针） | 建议类型 |
|---|---|---|---|
| 1 | AGENTS-docs.md:101 自指「本文件 §三 变更-文档映射规则」死锚（文件无 §三；映射规则实际在 norms/flow/AGENTS-docs-flow.md §二），引用目标不存在 | `norms/core/AGENTS-docs.md:101`；`norms/flow/AGENTS-docs-flow.md:53`；复现：`grep -n "本文件 §三" norms/core/AGENTS-docs.md` | F |
| 2 | C1 扩面：页脚「最后更新」落后候选 25 条（F-205 覆盖 4 篇之外），Top 为 technology.md / operator.md 各 21d、contracts 三篇 19d | `python skills/aind-project-audit/scripts/footer_freshness.py --root .`（29 条全表） | F（建议并入 F-205 扩面，人裁并单或另立） |
| 3 | C6 首跑遗留 + 本轮复跑：3 个已发布 tag 区间 46 条合并缺归档对账候选，台账零登记 | `python skills/aind-project-audit/scripts/tag_closeout.py --root .`；区间 `1.2.0..HEAD` 34 条 | F（1 条汇总登记，沿用上轮建议） |
| 4 | 变更-文档映射表（AGENTS-docs-flow §二）无「skill 增删」行：skill 新增 / 退役的文档映射落点（skill-map / mode-matrix 投影）未入表，依赖人工裁量 | `norms/flow/AGENTS-docs-flow.md:57-68`；迭代 add-project-audit-system 实例（skill-map.md / mode-matrix.md 窗口内已更新） | D |

## 证据附录

### 机械脚本与 checker 原始结论（T4）

- `footer_freshness.py --root .`：扫描 34 篇，C1 候选 29 条（差值 = 最后提交日 − 页脚日）。
- `tag_closeout.py --root .`：tags 3 个，区间合并 194 条，主干同步免核若干，缺归档候选 46 条（逐条「台账：未核」）。
- `check_norms.py D:\code\andops`：**errors=0 warnings=12**（12 条均为「跨层承载引用嫌疑」v1 嫌疑清单；另有 2 条退役层名迁移记录 note，属允许形态）。
- `check_skill_contracts.py`：**0 处命中**（四面 0 / 旧名 0 / 模态 0 / 章结构 0 / 引擎绑定 0 / 入口锚点 0 / frontmatter 0 / 模板声明 0 / 模式 0 / 收口链 0）。
- `check_docs.py D:\code\andops`：**[docs] OK**（rc=0）。

### C10 行动面分布对拍（产出 = 草案，T3 陈述）

- 事件流统计（`dev-notes/ledger/events/events-2026-{11,12}.jsonl`，695 条）：register 217 / close 240 / reject 7 / dispatch 185 / update 37 / grade 1 / retype 8；分册 F 559 / D 131 / T 3 / M 2。
- 草案结论：行动面分布与声明面可解释——close > register 与 2026-12-10 批次化收口（clear-open-workitems 20 change 一批）一致；reject 仅 7 条且均带人裁记因；M 册 2 事件与 D-50 判型修订后 M 册路线图定位一致（此前空转，存量 retype 4 笔入册）；T 册 3 事件为判型新启用册；grade 1 次反映「评分随登记写入、独立定级按需」的现状，与 AGENTS-priority 的触发面（登记问题、定级需求、排批次）不冲突。未发现声明面无法解释的行动形态。

### BC1 候选格首跑盘点（抽查，全量未盘）

- 样本 1：`archive/2026-12-11-add-project-audit-system/tasks.md` 声称产物逐项在场——`norms/core/AGENTS-audit.md` ✓；`skills/aind-project-audit/`（SKILL.md + references 四件 + scripts 三件 + tests 两件）✓；`retired-names.yaml:208-219` +4 行 ✓；`agents-defaults.yaml:512-515` 触发信号 ✓；四退役目录不存在 ✓；「5 审计」措辞活跃面（skills/ + docs/）0 命中 ✓；skill 计数 26 = mode-matrix 导语 ✓。
- 样本 2：`archive/2026-12-10-fix-retired-ledger-and-schema` 声称产物在场——结构守卫并入 check_skill_contracts（本轮实跑 0 命中含旧名类）✓；retired-names 无重复 `new` 键（本轮全文读校）✓；mode-schema readiness 对齐 ✓；AGENTS-skill.md 链接已修 ✓。
- 立废建议（供人裁决）：格子可立，判定命令为存在性扫描、成本低；全量盘点（约 100+ 归档 change）建议随下轮点名单格执行，本轮不计入确证。

### 关键复现命令全集

```bash
python skills/aind-project-audit/scripts/footer_freshness.py --root .
python skills/aind-project-audit/scripts/tag_closeout.py --root .
python skills/_shared/tests/check_norms.py . --format text
python skills/_shared/tests/check_skill_contracts.py
python skills/_shared/tests/check_docs.py .
git log -S "D-06 已拒绝" -- dev-notes/backlog.md
git diff --name-only bef11ac6..HEAD          # 审计窗口文件面（329 文件）
grep -n "本文件 §三" norms/core/AGENTS-docs.md   # F-1 死锚
```

### 审计纪律声明

- 本轮只读：未修改任何被审计对象，未写台账；报告为本 skill 唯一写产物。
- 判定依据一律引自规范正文 / 矩阵格子断言 / 分域 references；未引入严重度 / 优先级分级，未发明豁免。
- blocked 格（C3 / C4 / C5 / C7 / C9 / C11）未执行、照录阻塞条件计入未检查面；关闭行所属格子已按复审规则复跑。

**最后更新**：2026-12-11
**版本**：1.0.0
**相关文件**：../2026.12.11-project-audit-smoke/README.md（上轮冒烟）、../../../norms/core/AGENTS-audit.md（矩阵唯一权威）
