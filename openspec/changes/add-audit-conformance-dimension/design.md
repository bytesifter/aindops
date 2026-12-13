# Design：add-audit-conformance-dimension

## Context

矩阵 v1.2 五组 29 格按对象类组织（规范面 / 文档面 / 代码面 / change面 / 发现面），机械主力是 `tree_view.py` 树系。根因（见 proposal Why）：①「符合性」被对象类分组切碎，跨对象义务簇无组认领；② §五 沉淀规则把符合性机械面持续毕业到门禁侧，审计不系统消费沉淀层，机械引擎只剩树系。`skills/_shared/tests/` 合规 checker 层完整存在（check_norms 族 + 台账 / 声明面 / 触发面 checker），四家退役审计的判定面（norm-face 八维度 / docs-face 三关 / code-face / change-face）完整保留——重构是重新立轴，不是重建资产。

## Goals / Non-Goals

**Goals:**

- 三维度成为审计的一等组织轴：树模型 / 符合 norms 定义 / 规范体系自洽（andops 特殊），组闭集改维度闭集。
- 维度② 落为**义务注册表**：指针判据（条款锚）、既有 checker 引擎绑定、可扩展行结构。
- 维度③ 给沉淀层正式席位：规范一致性检查器族 + 规范面语义面成为一个维度的本体。
- 格子编号零破坏迁移；守卫测试锁住迁移完整性与口径一致性。

**Non-Goals:**

- 不改 29 个既有格的判定语义与 face 细则内容（只动归属归属注释与组织位置）。
- 不改任何 checker 的判定逻辑；不做修复动作；不动门禁（G1/G3）语义。
- 审计报告结构不变（判定板行 + 循环对账五态照旧）；不改 CLI / 分发。
- 不造义务投影清单（判据 = norms 条款锚指针）。

## Decisions

### D1 三维度模型与 29 格归位映射

维度 = 审计回答的问题，互不重叠；仪器（tree_view / checker / 语义面）跨维度复用，不与维度绑定。

| 维度 | 回答的问题 | 判定词汇 | 仪器 | 既有格归位 |
|---|---|---|---|---|
| ① 树模型审计 | 项目对象组织结构健全吗 | 树词族（孤立 / 重叠 / 断层 / 偏离，§2.1 保留为维度①判定词汇） | `tree_view.py` 四扫描 | C4（孤儿）、BC1（叶在位）；N3 的候选对供给属仪器复用 |
| ② 符合 norms 定义 | 项目实现满足 norms 义务吗 | 符合性三态（D5） | 既有 checker 绑定 + 语义面（docs-face / code-face / change-face / conformance-face） | D1–D3、I1–I4、U1–U3、C1、C2、C6、C9、C10 + 新增 X1–X7 |
| ③ 规范体系自洽（andops 特殊） | 规范体系自身的机器可判定一致性成立吗 | 谓词 P1–P4 + checker rc | `check_norms.py` 族（check_norms / check_norm_map / check_core_snapshot / check_skill_contracts / check_skill_copy_sync）+ 语义面（norm-face） | N1–N8、C3（checker_map 锚）、C5（多源互检）、C7（双写指纹）、C11（恰一） |

查重内置：归位表即查重结论——每格恰归一维，无新增交叉格；原「组」消失后，组名不再作为点名口径（D7）。

### D2 维度② = 义务注册表（不是格子陈列）

维度② 的行结构统一为义务注册表行：`编号 / 义务簇断言 / 条款锚（指针） / 引擎 / 适用形态 / T级 / 状态`。

- **既有行保编号**：D1–D3、I1–I4、U1–U3、C1、C2、C6、C9、C10 原编号原断言迁入，仅补条款锚与适用形态字段。
- **新增首批行 X1–X7**（跨对象义务簇）：X1 工作台形态、X2 台账纪律、X3 测试义务锚、X4 触发面加载健康、X5 声明面自洽、X6 入口指针形态、X7 项目类型判定一致（断言与条款锚沿用前版设计的查重结论）。
- **扩展规则入规范**：新增义务簇 = 注册表加行（对既有行查重后），不动矩阵骨架——符合性成为可增长轴，不再依赖「开新组」。
- 机械行（X2→check_issue_ledger / check_demand_backlog；X4→check_trigger_load；X5→check_declaration_root / check_declaration_keys / check_declaration_uniqueness）绑定既有 checker，零新引擎；无既有引擎的簇（X1 / X3）以语义行承载。

### D3 维度③构成与适用性

- 构成 = `AGENTS.md` §六 点名的规范一致性检查器族（机械面）+ norm-face 语义面（N3 同题唯一 / N4 内部一致 / N5 可执行 / N8 引用目标）+ C3 / C5 / C7 / C11。
- 适用性：维度③仅在规范源在场时执行（判定 = root 含 `norms/core/AGENTS-audit.md`）；下游项目整维记「不适用（andops 特殊）」，[禁止] 假红。
- 维度③与门禁的关系：同一批 checker 在 qualify/admit 静态门与审计两处运行——消费者不同（阻断 vs 发现+对账），非重复建设；语义面（N3/N4/N5/N8）只有审计能跑。

### D4 规范基址两形态

- **自查形态**：root 含 `norms/core/AGENTS-audit.md` → 规范基址 = 本仓 `norms/`；维度①②③全适用。
- **指针形态**：root 无规范源 → 经根 `AGENTS.md` 指针声明解析 AINDops 规范源（判据指针 `norms/core/norm-ownership-contract.md` 基址条款）→ 维度①②适用，维度③不适用；解析失败 → 停该维度并入「未检查面」记因，fail-closed。
- 两形态共享同一格子清单与判定细则；机械 checker 是否可跑由其自身前提决定，前提不满足记「不适用」，[禁止] 当失败。

### D5 符合性三态映射既有词表

不新增判定词汇：义务满足 → `通过`；[必须] 未满足或 [禁止] 命中（带证据指针）→ `不通过`；条款条件未命中 / 引擎前提不满足 → `不适用`；存疑 → `待确认`。`audit-run-standards.md` §四 rollup 规则原样适用。

### D6 维度① 组织

树词族（§2.1）保留原文位置与判据，作为维度①的判定词汇章；维度①行表（C4 / BC1 + 后续续增结构格）引用词族，不复制判据。

### D7 点名口径（BREAKING）

点名维度 = 三维度名（`树模型` / `符合性` / `规范体系自洽`）；全量点名 = 三维度全部非 blocked 行。维度②支持对象域子点名（`文档面` / `代码面` / `change面` / `跨对象` / `历史`——按行表「对象域」字段过滤），保住原组点名的粒度用途。口径变更同步三处：AGENTS-audit.md §3.1、SKILL.md scope 行、audit-run-standards.md §一。

### D8 守卫测试

`skills/_shared/tests/test_audit_conformance_cells.py` 三组断言：① **迁移完整性**——既有 29 格编号在维度行表中恰出现一次（无遗漏 / 无重号 / 无凭空新格）；② **口径一致**——SKILL.md 点名清单与 §3.1 维度闭集一致；③ **引擎存在**——机械行引擎列引用的脚本文件在仓内存在。先红后绿（TDD）。

### D9 版本 2.0 与兼容处置

AGENTS-audit.md 1.2 → 2.0（点名口径 BREAKING）。兼容性依赖**编号不变**原则：台账承接行、复审规则、既有报告引用的格子编号全部不受影响；仅点名口径与组名失效，传播面 = D7 三处，一次变更内同步。

## Risks / Trade-offs

- [新旧报告口径混用] 既有报告按组名记录、新轮按维度 → 2.0 BREAKING 注记 + 格子编号不变保证复审对账连续；报告「矩阵抽取自 AGENTS-audit.md §三 v2.0」留痕口径版本。
- [维度③与门禁重复运行] 同一 checker 两处跑 → 接受（消费者与产出不同：审计产出对账与语义面，门禁产出阻断）；语义面无重复。
- [注册表膨胀] 义务簇持续加行 → 加行查重义务（对既有行）+ 沉淀规则兜底；行结构轻于格子，扩展成本低。
- [指针形态取数假红] 下游项目 checker 前提不满足被误读为不合规 → face 细则 [禁止] 假红，不适用记因入报告。

## Migration Plan

落地顺序：守卫测试（红）→ AGENTS-audit.md 三维度重构（§一 对象模型加要求面与基址、§二 加符合性三态、§三 三维度行表重排、§五 沉淀 = 进审计引擎池声明、bump 2.0）→ faces（norm-face / docs-face / code-face / change-face 归属注释 + conformance-face.md 新增）→ SKILL.md / audit-run-standards.md 口径同步 → 守卫转绿 → `.dsh/` 装配副本同步。回滚 = revert 单笔提交。

## Open Questions

（无——维度③命名采用「规范体系自洽（andops 特殊）」，用户原始表述「andops 特殊审计（规范一致性检查器）」记录为 intent 来源；指针解析判据挂 `norm-ownership-contract.md` 基址条款。）
