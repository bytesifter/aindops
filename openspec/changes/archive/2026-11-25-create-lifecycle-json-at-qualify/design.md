# Design

## 背景与约束

- 契约 `skills/_shared/references/lifecycle-object-contract.md` §四：C 是**唯一**运行时清单 `dev-notes/feature/<iteration>/lifecycle.json`（durable）；`qualify` 创建、`admit` 更新、`tidy` / `discard` 只读；报告只渲染 C，不再各拆两张表；C 行 `object_type` / `last_action` / `next_action` [必须] 引用 A / B 表。
- 现行缺口：准出标准（`verify-standards.md` §三）无「C 实例存在」条目；`check_lifecycle_object_list.py` 全量扫描且「无实例文件 = 合法通过」；于是「qualify 未产实例」既无义务行、也无红灯。
- 指纹面：`lifecycle.json` 已在 `fingerprint.excludes`（F-79），补写不会使既有证据指纹失效。
- 判定入口约定：`worktree_merge_check.py` 的 `iteration_binding` 已产出本轮被触碰迭代集；[禁止] 复用裸 `iteration` 变量做文件定位（其 `plan_text_of` 在 `--iteration` 缺席时返回空串的缺陷，已在 2026-11-24 准出报告的「实施发现」登记，另案修）。
- 存量：仓库现有 22 份历史 `lifecycle.json`；旧迭代缺件不参与本轮门禁判定。

## 决策摘要

| 序号 | 决策 | 理由 | 备选与否决原因 |
|------|------|------|----------------|
| D1 | 门禁新增**独立判定** `lifecycle_instance`，不并入 `docs_triad` | 三件套结构判定与运行时清单判定职责分离，失败原因可分（reason 直指 F-161 修复路径） | 并入 `docs_triad`：否决（语义混装，失败不可分流） |
| D2 | 判定面 = `iteration_binding.iterations`（本轮被触碰迭代）；缺失即 `fail` | 与 `docs_triad` 同一解析口径；规避裸 `iteration` 空值缺陷 | 依赖调用方传 `--iteration`：否决（本轮已实测漏传即误判） |
| D3 | `check_lifecycle_object_list.py` **保持**「无实例 = 通过」 | 该检查器的消费面是全仓审计（历史 22+ 迭代），改必填会把存量缺件误红 | 改为必填：否决（历史迭代被误伤） |
| D4 | 实例内容最小闭集：`iteration` / `branch` / `objects[]`；行字段按 §4.1；[禁止] 造未发生动作的行 | 防造行、防把"计划"写成"事实"；`state` 取 §4.2 闭集 | 从报告反推全部历史对象：否决（无动作依据即编造） |
| D5 | 本迭代实例随 apply 交付，并计入 README `**change 清单**`（本批第 6 条） | 门禁双向一致性要求「声明 = 携带」 | 不声明：否决（孤儿 change 直接阻断） |

## 关键取舍

- **选了什么**：把义务落成「一条 SKILL 义务 + 一条门禁条目 + 一个新判定」；实例由 qualify 在每轮产出。
- **放弃了什么**：不动 `check_lifecycle_object_list.py` 的全量审计语义；不回填 22 份历史迭代（缺件归 F-159 / 治理轮）；不铺开 `blocked` 推进改造（只保证行存在，推进机制 §4.3 已在）。
- **代价**：准出链多一步产出；本轮在实例产出前门禁会红（fail-closed 的设计意图）；代码改动触发一次 unit 证据重跑（实例文件在指纹排除面，旧证据本身不因写表而失效）。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无 | 否 | 无 |
