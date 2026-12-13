# 迭代需求：add-audit-conformance-dimension

- 分支：feature/add-audit-conformance-dimension
- 批次：2026.12.13

## 需求清单

- R-1 审计矩阵立法为三维度：AGENTS-audit.md §3.1 维度闭集（树模型 / 符合性 / 规范体系自洽）+ §3.3 三维度行表承载 29 个既有格（编号零破坏迁位）与 X1–X7 义务注册表首批行
- R-2 符合性判定语义与规范基址两形态入规范：§2.2 义务三态（满足 / 违反带证据指针 / 不适用记因）；§1.3 要求面 + 自查 / 指针两形态（解析失败 fail-closed 记「未检查面」）
- R-3 跨对象义务簇判定细则落地：`references/conformance-face.md` 承载 X1–X7 的依据 / 检查项 / 判定
- R-4 审计矩阵守卫测试：迁移完整性（29 格 + X1–X7 恰一次、各归其维）、维度闭集与 SKILL.md 点名一致、机械行引擎脚本存在，先红后绿
- R-5 审计执行口径随维度同步：SKILL.md 点名清单与 scope 行、audit-run-standards 选格口径（三维度点名 + 维度②对象域子点名 + 维度③适用性）、四 face 归属注释
- R-6 修宪立法 §六.11「规范与能力的内容边界」：AGENTS.md 条目 + 单一权威家族归族 + 投影从属声明（config context 白名单、§六.8 Q1），版本 4.23
- R-7 AGENTS-audit.md 登记簿瘦列并迁出至 `references/cells.md`（§六.11 首个应用：单能力簿记进 skill）：行表瘦为四列（编号 / 锚 / 引擎 / 状态），断言散文删除、N 行锚直指 `AGENTS.md` §六.x、适用形态上收维度级、T级列删除，版本 2.2
- R-8 审计执行纪律单权威：audit-run-standards.md 声明为 §六.11 消费面（报告 / 待登记清单 / finding 门槛 / 语义格纪律唯一权威）；AGENTS-skill.md §四 加 §六.11 从属声明
- R-9 扫漏条款入规范：登记簿 = 稳定簿记锚非穷举清单，执行时扫出未登记同族义务并入判定 + 交加行裁决
- R-10 守卫扩展：④ 登记簿列闭集、⑤ 报告纪律单权威（`dev-notes/analysis` 在 AGENTS-audit.md 零命中）、⑥ §六.11 立法在场与归族
- R-11 三对象落点去项目耦合：语义定义 + 落点解析规则（从被审计项目声明面读取，自查 / 指针两形态同构；扫描范围枚举归取值面 `agents-defaults.yaml`）

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | P1 | 审计维度缺位的根因修复主体；后续两 change 的基座（验证成本 x 风险：先红后绿守卫锁定） |
| R-2 | P1 | 维度②判定语义与下游项目适用性的地基；fail-closed 防假红 |
| R-3 | P1 | X1–X7 无细则则符合性行不可执行 |
| R-4 | P1 | 矩阵结构回归锁（迁移完整性防编号漂移） |
| R-5 | P2 | 口径同步（BREAKING 传播面）；守卫断言②兜底 |
| R-6 | P1 | 修宪——宿主内容边界的唯一权威，防回潮的地基 |
| R-7 | P1 | §六.11 首个应用；三层复述（§六 / 行表 / face）的冗余消除 |
| R-8 | P2 | 双写消除；报告纪律单权威 |
| R-9 | P2 | 固定簿记 × 动态抽取并存的关键条款 |
| R-10 | P1 | 新边界规则的结构性守卫 |
| R-11 | P1 | 落点与本项目强耦合是用户复检发现的指针形态缺陷（§六.11 贯彻） |

## 判据摘要

- R-1：AGENTS-audit.md §3.1 含「维度闭集：树模型 / 符合性 / 规范体系自洽」；登记簿（`references/cells.md`）三维度段含 29 既有格 + X1–X7 各恰一次、按维度归位，AGENTS-audit.md 无行表残留且登记簿指针在场（守卫断言①绿）
- R-2：§2.2 三态映射句与 §1.3 基址两形态 + fail-closed 句在场；`check_norms.py .` rc=0
- R-3：`references/conformance-face.md` 在场且被 X1 / X3 / X6 / X7 行锚引用；`check_skill_contracts.py` rc=0
- R-4：`skills/_shared/tests/test_audit_conformance_cells.py` 含断言①②③且全绿；apply 期首跑红留痕（迁移断言 3 failed）
- R-5：SKILL.md scope 行含三维名；run-standards §一 三维度点名与维度③适用性句在场（守卫断言②绿）
- R-6：AGENTS.md 含「11. **规范与能力的内容边界**」+ 单一权威家族行含 §六.11；页脚版本 4.23（守卫断言⑥绿）
- R-7：登记簿 `references/cells.md` 全部列头恰为「编号 / 锚 / 引擎 / 状态」；N 行锚指 §六.x；AGENTS-audit.md 页脚版本 2.2 且无行表残留（守卫断言④绿）
- R-8：run-standards 头部含 §六.11 消费面声明（版本 1.2）；AGENTS-skill.md §四 含从属声明
- R-9：AGENTS-audit.md §3.1 扫漏条款在场
- R-10：守卫断言④⑤⑥全绿（⑤ = `dev-notes/analysis` 在 AGENTS-audit.md 零命中）
- R-11：AGENTS-audit.md §1.1 含落点解析规则句（两形态同构、从被审计项目声明面读取）且无 andops 落点列；§2.1 扫描范围枚举零残留（守卫断言①绿佐证登记簿结构完整）

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无失效条文；config context 白名单为 §六.11 投影（内容不改，从属关系已入宪） | 否 | 无 |
