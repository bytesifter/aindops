# 项目审计报告（全量点名 · 第四轮 / 三维度模型首轮）

> 身份锚（entry_fingerprint）：branch = `master`；worktree = `D:\code\andops`（主检出，HEAD `3a18d251`）；host = `LAPTOP-54A5IK37`；session = `session-c09496df-a5a2-4ec1-8e89-47c9e8cd70a6`
> 执行入口：用户点名 `aind-project-audit`（未带参数 → scope = 全量非 blocked 格，root = `D:\code\andops`）；审计窗口 = git 区间 `3e94267e..3a18d251`（53 提交 / 266 文件；上轮报告 HEAD `3e94267e`）
> 工具：`skills/aind-project-audit/`（矩阵抽取自 `norms/core/AGENTS-audit.md` §三 v2.4；行登记簿 `references/cells.md` v1.0（36 行）；机械脚本 tree_view / footer_freshness / tag_closeout；确定性 checker 以仓库根 `skills/_shared/tests/` 绝对路径运行）
> 日期：2026-12-14

## 一行结论

矩阵 36 格，本轮跑 31 格非 blocked：**25 格通过、4 格不通过（C1 / C6 / I2 / X1）、2 格待确认（C11 / X6）**；U1–U3 不适用（无活动 change）、C7 / C9 blocked 照录（阻塞条件均已随窗口内变更消失，登记簿状态待复核）。本轮另出 1 条矩阵维护确证（C7 / C9 状态失效）。复审档 6 格（F-205 / F-206 / F-210 / F-211 / F-212 / D-53 关闭行所属格）：5 格复审通过、C6 复审不通过（F-211 修复部分生效，剩 7 条人工核未登记 + 1 条新批合并候选）。上轮待登记清单 1 条（F-212）已登记并关闭，悬空 0。

## 适用性结论（三态）

- 文档面（D1–D3）：**适用**——窗口触及 docs 层 27 篇（均为既有文档页脚刷新，54 行 diff 全为 `**最后更新**` 行，`git diff 3e94267e..3a18d251 -- docs`），走位置 / 结构 / 内容三关。
- 代码面（I1–I4）：**适用**——窗口触及 `skills/` 15 文件（审计能力资产 10：SKILL 1 + references 7 + scripts 1 + tests 1；`_shared` 5：references 2 + 台账引擎 1 + 守卫测试 2）与 `norms/` 8 文件，四类声明源对照执行。
- change 面（U1–U3）：**不适用**——`openspec/changes/` 仅 `archive/`（本轮实测），无活动 change；存量 change 不回填（`references/change-face.md` §适用范围）。

## 循环对账表（五态）

| 态 | 数量 | 说明 |
|---|---|---|
| 新发现 | 5 条确证 + 3 条存疑 | 确证：I2-a `upstream_lint.py` 字符损坏不可执行 / I2-b `scripts/` 声明残留 / X1 `openspec/specs/` 在场 / C1 引擎判据与 §1.4 语义不一致 / 矩阵 C7·C9 blocked 状态失效；存疑：X6 自指、C11 三断层、BC1 路径笔误（见待人工确认区） |
| 在途 | 0 | 上轮「待登记清单」1 条（whitelist 段缺位）已登记 F-212 并于 2026-12-13 关闭；F-211 关闭遗留 7 条人工核未登记 → 入本轮待登记清单 |
| 待复审 | 6 格 | C1←F-205、C2←F-206、C4←F-212、C6←F-211、D3←D-53、N2←F-210；5 格复审通过、C6 复审不通过（机械预检全部通过：关闭依据 commit 可达 / 归档目录在场） |
| 已沉淀 | 4 格 | N1 / N2 / N6 / N7（机械面→`check_norms`；语义面复审义务保留） |
| 未检查面 | 2 格 | C7（blocked_by=白名单）、C9（blocked_by=F-206）——两格阻塞条件均已在窗口内消失（F-212 种入 whitelist 段 / F-206 关闭），登记簿状态未同步（见确证 F-E） |

- **上轮清单悬空核对：0**——上轮待登记 1 条 → F-212（12-13 登记并随 admit 关闭）；上轮报告的「树快照基线」已承继（`2026.12.13-project-audit/tree-snapshot.json`）。
- **偏离对拍**（§2.1 词族）：本轮快照 vs 上轮基线：节点 193 → 191、边 1416 → 1444；节点集 ADD 2（`skills/aind-project-audit/references/cells.md`、`.../conformance-face.md`，本轮审计能力资产）、DEL 4（`cli/node_modules/**` 依赖 README，gitignored 扫描面噪声）。无父修订导致的「偏离」；无「断层」新节点（映射断层 3 条归 C11 判定材料）。

## 各格判定板（每格一行判定态）

| 格 | 判定态 | 依据（一句话） | 关键证据指针 |
|---|---|---|---|
| C4 | 通过 | 孤立候选 0；26 条全豁免（25 白名单 + 1 占位声明），finding=0；F-212 复审通过（whitelist 段已实种） | `tree_view` 实跑；`norms/agents-defaults.yaml:562`（`whitelist:`） |
| BC1 | 通过 | 463 个归档 change 核对：缺失候选 895（上轮 891，+4 全为提取噪声 / 工具路径笔误，无产物丢失） | `tree_view` leaves；新旧快照 diff（见证据附录） |
| D1 | 通过 | 窗口 docs 变更全为既有文档页脚刷新（27 篇，54 行 diff 均页脚行），无新文档类型 / 落点变化 | `git diff --stat 3e94267e..HEAD -- docs` |
| D2 | 通过 | 页脚三件（最后更新 / 版本 / 相关文件）在场且格式合法 | `check_docs.py` rc=0 |
| D3 | 通过（复审 D-53） | 变更-文档映射表「skill 新增/退役/重命名」行已补（skill-map §3/§5 + mode-matrix §2 + retired-names 三落点） | `norms/flow/AGENTS-docs-flow.md` §二 行；D-53 关闭 |
| I1 | 通过 | 声明源互检 0 diff；skill 计数 26/26；窗口改动均落声明面目录内 | `tree_view` multi_source；`openspec/config.yaml:2-30` |
| I2 | **不通过** | 2 条确证：① `upstream_lint.py` 全文件字符损坏（语法错误，不可执行）；② `config.yaml:13` 声明 `scripts/` 目录（工具）已被移除但声明未同步（空头设计） | 见确证问题区 F-A / F-B |
| I3 | 通过 | 窗口新增代码文件均落 `skills/aind-project-audit/` 与 `skills/_shared/tests/` 声明面；per-skill `tests/` 粒度注记沿用（Q-2 续） | 新增文件清单；`config.yaml:8,27` |
| I4 | 通过 | 窗口两批 change 声称全部在场：矩阵 36 行、守卫 6 断言绿、whitelist 段实种、页脚语义与补刷批、§六.11 立法 | `test_audit_conformance_cells.py` 6 passed；`cells.md` 36 行 |
| U1 | 不适用 | 无活动 change 对象 | `openspec/changes/` 仅 `archive/` |
| U2 | 不适用 | 同上 | 同上 |
| U3 | 不适用 | 同上 | 同上 |
| C1 | **不通过** | 文档页脚经逐件复核合规（F-205 复审通过）；但格内引擎判据以「最后提交日」比对，与 `AGENTS-docs.md` §1.4「最后更新=最后实质修订」语义不一致，31 候选全部假阳性（见 F-D） | `footer_freshness.py`；逐件 diff 分类（证据附录） |
| C2 | 通过（复审 F-206） | 反转链双向注记在场：D-06 行注记「改判：D-20」、D-20 行注记「改判来源：D-06」；`ledger-contract.md` 改判条款（两个通道）在场 | `dev-notes/backlog.md:27,:31`；`norms/core/ledger-contract.md:42` |
| C6 | **不通过**（复审 F-211） | 免核判据拓扑化已落地（候选 46→41、34 条闭环）；仍剩 7 条人工核（未登记台账）+ 本轮 42 条含 1 条新批合并候选（`0aef5f7c` 承载 9 归档 change，非真缺归档） | `tag_closeout.py`（42 条）；`dev-notes/analysis/2026.12.13-tag-closeout-review/README.md` §剩余人工核清单 |
| C9 | 未检查面 | blocked_by=F-206；F-206 已关闭（条件消失、登记簿状态未更新），遵登记簿停跑 | `cells.md` C9 行；`events-2026-12.jsonl` close F-206 |
| C10 | 通过 | 窗口内 12 条台账事件（9 close / 1 update-F-208 / 2 update 反转链）全部带声明面出处与 actor | `dev-notes/ledger/events/events-2026-12.jsonl` |
| X1 | **不通过** | `openspec/specs/` 目录在场（仅 `.gitkeep`，0 byte，初始提交 `33e5c88f` 带入），与 `AGENTS.md` §六.9「openspec/ 不设 specs」及本格判据「specs/ 目录在场 → 不通过」冲突；context 三要素覆盖本项通过 | `git ls-files openspec/specs` → `.gitkeep`；`AGENTS.md:163` |
| X2 | 通过 | issues / backlog 两册在场、叠加册（milestones / tasks）在场、事件流在场；两 checker rc=0 | `check_issue_ledger.py` / `check_demand_backlog.py` OK |
| X3 | 通过 | 声明单位 × 层 latest 证据齐备（unit/aindops、unit/cli、systest/aindops；e2e 项目一份在 T2 档案袋） | `test-reports/latest/**/summary.json`；`governance/20261213-221537/evidence/e2e/` |
| X4 | 通过 | `error=null`、`expected=[]`、`missing=[]`（triggers 段健康） | `check_trigger_load.py --root .` |
| X5 | 通过 | 键校验 0 处缺失；唯一性守卫 0 处命中 | `check_declaration_keys.py` / `check_declaration_uniqueness.py` rc=0 |
| X6 | 待确认 | 自查形态：根 `AGENTS.md` 即规范源本体（路由表 + 宪法），§三「指针指向权威源」义务自指，规范无源自例外明文 → 人裁（Q-1） | `AGENTS.md` §二 / §三 / §六 |
| X7 | 通过 | 标志文件判型 = 程序项目（`cli/package.json` + Python 脚本面）；config context 声明一致，无混栈声明矛盾 | `cli/package.json`；`config.yaml:2-30` |
| N1 | 通过 | `check_norms` errors=0；core 成员 29（§二 9 + §2.3 20）与目录实数一致；无两处不一致 | `check_norms.py .` |
| N2 | 通过（复审 F-210） | 死锚已修（「本文件 §三」0 命中，现指 `AGENTS-docs-flow.md` §二）；引用目标 / 章节锚检查无错（13 warnings 沿用通用项口径） | `norms/core/AGENTS-docs.md:101`；`check_norms.py` |
| N3 | 通过 | 候选对 12 组全为同目录形态家族（顶对 0.552 = 两类审计报告模板，非同题双写） | `tree_view` candidates（pool 12/12） |
| N4 | 通过 | 窗口规范章号连续、无前后矛盾：`AGENTS.md` §六 1–11 连续、`AGENTS-audit.md` 一–五连续 | 实读 `AGENTS.md` / `AGENTS-audit.md` |
| N5 | 通过 | 登记簿行均带锚 + face 细则指针、可执行；U1 引擎不可执行缺陷归 I2，不双记 | `AGENTS-audit.md` §3.2；`cells.md`；`change-face.md:42` |
| N6 | 通过 | 元数据（最后更新 / 版本）存在且不重复（checker 机械判定） | `check_norms.py` |
| N7 | 通过 | 模态三档与复述回潮机械面 0 命中（`check_norms`） | `check_norms.py` |
| N8 | 通过 | 窗口规范版本 / 日期新鲜（`AGENTS.md` 4.24 / `AGENTS-audit.md` 2.4 / docs 页脚 1.3.0 段） | 各文件页脚 |
| C3 | 通过 | checker_map 16 条：不可达 0、无锚 2（文件级指针、条款在场实核成立） | `tree_view` checker_map |
| C5 | 通过 | 多源互检 0 组 diff（skill 计数 26/26 match=true） | `tree_view` multi_source |
| C7 | 未检查面 | blocked_by=白名单；whitelist 段已随 F-212 种入（条件消失、登记簿状态未更新），遵登记簿停跑 | `cells.md` C7 行；`agents-defaults.yaml:562` |
| C11 | 待确认 | 映射断层 3 条：`docs/api-reference/`（本项目无 API 端点面，合法未来态）/ `CHANGELOG.md`（破坏性变更触发面存疑，Q-2）/ `退役/`（解析器把「退役/重命名」文本当路径，引擎 artifact） | `tree_view` mapping_gaps；`config.yaml` 接口清单 |

rollup 依据：`audit-run-standards.md` §四（存在确定性失败或语义·明确 → 不通过；无确证且有语义·存疑 → 待确认）。

## 确证问题区（T4 事实与 T1 判断分列）

### F-A（I2）`upstream_lint.py` 全文件字符损坏：声明引擎不可执行

- **T4 事实**：`skills/aind-project-audit/scripts/upstream_lint.py` 全文呈系统性字符替换（字母 `a`→`i`：`import argparse`→`irgpirse`、`pathlib.Path`→`pithlib.Pith`、`find_proposal`→`find_proposil`），第 68 行 `return iny(bool(p) ind p.lower() in low for p in pitterns)` 为 Python 语法错误；`python -m py_compile` 拒编译。HEAD blob 同形（`git show HEAD:...` 首行 `iind-upstreim-iudit`）；`.dsh` 镜像与 canonical 哈希相同（`check_skill_copy_sync` rc=0 不覆盖可执行性）。引入提交 = `33325dff`（2026-12-11「项目审计家族合并——审计 skill 9→2」）。全仓无该脚本测试（`skills/aind-project-audit/tests/` 只有 footer_freshness / tag_closeout / tree_view 三件）。
- **T1 判定**：不合规——`references/change-face.md:42` 声明 U1 的机械检查由 `../scripts/upstream_lint.py` 承载，`cells.md` U1 引擎列写「机械脚本」；声明指向的实现不可导入，声明→实现覆盖失败（`code-face.md` §双向对照「声明 → 代码（覆盖）」空头）。判据 = `code-face.md` §门禁/四态框架 + 声明源（`change-face.md`）。
- **证据强度**：确定性（可编译性机械可判）。
- **复现**：`python -m py_compile skills/aind-project-audit/scripts/upstream_lint.py`（rc≠0，报 SyntaxError: line 68）；`git log --oneline -1 -- skills/aind-project-audit/scripts/upstream_lint.py`（`33325dff`）。
- **建议类型**：F（修复形态由人裁：还原文件或按退役处置并同步 U1 行引擎声明）。

### F-B（I2）`openspec/config.yaml` 声明 `scripts/` 目录，目录与工具已不存在

- **T4 事实**：`openspec/config.yaml:13` 写「scripts/ 仓库工具（opencode-orphan-reclaim）」；HEAD 树 `git ls-tree HEAD scripts` 为空；`16d14256`（「移除 opencode-orphan-reclaim 一次性工具（能力已融合 and-env-tidy 链路）」）删除了该目录，context 未同步。
- **T1 判定**：不合规——container context 是项目目录结构的第一声明源（`code-face.md` 源①）；声明目录无对应实现，属**空头设计（I2）**（声明 → 代码覆盖失败）。判据 = `code-face.md` §四类声明源 + 双向对照框架。
- **证据强度**：确定性（目录存在性机械可判）。
- **复现**：`git ls-tree HEAD scripts`（空）；`git log --oneline -1 -- scripts`（`16d14256`）；`openspec/config.yaml:13`。
- **建议类型**：F（删除该声明行或在声明面承载工具退役说明，由人裁）。

### F-C（X1）`openspec/specs/` 目录在场：与 §六.9「不设 specs」冲突

- **T4 事实**：`Test-Path openspec/specs` 真；目录内仅 `.gitkeep`（0 byte），`git ls-files openspec/specs` → `openspec/specs/.gitkeep`；该文件自初始提交 `33e5c88f` 存在，未被任何 change 触碰；根 `AGENTS.md:163` §六.9 写「openspec/ 仅作变更工作台，不设 specs」；`norms` 内无该目录的占位声明条款。
- **T1 判定**：不合规——X1 判据（`conformance-face.md` §X1）明确「项目使用 openspec 工作台而 `specs/` 目录在场 → 不通过（引 §六.9）」；`openspec/` 在场且 `specs/` 目录在场。
- **证据强度**：语义·明确（判据直接覆盖该情形）。
- **复现**：`git ls-files openspec/specs`；`Get-ChildItem openspec/specs`；`Select-String -Path AGENTS.md -Pattern '不设 specs'`。
- **建议类型**：F（处置由人裁：移除目录或补显式占位声明并同步 §六.9 判据）。

### F-D（C1）`footer_freshness.py` 判据与 `AGENTS-docs.md` §1.4 语义不一致：每轮稳定假阳性

- **T4 事实**：脚本 docstring 与实现（`footer_freshness.py`：`git log -1 --format=%cs`）以**最后提交日**比对页脚「最后更新」；`AGENTS.md` §六.2 与 `AGENTS-docs.md` §1.4 定义「最后更新 = 最后实质修订日（纯格式 / 锚点 / 链接修正 / 元数据自身更新不算实质修订）」。本轮 31 条候选经逐件 `git show --unified=0` 分类：**30 条最后提交仅改页脚 / 元数据行、1 条仅改权威链接（链接修正闭集）→ 31/31 非实质提交**，页脚值全部等于其最后实质修订日。典型自触发：`3709cea6`（页脚补刷批，27 篇各 1 行页脚 diff）使自己成为全部 27 篇的「最后提交」→ 下一轮工具再次报 27 条。
- **T1 判定**：格不通过——文档侧合规（F-205 复审通过：逐篇复核表 `refresh-doc-footer-freshness-复核表.md` 在案）；但格内判定引擎与规范语义不一致，稳定产出假候选（本轮 31/31 假阳性），审计时点复核无法据此收敛（`AGENTS-audit.md` §五「已沉淀 checker 是审计机械层的常态引擎池」要求引擎与判据同源）。
- **证据强度**：确定性（diff 行分类机械可判）。
- **复现**：`python skills/aind-project-audit/scripts/footer_freshness.py --root .`（31 候选）；逐件 `git show --unified=0 <last> -- <file>` 分类（见证据附录）。
- **建议类型**：F（引擎判据改按实质修订日 / 引入排除闭集，由人裁）。

### F-E（矩阵维护）C7 / C9 的 `blocked_by` 条件已在窗口内消失，登记簿状态未同步

- **T4 事实**：`cells.md` C7 状态「blocked_by=白名单」、C9 状态「blocked_by=F-206」。窗口内两条件均已解除：`norms/agents-defaults.yaml:562` 已种入 `audit.tree_view.whitelist` 段（F-212 关闭，2026-12-13）；F-206 于 2026-12-13T14:08:36 关闭（`events-2026-12.jsonl` close 事件，改判语义与反转链守卫已入 `ledger-contract.md:42`）。
- **T1 判定**：不合规（矩阵维护面）——`AGENTS-audit.md` §3.2 状态字段语义「`blocked_by=<对象>` = 行被阻塞及其条件」；条件消失而状态保留，导致两行被永久计为「未检查面」、`§四` 复审规则（关闭行所属格下轮必跑）对 C9 无法执行。审计只读不写登记簿，修复形态由人裁。
- **证据强度**：确定性（事件与配置段存在性可机械复核）。
- **复现**：`Select-String -Path norms/agents-defaults.yaml -Pattern 'whitelist'`；`Get-Content dev-notes/ledger/events/events-2026-12.jsonl | Select-String '"F-206","type":"close"'`。
- **建议类型**：F（登记簿状态维护；顺带把 C9 纳入下一轮复审）。

## 待人工确认区（语义·存疑与通用项，[禁止] 视为确证不合规）

- **Q-1（X6）根 `AGENTS.md` 的指针义务自指**：本仓是规范源本体，根 `AGENTS.md` = 路由表 + 体系宪法（§二/§六），§三「程序项目根 AGENTS.md 须为指针式、指向用户级规范体系」对「源自仓」无明文例外。检查项「指向权威源」无法按字面执行（指向自身即自指）→ 判待确认。裁决点：源自仓是否豁免 §三 字面义务 / 是否补源自形态声明。
- **Q-2（C11）映射断层 3 条**：①`docs/api-reference/`——本项目零工作负载、无 API 端点面（`config.yaml`「接口清单未声明」），合法未来态；②`CHANGELOG.md`——仓内已发生 skill 退役与更名（`retired-names.yaml` / `2026-12-01-rename-aindops-surface`），是否构成该行「破坏性变更」触发依赖延伸解释，规范无明文（沿上轮 Q-3）；③`退役/`——引擎把映射行文本「退役/重命名另登记…」中的「退役/」当作路径，属解析 artifact，非真缺目标。
- **Q-3（BC1）归档 change 的任务文本引用工具路径笔误**：`2026-12-13-add-audit-conformance-dimension` tasks 3.3 写「`skills/_shared/tests/local_copy_sync.py` 同步」，实际工具在 `skills/_shared/local_copy_sync.py`（产物 / 工具在场，非丢失；`ls` 证据见附录）。非规范条款可覆盖，记通用项。
- **Q-4（工具口径）`config_decl` 引擎 artifact**：引擎报 `declared_missing` = `articles/`、`dev-notes/`、`openspec/`、`scripts/`；前三者实际在场（`Test-Path` 均真，`scripts/` 已单列 F-B）；报 `existing_undeclared` = `temp/`（本机临时工作区，非仓内容）。属声明目录匹配口径 artifact，非不合规，供引擎维护参考。
- **Q-2 续（I3）per-skill `tests/` 声明粒度**：`openspec/config.yaml:27` 仍只声明「SKILL.md + references/」，`:8` 已声明 `_shared/…tests/` 守卫；`skills/aind-project-audit/tests/` 三件与 `skills/_shared/tests/test_audit_conformance_cells.py` 落于该粒度注记内，延续人裁。

## 复审批（关闭行所属格本轮复跑）

| 关闭行 | 所属格 | 机械预检 | 语义核对 | 判态 |
|---|---|---|---|---|
| F-205（页脚落后） | C1 | 关闭依据 `0aef5f7c` 可达 ✓；归档 `2026-12-13-refresh-doc-footer-freshness` 在场 ✓ | 逐篇复核表在案；本轮 31 候选逐件分类全为非实质提交（页脚 = 实质修订日） | **复审通过**（文档合规；格另有引擎缺陷 F-D） |
| F-206（反转链丢失） | C2 | `0aef5f7c` ✓；`2026-12-13-ledger-reversal-linkage` ✓ | D-06 / D-20 双向注记在场 + 改判条款（两通道）在场 | **复审通过** |
| F-210（自指死锚） | N2 | `b90b1f0e` ✓ | 「本文件 §三」0 命中；现指 `AGENTS-docs-flow.md` §二（`AGENTS-docs.md:101`） | **复审通过** |
| F-211（tag 候选零复核） | C6 | `0aef5f7c` ✓；`2026-12-13-audit-tag-closeout-candidates` ✓ | 拓扑化判据落地、34 条闭环；7 条人工核未登记、本轮 42 条另含 1 条批合并候选 | **复审不通过**（复发面：剩余未核） |
| F-212（whitelist 缺位） | C4 | `0aef5f7c` ✓；`2026-12-13-seed-tree-view-whitelist` ✓ | whitelist 段实种（`agents-defaults.yaml:562`）；孤立候选 0、finding 0 | **复审通过** |
| D-53（映射表 skill 行） | D3 | `0aef5f7c` ✓；`2026-12-13-add-skill-lifecycle-doc-mapping` ✓ | 映射行在场（三落点齐备） | **复审通过** |

- 另：F-207 / F-208（文章域）、F-209（下游项目层落点）、D-52（CLI 固化）关闭行所属格不在本矩阵（`aind-article-validate` / 项目层 / CLI 面），不在本 skill 复审面；F-209 的 `declare-project-tier-fallback-n1-verdict.md` 抽样留痕已在案。

## 待登记清单（稳定小节，登记由人触发 `aind-workitem-register`）

| # | 一句话 | 证据（短指针） | 建议类型 |
|---|---|---|---|
| 1 | `upstream_lint.py` 全文件字符损坏（`a`→`i`，语法错误 line 68），U1 机械检查不可执行 | `skills/aind-project-audit/scripts/upstream_lint.py:68`；`py_compile` rc≠0；引入 `33325dff` | F |
| 2 | `openspec/config.yaml:13` 声明 `scripts/` 目录与工具，目录已被 `16d14256` 移除而未同步（空头设计） | `config.yaml:13`；`git ls-tree HEAD scripts` 空 | F |
| 3 | `openspec/specs/` 目录在场（仅 `.gitkeep`）与 §六.9「不设 specs」冲突 | `git ls-files openspec/specs`；`AGENTS.md:163` | F |
| 4 | `footer_freshness.py` 以「最后提交日」比对页脚，与 `AGENTS-docs.md` §1.4「最后更新 = 最后实质修订」语义不一致 → 31/31 假阳性且批提交自触发 | `footer_freshness.py`；逐件 diff 分类（附录） | F |
| 5 | `cells.md` C7 / C9 的 `blocked_by` 条件已消失（whitelist 实种 / F-206 关闭）而状态未同步，两格永为未检查面且 C9 复审不可执行 | `cells.md` C7 / C9；`agents-defaults.yaml:562`；close F-206 事件 | F |
| 6 | F-211 关闭遗留 7 条人工核（tag 区间候选）未登记台账 | `dev-notes/analysis/2026.12.13-tag-closeout-review/README.md` §剩余人工核清单（7 条） | F |
| 7 | 扫漏加行裁决：审计登记簿缺「引擎可执行性」守卫行（U1 引擎损坏即由该缺口漏检；现有守卫③只验文件存在） | `test_audit_conformance_cells.py` 断言③；F-A 同源 | F（加行前先对既有行查重，`AGENTS-audit.md` §3.1 扫漏条款） |

## 证据附录

### 机械脚本与 checker 原始结论（T4）

- `tree_view.py --root .`：节点 191 / 边 1444；孤立候选 0（占位豁免 26，其中 25 白名单 + 1 占位声明 `skills/_shared/references/ledger-contract.md`）；映射断层 3；叶在位核对 463 归档 change（缺失 895 / 在场 312）；checker_map 16 条（不可达 0 / 无锚 2）；shingle 候选对 12（pool 12/12，cap_hit=false）；多源互检 0 diff（26/26 match=true）。
- `footer_freshness.py --root .`：扫描 34 篇，候选 31 条；逐件分类 31/31 非实质提交（30 metadata-only + 1 链接修正，`docs/reference/contracts/lifecycle-object.md`）。
- `tag_closeout.py --root .`：tags 3 个，区间合并 198 条（+3），候选 42 条（41 基线 + 1 新批合并 `0aef5f7c`）。
- `check_norms.py .`：errors=0 / warnings=13（跨层承载引用嫌疑 + 退役层名迁移 note，通用项口径）。
- `check_skill_contracts.py`：0 处命中（四面 / 旧名 / 模态 / 章结构 / 引擎绑定 / 入口锚点 / frontmatter / 模板声明 / 模式 / 收口链）。
- `check_docs.py .`：`[docs] OK`（rc=0）。
- `check_issue_ledger.py`：OK；`check_demand_backlog.py`：OK。
- `check_trigger_load.py --root .`：error=null / expected=[] / missing=[]。
- `check_declaration_keys.py`：0 处缺失；`check_declaration_uniqueness.py`：0 处命中。
- `check_skill_copy_sync.py`：0 处不一致（1 个宿主镜像）。
- `test_audit_conformance_cells.py`：6 passed。

### C1 候选逐件分类（T4）

- 31 条候选 = 30 条「最后提交仅改页脚 / 元数据行」+ 1 条「最后提交仅改权威链接」（`docs/reference/contracts/lifecycle-object.md`，`c2827f45` 2026-11-26 基址从 `skills/` 改 `norms/`，属 §1.4 排除闭集「链接修正」）。逐条 `git show --unified=0 <last> -- <file>` 分类脚本输出见会话记录（分类判据：变更行全落 `**最后更新**` / `**版本**` / `**相关文件**` 行或链接行）。
- 页脚值 = 各文件最后实质修订日（例：`docs/README.md` 11-30 对应 `9a20b2df` 更名实质修订；`3709cea6` 仅改页脚 1 行）。

### BC1 新增缺失候选（T4）

- 891 → 895 新增 4 条：`node --test test/solidify.test.mjs`（命令形态噪声）、`test/opencode.test.mjs`（相对短柄，实际 `cli/test/opencode.test.mjs`）、`tests/test_tag_closeout.py`（相对短柄，实际 `skills/aind-project-audit/tests/test_tag_closeout.py`）、`skills/_shared/tests/local_copy_sync.py`（工具路径多一层 `tests/`，实际 `skills/_shared/local_copy_sync.py` 在场）。四条均非产物丢失。

### 树快照（下轮偏离对拍基线）

- `dev-notes/analysis/2026.12.14-project-audit/tree-snapshot.json`（UTF-8，`tree_view.py --format json` 原样落盘；节点 191 / 边 1444，2026-12-14）。
- 上轮基线：`dev-notes/analysis/2026.12.13-project-audit/tree-snapshot.json`（节点 193 / 边 1416）。
- 跨轮 diff：ADD `skills/aind-project-audit/references/cells.md`、`skills/aind-project-audit/references/conformance-face.md`；DEL `cli/node_modules/@types/node/README.md`、`cli/node_modules/typescript/README.md`、`cli/node_modules/typescript/SECURITY.md`、`cli/node_modules/undici-types/README.md`（gitignored 依赖件，扫描面噪声）。

### 归档 / 关闭依据可达性（复审预检）

| 目标 | 检查 | 结果 |
|---|---|---|
| `0aef5f7c`（open-ledger-sweep 合并） | `git cat-file -t` | commit ✓（2026-12-13） |
| `b90b1f0e`（F-210 文本修复） | `git cat-file -t` | commit ✓（2026-12-12） |
| `2026-12-13-refresh-doc-footer-freshness` / `-ledger-reversal-linkage` / `-seed-tree-view-whitelist` / `-audit-tag-closeout-candidates` / `-add-skill-lifecycle-doc-mapping` | 目录存在 | 全部 ✓ |
| `09ff73cf` / `379f00f1`（本轮合并对象） | `git cat-file -t` | commit ✓ |

### 关键复现命令全集

```bash
python skills/aind-project-audit/scripts/tree_view.py --root . --format text
python skills/aind-project-audit/scripts/tree_view.py --root . --format json   # 快照
python skills/aind-project-audit/scripts/footer_freshness.py --root .
python skills/aind-project-audit/scripts/tag_closeout.py --root .
python skills/_shared/tests/check_norms.py .
python skills/_shared/tests/check_skill_contracts.py
python skills/_shared/tests/check_docs.py .
python skills/_shared/tests/check_issue_ledger.py
python skills/_shared/tests/check_demand_backlog.py
python skills/_shared/tests/check_trigger_load.py --root .
python skills/_shared/tests/check_declaration_keys.py
python skills/_shared/tests/check_declaration_uniqueness.py
python skills/_shared/tests/check_skill_copy_sync.py
python -m pytest skills/_shared/tests/test_audit_conformance_cells.py -q
python -m py_compile skills/aind-project-audit/scripts/upstream_lint.py        # F-A（rc≠0）
git ls-tree HEAD scripts                                                        # F-B（空）
git log --oneline -1 -- scripts                                                 # F-B（16d14256）
git ls-files openspec/specs                                                    # F-C（.gitkeep）
git log --format='%h %cs' -1 -- docs/README.md                                  # F-D 样本
git diff --name-only 3e94267e..3a18d251                                         # 审计窗口文件面
```

### 审计纪律声明

- 本轮只读：未修改任何被审计对象，未写台账；写产物仅本报告与 `tree-snapshot.json`。
- 判定依据一律引自规范正文 / 矩阵格子断言 / 分域 references；未引入严重度 / 优先级分级，未发明豁免。
- blocked 格（C7 / C9）未执行、照录阻塞条件并同步记「条件已消失、状态待维护」（F-E）。
- 一行结论与各格声称均已对树核对（S3：证据指针在场、复现命令可跑）。

**最后更新**：2026-12-14
**版本**：1.0.0
**相关文件**：`../2026.12.13-project-audit/README.md`（上轮）、`tree-snapshot.json`（下轮偏离基线）、`../../../norms/core/AGENTS-audit.md`（矩阵唯一权威）、`../../../skills/aind-project-audit/references/cells.md`（行登记簿）
