# 迭代技术方案：define-audience-faces-converge-templates

- 分支：feature/define-audience-faces-converge-templates
- 批次：2026.11.08

## 背景与约束

受众概念七种叫法四种机制各自为政、报告语言密度失控（qualify 要点 130+ 字塞 6 个信息单元）、模板实体散落四处。约束：dev-notes 三件套执行引擎旁信任锚不可移动（`dev_notes_layout.py` `TEMPLATE_DIR`）；`docs_triad` 判据机制与 `evidence_emit` 渲染权威零改动；本仓不设 specs（`AGENTS.md` §六.9）。

## 决策摘要

- D1 三面词表落 `AGENTS-writing.md` §十一——受众纪律是表达纪律子题，writing.md 横切无条件加载
- D2 声明行模板声明、实例跟随；三件套仅 fence 外声明（`docs_triad` 取 fence 内二级标题集合，零判据扰动）
- D3 人读面密度示范句驱动，不设字数硬线（模板即 few-shot，占位符无长度锚是密度失控成因）
- D4 交接面两种形态正典化（契约小节型 / 固定列型）；格子锚点化——判定依据列写条款锚 + 短事实，论证移节尾说明段
- D5 审计五家结构抽取边界：结构 + 列语义入模板，判定标准 / 词表 / 排版禁令留 standards
- D6 模板双根归置（`_shared/templates/` = 产物模板根、`cli/templates/` = 分发根），规范内嵌骨架「骨架即规则正文」不迁出，dev-notes 三件套原地不动
- D7 守卫 I8 落 `check_skill_contracts.py`，扫描面独立扩到两个模板根
- D8 旧词入 `retired-names.yaml`，I2 守卫兜底

## 关键取舍

- **示范句 vs 字数硬线**：取示范句——硬线挡不住嵌套从句且对短报告误伤；示范句给可模仿的密度基准（与三件套「模板即事实标准」经验同构）。
- **双根合一 vs 分立**：取分立——渲染进用户项目（随 CLI 发版）与 AI 照抄 + 门禁机械读取（随 skill 契约演进）受众与生命周期不同；两根 README 就地声明理由。
- **worktree-audit §七 重排方式**：保留原子节编号做句级指针化——`§七.2` / `§七.3` 内部引用与 SKILL.md 的 §七 引用不失效；「组装顺序」等结构句迁模板，动作词表 / 排版禁令 / 纪律原地保留。

## 下游承接项

无。
