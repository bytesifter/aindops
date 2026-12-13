# Design：add-audit-conformance-dimension

## Context

矩阵 v1.2 五组 29 格，机械主力为树模型系（`tree_view.py` 词族扫描）。`skills/_shared/tests/` 已有完整的合规 checker 层（check_norms / check_issue_ledger / check_demand_backlog / check_contracts / check_docs / check_trigger_load / check_declaration_* 等，在 qualify / admit 静态门运行），但审计矩阵只零散绑定了其中少数（N1→check_norms 等），「项目实现符合 norms」没有成组的判定面。判定态词表（通过 / 不通过 / 待确认 / 未验证 / 不适用）与证据纪律已在 `audit-run-standards.md` §四 / §二 建立。

## Goals / Non-Goals

**Goals:**

- 符合性面成为与树模型并列的一等维度：进组闭集、有格子、有判定细则、有机械引擎绑定、有守卫测试。
- 判据指针化：格子断言引 norms 条款锚，义务正文不在审计侧复述。
- 同一套格子服务两种基址：andops 自查（root 含 `norms/`）与下游项目（经根 `AGENTS.md` 指针解析 AINDops 规范源）。

**Non-Goals:**

- 不造义务投影清单 / 义务契约文件（判据就是 norms 本身）。
- 不改任何既有 checker 的判定语义；不做修复动作（审计只发现）。
- 不改 CLI / 分发行为；审计报告结构不变（判定板行 + 循环对账五态照旧）。
- v1 机械面以自查形态为第一公民；下游指针形态下机械 checker 按各自前提判适用性，前提不满足记「不适用」而非报错（语义面格子不受此限）。

## Decisions

### D1 判据 = 指针引条款锚，不造义务投影

格子断言列直接引 `norms/**` 条款锚（`文件 §锚`），义务正文不在审计侧出现。备选「独立义务契约文件（conformance-contract.md）」被否：与 §六.7 主题单一权威冲突（义务正文已住各规范，投影即第二份事实源），且与 §六.10 引用化原则同向——用户裁决明确「这里应该是一个指针」。

### D2 判定态复用既有词表，不新增词汇

符合性三态映射到 `audit-run-standards.md` §四 既有判定态：义务满足 → `通过`；[必须] 未满足或 [禁止] 命中（带证据指针）→ `不通过`；条款适用条件未命中（对象不在场 / checker 前提不满足）→ `不适用`；存疑 → `待确认`。收益：报告结构、rollup 规则、对账表零改动。

### D3 规范基址解析（自查 / 指针同构）

- root 下存在 `norms/core/AGENTS-audit.md` → **自查形态**，规范基址 = 本仓 `norms/`。
- 否则 → **指针形态**：按根 `AGENTS.md` 的指针声明解析 AINDops 规范源（判据指针 `norms/core/norm-ownership-contract.md` 基址条款）；解析失败 → 该格记 `不适用（规范基址不可解析）` 并入报告「未检查面」说明，[禁止] 假红。
- 两形态共享同一格子清单与判定细则；机械 checker 是否适用由各 checker 自身前提决定（如 check_norms 需要 `norms/` 布局——指针形态的下游项目无本地 `norms/` 时该引擎记不适用）。

### D4 机械面 = 既有 checker 绑定，零新引擎

符合性面机械格的引擎列直接写既有 checker 命令（审计执行时按既有模式绝对路径运行）。备选「新建 conformance_run.py 聚合器」被否：审计编排本就逐格跑引擎，聚合器是第二份执行路径（YAGNI）；下游批量复用需求出现时再立 change。无既有引擎的义务簇（X1 / X3）以**语义格**承载（AI 按 face 细则核 + 证据指针），不为此新造 checker。

### D5 格子清单与查重（v1 = 7 格，3 机械 + 4 语义）

关系位归属：符合性面 = **A↔C**（规范声明 ↔ 项目实现），声明源 = norms 义务条款；与 I 组（代码面）的分工 = 声明源不同（I 组声明源是 skill 四类声明源），同关系位不同声明源不构成双格（§3.1 格唯一归属按检查面断言判定）。

| 格 | 断言（义务簇） | 条款锚（判据指针） | 引擎 | 查重结论 |
|---|---|---|---|---|
| X1 工作台形态 | `openspec/` 仅工作台不设 specs；`openspec/config.yaml` [必须]含 context 且含目录结构描述 | `AGENTS.md` §六.9；`AGENTS-workbench.md` §4.1 | 语义（AI 按细则核） | 无既有格覆盖（U 组审 change 工件，非工作台形态） |
| X2 台账纪律 | 常驻台账页（issues / backlog）在位且各册 checker 绿 | `AGENTS-docs.md` §1.8 常驻台账页；`ledger-contract.md` | 机械：`check_issue_ledger.py` / `check_demand_backlog.py`（+ 事件流在场） | 无既有格绑定台账 checker |
| X3 测试义务锚 | 声明面 `test_units` 在位且受限可解析；分层证据目录结构符合声明 | `AGENTS-test.md` §1.1；`AGENTS-deploy.md` §10.1；`AGENTS-test-flow.md` §1.2 | 语义（AI 按细则核） | 无既有格（G3 是迭代时刻证据兑现，非审计时点项目义务；不双格） |
| X4 触发面加载健康 | triggers 信号可判；declared / expected 无缺项 | `AGENTS.md` §2.2；`agents-defaults.yaml` triggers 段 | 机械：`check_trigger_load.py` | 无既有格（报告留痕义务 ≠ 审计格） |
| X5 声明面自洽 | `aindops.yaml` / `machines/active` / `deploy/project.yaml` 可受限解析且相互一致 | `declaration-contract.md`；`AGENTS-deploy.md` §10.1 | 机械：`check_declaration_root.py` / `check_declaration_keys.py` / `check_declaration_uniqueness.py` | 门禁侧同源判定属合并时刻（不同 cadence）；矩阵内无双格 |
| X6 入口指针形态 | 根 `AGENTS.md` 指针式三条件（指向权威源 / 不复制权威源内容 / 保持精简） | `AGENTS.md` §三 | 语义（复述检测可机械辅助） | N1 断言「路由表与仓现实一致」（成员存在、层归属），X6 断言「指针式形态」——不同断言 |
| X7 项目类型判定一致 | 项目类型判定与构建配置 / 标志文件一致 | `AGENTS-project.md` §1.1 | 语义 | 无既有格覆盖 |

### D6 判定细则落 conformance-face.md

`references/conformance-face.md` 按既有 face 形态（依据 / 检查项 / 判定 per 格）承载 X1–X7 细则：义务抽取口径（按格子锚引条款 → 对项目现实核）、三态映射（D2）、基址两形态下的取数差异（D3）、checker 适用性判定（前提不满足 → 不适用，[禁止] 假红）、证据指针纪律（引 `audit-run-standards.md` §二，不复述）。

### D7 组数同步三处

组闭集（AGENTS-audit.md §3.1）、SKILL.md 组点名清单（入参 scope 行 + 义务行如涉及）、audit-run-standards.md §一「全量点名 = 五组」→ 六组。三处同一次变更内一致（守卫测试锁 SKILL.md ↔ §3.1）。

### D8 守卫测试

`skills/_shared/tests/test_audit_conformance_cells.py`：① 符合性面机械格（引擎列引用 checker 脚本者）的脚本文件在仓内存在（防断链）；② SKILL.md 组点名清单含 符合性面 且与 §3.1 组闭集一致。先红后绿（TDD）。

## Risks / Trade-offs

- [义务簇漂移] norms 条款修订后格子断言未跟 → 守卫测试只锁文件存在性，语义漂移靠复审规则（关闭行所属格复跑）+ 下轮审计 N5 可执行性复核；C3 式锚可达检查作为沉淀归宿记录在格子状态字段，不在本 change 范围。
- [下游 checker 假红] 指针形态下 checker 前提不满足被误读为不合规 → face 细则 [禁止] 假红，不适用记因入报告。
- [格子膨胀] 后续义务簇续增导致组过大 → 查重义务（P4 自指）+ 沉淀规则兜底；本 change 只立 v1 七格，扩格走后续变更。

## Migration Plan

无数据迁移。落地顺序：守卫测试（红）→ AGENTS-audit.md（组闭集 + 格子表 + 语义节，bump 1.2→1.3）→ conformance-face.md + SKILL.md + run-standards 同步 → 守卫转绿 → `.dsh/` 装配副本同步。回滚 = revert 单笔提交。

## Open Questions

（无——下游指针解析判据挂 `norm-ownership-contract.md` 基址条款，不另立口径。）
