# 项目审计报告（全量点名 · 第三轮）

> 身份锚（entry_fingerprint）：branch = `master`；worktree = `D:\code\andops`（主检出，HEAD `3e94267e`）；host = `LAPTOP-54A5IK37`；session = `session-01740a34-6d5c-4b88-9cf1-40821afe604f`（宿主无自映射通道，按会话目录新建时刻 2026-12-13T00:08:21 对齐本轮起跑判定）
> 执行入口：用户点名 `aind-project-audit`（未带参数 → scope = 全量非 blocked 格，root = `D:\code\andops`）；审计窗口 = git 区间 `a02bdce4..3e94267e`（107 文件：dev-notes 74 / openspec 10 / skills 9 / .dsh 9 / norms 4 / docs 1）
> 工具：`skills/aind-project-audit/`（矩阵抽取自 `norms/core/AGENTS-audit.md` §三 v1.2；机械脚本 footer_freshness / tag_closeout / tree_view；确定性 checker check_norms / check_skill_contracts / check_docs 绝对路径运行）
> 日期：2026-12-13

## 一行结论

矩阵 29 格，本轮跑 27 格非 blocked：18 格通过、5 格不通过（C1 / C2 / C6 在途现场未动，D3 缺口已裁为需求在途，C4 新确证取值段缺位）、1 格待确认（C11）、3 格不适用（U1–U3 无活动 change）、2 格 blocked 照录；上轮 blocked 的 C3 / C4 / C5 / C11 / BC1 本轮解阻首跑（C5 / C3 / BC1 通过，C4 出 1 条新确证，C11 存疑入人裁）；上轮待登记 4 条全部于 2026-12-11 当天登记（悬空 0）；12-11 后台账零 close 事件，无新增复审行；F-210（N2 死锚）修复已随 `b90b1f0e` 落地、台账待关。

## 适用性结论（docs-face / code-face 三态）

- 文档面：**适用**——本轮 diff 触及 docs/ 1 文件 `docs/reference/norm-map.md`（审计行描述更新 + 页脚刷新，`git diff a02bdce4..3e94267e -- docs/reference/norm-map.md`），走三关（面窄，按窗口触及面判定）。
- 代码面：**适用**——窗口触及 skills/ 9 文件（`skills/aind-project-audit/` 编排与细则 4 件 + `_shared` 引擎 2 件 + 测试 3 件），四类声明源抽取对照。
- change 面：**不适用**——`openspec/changes/` 仅 `archive/`（2026-12-13 实测），无活动 change；存量 change 不回填（`skills/aind-project-audit/references/change-face.md` §适用范围）。

## 循环对账表（五态）

| 态 | 数量 | 说明 |
|---|---|---|
| 新发现 | 1 条确证 + 2 条存疑 | C4：`audit.tree_view.whitelist` 取值段规范声明在、defaults 缺位（确证）；C11 CHANGELOG 触发面、C4 候选类裁决（存疑，入待人工确认区） |
| 在途 | 5 条对拍一致 | F-205→C1（待修，页脚 4 篇现场仍未动）；F-206→C2（待修，D-06/D-20 零关联仍在）；F-211→C6（46 条候选零复核）；D-53→D3（映射表 skill 行仍缺）；F-210→N2（**修复已落地** `b90b1f0e`，台账行待关） |
| 待复审 | 0 新增 | 2026-12-11 之后台账事件流零 close（`dev-notes/ledger/events/events-2026-12.jsonl` 末事件 2026-12-11T22:44）；上轮 24 行复审通过在案，无新增关闭行 |
| 已沉淀 | 0 格毕业 | C3 / C4 / C5 / C11 / BC1 由 blocked 转就绪（iterate-audit-capability + harden-audit-capability 解阻，矩阵 v1.2），本轮全部首跑——属解阻非沉淀 |
| 未检查面 | 2 格 | C9（blocked_by=F-206）、C7（blocked_by=白名单，沉淀归宿=N3 机械层） |

- **上轮清单悬空核对：0**——上轮待登记 4 条全部于 2026-12-11 当天登记：死锚 → F-210（22:44）；C1 扩面 → F-205 update 并入（22:44）；C6 汇总 → F-211（22:44）；映射表 skill 行 → D-53（22:44，accept 否决改受理）。smoke 报告遗留项（C6 汇总）同由 F-211 承载。12-11 后另登记：F-206（C2 修复）、D-52、F-207 / F-208 / F-209（文章域）、M-03 update——均为在途开放行。
- **偏离对拍基线**：上轮未落树快照（偏离词族扫描基线缺位），本轮起随报告落盘 `tree-snapshot.json`（节点 193 / 边 1416，2026-12-13）作为下轮基线，下轮按 §2.1 偏离词族做跨轮 diff。

## 各格判定板（每格一行判定态）

| 格 | 判定态 | 依据（一句话） | 关键证据指针 |
|---|---|---|---|
| N1 | 通过 | 机械 rc=0；成员计数三方一致（core 27 = §二 27、flow 8、team 13+README）；多源互检 0 diff | `check_norms.py` errors=0；`norms/core/` 实数 27；C5 互检 match=true |
| N2 | 通过 | F-1 死锚已修复（自指 §三 → 改指 `AGENTS-docs-flow.md` §二，随 `b90b1f0e` 入树）；机械 errors=0 | `norms/core/AGENTS-docs.md:101`；`grep "本文件 §三"` 0 命中；warnings=12 嫌疑清单沿用通用项口径 |
| N3 | 通过 | 候选对 12 组（pool 未截断）全为同目录形态家族，顶对实核非同题双写 | `tree_view` candidates；`design-audit-report.md` vs `implementation-audit-report.md`（设计文档体系 vs 实现侧两类报告） |
| N4 | 通过 | 窗口规范 4 文件无矛盾现场；C4 段缺位属「声明 vs 取值缺位」（P3 断层），归 C4 格不双记 | `AGENTS-audit.md:40` vs `agents-defaults.yaml`（见 F-5，唯一归属 C4） |
| N5 | 通过 | 树缺陷词族四判定判据可执行（词族表 + 判据列明确）；C4 断言经 tree_view 四扫描实跑兑现 | `AGENTS-audit.md:36-45`；`tree_view.py` 四类扫描输出 |
| N6 | 通过 | 机械 rc=0（版本锚存在与格式 checker 承担） | `check_norms.py` errors=0 |
| N7 | 通过 | 模态 / 禁用词机械 0 命中；窗口新增条款模态由标记承担 | `check_norms.py` 复述回潮 0；`AGENTS-audit.md:117`（域外排除「不设检查项」为普通陈述） |
| N8 | 通过 | 窗口规范引用目标在场（AGENTS-audit 引 defaults 段主段在场、子段缺位归 C4 唯一归属）；版本声明新鲜（v1.2 / 2026-12-12） | `AGENTS-audit.md:216-217`；`agents-defaults.yaml` audit 段 |
| D1 | 通过 | 窗口唯一 docs 文件 norm-map.md 落点 `docs/reference/` 符合抽取模型 | `AGENTS-docs.md` reference 落点；`docs/reference/norm-map.md` |
| D2 | 通过 | 页脚三件（最后更新 / 版本 / 相关文件）在场且刷新；check_docs 绿 | `norm-map.md:102-104`；`check_docs.py` rc=0 |
| D3 | **不通过** | 变更-文档映射表仍无「skill 增删」行（D-53 已裁为缺口并受理，现场未修） | `norms/flow/AGENTS-docs-flow.md` §二映射表（grep 'skill' 0 命中）；D-53 在途 |
| I1 | 通过 | 声明源间无同实体冲突：skill 计数 26 三源同值；窗口改动均落 `aind-project-audit` + `_shared` 声明面内 | C5 互检 26/26；`openspec/config.yaml:8,27` |
| I2 | 通过 | 双 change（iterate / harden-audit-capability）声称产物全部在场（BC1 全量核对中该两 change 缺失件 0） | `tree_view` 叶在位：452 归档 change 中 2026-12-12 两 change 0 叶缺 |
| I3 | 通过 | 窗口新增文件均落声明面内（`_shared/tests/` 守卫有声明；per-skill tests/ 粒度注记延续 Q-2） | `config.yaml:8`（_shared tests/ 守卫）；`config.yaml:27`（粒度注记，见待人工确认区 Q-2 续） |
| I4 | 通过 | 窗口 diff 与 change 声明对齐（C3 解阻 + 锚归属双候选 + tree_view 精度 + F-210 文本修复，提交注记与 tasks 一致） | `b90b1f0e` 提交注记；`archive/2026-12-12-harden-audit-capability/` |
| U1 | 不适用 | 无活动 change 对象 | `openspec/changes/` 仅 `archive/` |
| U2 | 不适用 | 同上 | 同上 |
| U3 | 不适用 | 同上 | 同上 |
| C1 | **不通过** | 29 条候选与上轮持平：F-205 覆盖 4 篇未修（quick-start 20d / 三篇 technical 各 17d）+ 面外 25 条（Top technology.md / operator.md 各 21d） | `footer_freshness.py --root .`（本轮 29 条全表）；F-205 在途 |
| C2 | **不通过** | F-206 现场仍在：`backlog.md:29`（D-06 已拒绝，理由句含「3.x 以 mode 级声明…」）与 `:33`（D-20 已交付「拆包 17 → 28」）两行零反转链接 | `dev-notes/backlog.md:29,:33`；F-206 在途 |
| C3 | 通过 | 16 条依据锚不可达 0；2 条无锚为文件级指针（目标文件无 § 编号体系），条款在场实核成立 | `tree_view` checker_map；`norm-face.md:46`（章号连续检查项在场）；`config.yaml:28-30`（白名单依据在场） |
| C4 | **不通过** | 1 条确证：规范声明的 whitelist 取值段在 defaults 缺位（F-5）；29 孤儿候选经语义裁决四类均无确证违规（入 Q-4 人裁） | 见确证问题区 F-5 + 证据附录 C4 |
| C5 | 通过 | 多源互检 0 组 diff，skill 计数 26/26（match=true） | `tree_view` multi_source |
| C6 | **不通过** | 区间合并 195 条（新增本轮 admit 合并 `9063ad0f` 已随归档核对），缺归档候选仍 46 条台账零复核 | `tag_closeout.py --root .`（46 条「台账：未核」）；F-211 在途 |
| C10 | 通过 | 12-11 后 16 事件（register 9 / update 7）全部带「源 = 审计检查 / 文章校验 / 发布环裁决」声明面出处，行动面可解释 | 见证据附录 C10 |
| C11 | 待确认 | 2 断层行：API 行为未触发合法未来态（项目无 API 端点面）；CHANGELOG 行触发面存疑（skill 退役 / 更名是否构成「破坏性变更」） | 见待人工确认区 Q-3 |
| BC1 | 通过 | 全量首跑 452 归档 change：891 缺失候选三噪声类（命令 737 去重 / 旧仓纪元 1408 去重 / 相对短柄与 glob）+ 真实缺位均为已治理形态（漂移注记自declared + .opencode 迁移），无无据丢失 | 见证据附录 BC1 |
| C7 / C9 | 未检查面 | blocked 格照录，不静默跳过 | 矩阵 `AGENTS-audit.md:111,:107`（阻塞条件原样） |

rollup 依据：`audit-run-standards.md` §四（存在确定性失败或语义·明确 → 不通过；存在语义·存疑且无确证 → 待确认）。

## 确证问题区（T4 事实与 T1 判断分列）

### F-5（C4）`audit.tree_view.whitelist` 取值段：规范声明在、defaults 缺位

- **T4 事实**：`norms/core/AGENTS-audit.md:40` 写「白名单豁免形态见 `./norms/agents-defaults.yaml` `audit.tree_view.whitelist` 段（§六.5）」；`norms/agents-defaults.yaml` 的 `audit.tree_view` 段实际只含 `shingle_similarity` / `shingle_ngram` / `candidate_pool_cap` / `scan_scope` / `exclude` 五键，无 `whitelist` 键（全文件 grep `whitelist` 0 命中）。引擎侧 `tree_view.py:51` 缺省 `whitelist_patterns: []`、`:98-100` 按可选段解析（缺段即空表），本轮 29 条孤立候选全部 `whitelisted=false`。
- **T1 判定**：不合规——引矩阵格子 C4 断言（`AGENTS-audit.md:109`「全仓活跃面无孤儿节点（入度零且无占位声明，占位闭集见 §2.1）」）+ §2.1 孤立判据的豁免形态声明（`AGENTS-audit.md:40`）+ §六.5 默认值分离（可迭代取值集中于 defaults，规范只引用不写死）：声明指向的取值段不存在，豁免机制空转，规范引用目标缺位（P3 断层词族「权威面声称存在而缺失」）。
- **证据强度**：确定性（配置段存在性可机械复核）。
- **复现**：`grep -n "whitelist" norms/agents-defaults.yaml`（0 命中）；`python skills/aind-project-audit/scripts/tree_view.py --root . --format text`（孤立候选 29 条 whitelisted=false）。
- **建议类型**：F（领域：规范 / 配置；修复形态由人裁——补种 `whitelist:` 段收编 Q-4 四类候选，或改规范引用措辞）。

## 待人工确认区（语义·存疑与通用项，[禁止] 视为确证不合规）

- **Q-3（C11）CHANGELOG 行触发面**：`norms/flow/AGENTS-docs-flow.md` §二映射行「破坏性变更（breaking/不兼容/移除/废弃）→ `CHANGELOG.md` + 受影响文档」的目标在仓根不存在。触发事实面：仓内已发生 skill 退役（`norms/core/retired-names.yaml`）与 `and→aind` 更名（2026-12-01-rename-aindops-surface），是否构成该行的「破坏性变更」触发依赖延伸解释（对外行为破坏 vs 仓内重构），规范无明文 → 人裁。API 行（`docs/api-reference/`）判定为未触发合法未来态：本项目无 API 端点面（零工作负载部署域 + CLI 形态，`deploy/project.yaml:11-12`）。存疑理由：依赖「仓内退役/更名属内部变更」的延伸解释。
- **Q-4（C4）29 孤儿候选四类裁决**：引擎候选池 29 件（`tree_view` orphans finding=true，whitelisted=0、placeholder=1）分四类，均无可指认的树入边但有可指认的消费方/机制——(a) `cli/node_modules/**` 7 件：gitignored 依赖件（`git check-ignore cli/node_modules` rc=0、`git ls-files` 0），非仓内容，属扫描面口径注记；(b) `cli/templates/**` 12 件：CLI 运行时装配消费（`cli/dist/opencode.js:358,:491`、`cli/dist/agents.js:61`）；(c) `skills/_shared/templates/**` 12 件：分域细则行内反引号路径引用消费（`code-face.md:49`、`change-face.md:46`、`docs-face.md:57`），引擎 `RE_LINK`（`tree_view.py:26`）仅认 markdown 链接不建边——引擎建边模型精度注记；(d) `skills/_shared/references/declaration-contract.md`：生成快照机制（根 `AGENTS.md` §二.3「core 契约在 skill 侧为同名生成快照」）。裁决点：白名单段收编（联动 F-5）vs 引擎建边模型补行内引用，人裁。
- **Q-2 续（I3）per-skill tests/ 子结构声明粒度**：`openspec/config.yaml:27` 仍只声明「SKILL.md + references/」，`:8` 已声明 `_shared/…tests/ 守卫`；窗口新增 `skills/aind-project-audit/tests/` 两件落此粒度注记内。上轮 Q-2 延续未登记，维持人裁。

## 复审批（关闭行所属格子本轮复跑）

- 2026-12-11 之后台账事件流零 close 事件（末事件 2026-12-11T22:44 F-211 / D-53 register）→ **无新增关闭行**，无新增复审判定。上轮 24 行复审通过记录在案（`../2026.12.11-project-audit/README.md` §复审批）。

## 待登记清单（稳定小节，登记由人触发 `aind-workitem-register`）

| # | 一句话 | 证据（短指针） | 建议类型 |
|---|---|---|---|
| 1 | `audit.tree_view.whitelist` 取值段缺位：`AGENTS-audit.md:40` 声明该段承载孤立豁免形态，`agents-defaults.yaml` 无 `whitelist` 键，引擎空表运行，29 条候选无法走豁免通道 | `norms/core/AGENTS-audit.md:40`；`grep -n "whitelist" norms/agents-defaults.yaml`（0 命中）；`tree_view.py:51,:98-100` | F |

## 证据附录

### 机械脚本与 checker 原始结论（T4）

- `footer_freshness.py --root .`：扫描 34 篇，C1 候选 29 条（与上轮持平；Top 21d = technology.md / operator.md）。
- `tag_closeout.py --root .`：tags 3 个，区间合并 195 条（+1 = `9063ad0f`，随归档核对），免核 80，随归档核对 69，缺归档候选 46（台账：未核，与上轮持平）。
- `tree_view.py --root .`（全量四扫描 + 三对拍）：节点 193 / 边 1416；孤立候选 29（whitelisted=0、placeholder=1）；多源互检 0 diff（26/26）；映射断层 2；叶在位核对 452 归档 change（缺失候选 891 / 在场 291）；checker_map 16 条（不可达 0、无锚 2）；shingle 候选对 12（pool 未截断）。
- `check_norms.py D:\code\andops`：errors=0 warnings=12（跨层承载引用嫌疑 v1 清单 + 2 条退役层名迁移 note，沿用上轮通用项口径）。
- `check_skill_contracts.py`：0 处命中（四面 0 / 旧名 0 / 模态 0 / 章结构 0 / 引擎绑定 0 / 入口锚点 0 / frontmatter 0 / 模板声明 0 / 模式 0 / 收口链 0）。
- `check_docs.py D:\code\andops`：[docs] OK（rc=0）。

### C4 孤儿候选语义裁决（T4 + 判定分列）

- T4：候选 29 = cli/node_modules 7 + cli/templates 12 + skills/_shared/templates 9 + skills/_shared/references/declaration-contract.md 1（另有 `_shared/templates` 其余 3 件同形态）。判定材料见待人工确认区 Q-4 四类（a–d）。
- 判定：四类均存在可指认消费方/机制，无确证不合规；豁免通道缺位（F-5）使候选无法按声明机制收编 → 格判定不通过，裁决入人裁。

### BC1 全量首跑纪元分桶（T4）

| 桶 | 条数（原始 / 去重） | 判定 |
|---|---|---|
| 命令形态（python/bash/grep/git/sed… 开头） | 1565 / 737 | 提取噪声：tasks 验证步骤命令非产物路径 |
| 旧仓纪元（更名前 + docs 2.x 前产物） | 3123 / 1408 | 历史段：退役 skill（retired-names 承载）+ docs 2.x 重构删除（2026-11-13 `00a0753e`）；候选形态与 F-211 历史对账债同类，供人裁是否扩入 |
| 近纪元（2026-12-05 后归档 change） | 269 / 208 | 逐 change 归因：表格单元格碎片 / glob 形（`*.md`、`{a,b}`）/ 相对短柄（`references/…`、`runs/`）= 提取噪声；真实缺位 2 件（`docs/technical/skill-system/entry-matrix.md`、`docs/user-guide/ops-skills-manual.md`，声明于 2026-12-06-align-localenv-declaration-key）**该 change 修复注记已自declared「路径已变」**（其 tasks.md 第 3 条），属已治理的陈旧引用，非无据丢失；`.opencode/**` 为治理迁移（去内嵌 change 段） |

- 判定：近纪元无无据丢失；BC1 断言在本轮全量核对下成立 → 通过。旧仓纪元深核为历史债（与 F-211 同形态），本轮不新立登记，供人裁并入。

### C3 无锚 2 条实核（T4 + 判定）

- `norm-chapter-number`（④ 章号连续性）依据 = 「aind-project-audit references/norm-face.md」：目标文件存在（`.dsh/skills/aind-project-audit/references/norm-face.md:46` 检查项「章节号连续」在场）；该文件采用 N1–N8 标题体系、无 §x.y 编号可锚。
- `skill-restatement`（⑨ 复述回潮）依据 = 「openspec/config.yaml context 跨体系引用白名单」：`config.yaml:28-30` 白名单条款在场。
- 判定：前向对拍实质成立（锚可达以文件级成立、条款在场实核通过）；§六.4 锚格式对代码内 basis 字符串的适用性属元规则解释问题，不作义务主张，记通用项。

### C10 行动面分布对拍（产出 = 草案，T3 陈述）

- 2026-12-11 12:00 后事件 16 条：register 9（F-205 / F-206 / F-210 / F-211 / D-52 / D-53 / F-207 / F-208 / F-209）/ update 7（F-205 扩面、F-207/208/209 补充、M-03 复议触发点）。
- 草案结论：登记全部带「源 = 审计检查 / 文章校验 / 发布环裁决」出处列；update 均为受理备注与去向收敛；零 close 与两批登记尚未派发一致（dispatch 面无新事件）。未发现声明面无法解释的行动形态。

### N3 候选对判定材料（T4）

- 候选对 12 组（`tree_view` candidates，pre_cap=12、cap_hit=false），最高相似 0.552（`design-audit-report.md` × `implementation-audit-report.md`）。顶对实核：两者分别为设计文档体系审计报告模板与实现侧审计报告模板（不同报告类型、同构报告骨架），非同题双写；其余 11 组均为同目录形态家族（team 三规范两两、reports 模板两两、dev-notes 模板两两、cli/templates 镜像）。

### 上轮遗留核对汇总

| 上轮条目 | 本轮归宿 |
|---|---|
| F-1 死锚（N2） | 已修复（`b90b1f0e`，F-210 承载）；N2 通过；F-210 台账行待关（在途注记） |
| C1 扩面 25 条 | F-205 扩面并入（12-11 已登记）；现场未修 → C1 不通过 |
| C6 46 条候选 | F-211 已登记；候选零复核 → C6 不通过 |
| D3 映射表 skill 行 | D-53 已受理（缺口定性胜出）；现场未修 → D3 不通过 |
| Q-2 声明粒度 | 延续待人裁（未登记，非悬空——上轮即人裁项非登记项） |

### 树快照（下轮偏离对拍基线）

- `dev-notes/analysis/2026.12.13-project-audit/tree-snapshot.json`（节点 193 / 边 1416，2026-12-13，`tree_view.py --format json` 原样落盘）；上轮未落快照，本轮为首个基线。

### 关键复现命令全集

```bash
python skills/aind-project-audit/scripts/footer_freshness.py --root .
python skills/aind-project-audit/scripts/tag_closeout.py --root .
python skills/aind-project-audit/scripts/tree_view.py --root . --format text
python skills/_shared/tests/check_norms.py . --format text
python skills/_shared/tests/check_skill_contracts.py
python skills/_shared/tests/check_docs.py .
grep -n "whitelist" norms/agents-defaults.yaml   # F-5（0 命中）
grep -n "本文件 §三" norms/core/AGENTS-docs.md   # F-210 修复核（0 命中）
git diff --name-only a02bdce4..3e94267e          # 审计窗口文件面（107 文件）
git show b90b1f0e -- norms/core/AGENTS-docs.md   # F-210 修复 diff
```

### 审计纪律声明

- 本轮只读：未修改任何被审计对象，未写台账；报告与树快照为本 skill 唯一写产物。
- 判定依据一律引自规范正文 / 矩阵格子断言 / 分域 references；未引入严重度 / 优先级分级，未发明豁免。
- blocked 格（C7 / C9）未执行、照录阻塞条件计入未检查面；C3 / C4 / C5 / C11 / BC1 解阻首跑，未静默跳过任何格子。
- 一行结论与各格声称均已对树核实（S3：证据指针在场、复现命令可跑）。

**最后更新**：2026-12-13
**版本**：1.0.0
**相关文件**：../2026.12.11-project-audit/README.md（上轮）、tree-snapshot.json（下轮偏离基线）、../../../norms/core/AGENTS-audit.md（矩阵唯一权威）
