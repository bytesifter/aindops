# 迭代技术方案：skill-independence

本文件按 `skills/_shared/templates/dev-notes/design.md` 模板结构填写（三段契约：fence 外说明不参与判据；fence 内为骨架）。受众三面：机器读面 = 骨架 fence（`docs_triad` 门禁机械读取）；人读面 = 正文；交接面 = 无。

```markdown
# 迭代技术方案：skill-independence

- 分支：feature/split-skills-single-mode
- 批次：2026.11.19

## 背景与约束

- 现状 17 个 `and-*` skill / 29 个 mode；其中 6 个包承载 18 个 mode（env-ready 3 / env-tidy 2 / feature-discard 2 / localenv-govern 2 / machine-manage 5 / workitem-ledger 4）。
- 命令面按目录生成（`skills/<name>/SKILL.md` → `/name`）；`mode` 不产生命令，包内子能力不可发现。
- `mode` 是执行契约锚点（type / 环 / 线 / path / terminal / gate / contracts），checker 与 `mode-matrix` 均按 mode 表断言。
- 命名规则 `and-<对象>-<动作>`：两段固定、对象段单词；动作段当前未强制动词（`report` 这类名词混入）。
- `.dsh/skills/` 是逐字节副本，`.dsh/.andops-manifest.json` 记已装清单；两者必须随目录同步。

## 决策摘要

| 序号 | 决策 | 理由 | 备选与否决原因 |
|------|------|------|----------------|
| D1 | 一 mode 一 skill：6 包拆为 17 个，17 → 28 | 命令面按目录生成，拆开才可发现；D-06 改判 | 保留多 mode 包（现状）本次实证不可发现；拆 27（保留对偶）与「严格全拆」决议冲突 |
| D2 | `mode` 长期保留，每 skill 恰好一行，`id` = 动作段 | checker / schema / matrix 不用重写；将来再合包不必回滚；「两类型」成为派生属性 | 退役 mode 层：需改 28 个 SKILL 头部 + checker + schema + 模板 + 文档，与拆分混在一个 change 无法评审 |
| D3 | `act` 删除并下沉为内部方法（不建 `and-machine-act`） | `mode-system.md:45`：capability 可带内部方法，方法不是流程状态机；万能口任意对象可执行，安全面最宽 | 独立成 skill（万能口）；按机制拆 6 个（`fs`/`service`/…），与对象面正交、命令面无收益 |
| D4 | 只报类命名 `inspect`（`and-env-inspect` / `and-feature-inspect`）；动作段 [必须] 动词 | `report-only` 不能作动作段（三段违反两段规则），`report` 作名词不合「施动动作」 | `report`（名词歧义）；`survey`（与 inspect 语义重叠且非本仓用词） |
| D5 | harvest 不消费他轮审计报告；三层定名「规划层 / 迭代层 / 实现层」；判型 / 查重归 ledger | 独立性 + 判据单份；`and-upstream-audit` 已占 L1/L2/L3 命名，避免同名不同义 | 保留消费（结论受他人报告口径影响）；把三层也叫 L1/L2/L3（撞名） |
| D6 | 占位只留文档：删 `and-version-release` 目录，发布能力记 `skill-map` 占位 | 只要目录在，DSH 就会生成 `/and-version-release`，文档挡不住 | 保留目录只改文档口径（命令仍存在） |

## 关键取舍

- 命令面 17 → 28：可发现性提升，代价是命令数量与认知负担；选择按「对象 + 动作」聚合语言，不按机制拆。
- 6 个旧名消失、4 个前身名退役：外部宿主项目必须 `and update` 并清理引用；选择以 `retired-names.yaml` + 旧名终检兜住。
- `mode` 保留带来「恒等重复」的一行：接受这行冗余，换取 checker / schema / matrix / 模板零重写。
- 规划材料放 `docs/reference/` 而非 `docs/architecture/`：`system-model.md` 是架构单一权威，避免第二处架构正文。
- 发布环与运营环本轮不做：`and-version-release` 占位桩同时删除，能力只留文档占位。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 已装 and-* 的宿主项目（如 myagent） | `and update` 刷新 28 个 skill 副本；清理 4 个旧名引用 | 是 | 无（分发面承接，非 change） |
```
