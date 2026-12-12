# apply 阶段验证报告：iterate-audit-capability

> 身份锚：迭代 2026.12.12-iterate-audit-capability / change iterate-audit-capability / 分支 feature/iterate-audit-capability / 主机 LAPTOP-54A5IK37
> 日期：2026-12-12；性质：apply 阶段任务验证（准出侧分层测试证据由 qualify 另行产出）

触发面加载清单：norms/core/AGENTS-audit.md、norms/core/AGENTS-norm-authoring.md、norms/core/AGENTS-skill.md、norms/flow/AGENTS-docs-flow.md、norms/flow/AGENTS-workbench.md

## 一、守卫回归（任务 4.1 / 4.2）

| 守卫 | 输出 | rc |
|---|---|---|
| check_norms | 规范一致性：errors=0 warnings=12（既有嫌疑清单） | 0 |
| check_norm_map | OK（成员 50 件；地图 50 行） | 0 |
| check_bom_free | 受管面 BOM 校验：0 处 | 0 |
| check_skill_contracts | 契约守卫：0 处命中（旧名 0——「跑偏」退役后活跃面零命中） | 0 |
| check_skill_copy_sync | 副本同步：0 处不一致（1 个宿主镜像） | 0 |
| check_docs | [docs] OK | 0 |
| check_trigger_load | --paths 显式触碰路径集 + --report 本报告 → 见下节 | 0 |

单测：`pytest skills/aind-project-audit/tests/test_tree_view.py` — 11 passed（含 CLI schema 用例）。

## 二、tree_view 实跑（任务 4.3，机器读面见同目录 tree-view.json）

- 规模：节点 189，边 1415，配置源 defaults（norms/agents-defaults.yaml `audit.tree_view`）
- 孤立候选（C4）：25 条，全部落入两类已知合法形态——`cli/templates/**`（分发模板唯一根）与 `skills/_shared/templates/**`（skill 模板唯一根 / 契约快照）；另 1 条占位豁免
- 多源互检（C5）：3 组 diff——路由表 `AGENTS-code-<lang>.md` 泛型行 vs 六语言实名（通配枚举，非缺陷）、`norms/team/README.md` 目录说明不属层成员（根 AGENTS.md §2.3 有明文，有意排除）；skill 计数 26/26 match
- 映射断层（C11）：2 条真候选——`docs/api-reference/`（该类型无样例文档）、`CHANGELOG.md`（§1.1 推荐件缺失）；V1 分段伪影已修（嵌套路径 / 占位模板行跳过）
- 叶在位（BC1）：核对 450 个归档 change，历史叶缺 887 件（存量改名 / 迁除债面，性质判定归语义格与台账线）
- 候选对池（重叠）：12/12（cap 60 未触发），交语义格与 C7 白名单人裁

## 三、人工抽检（3 节点）

1. 孤立候选 `skills/_shared/templates/qualify.md`：活跃面引用 0 处（grep 核实；表面命中 1 处实为 `qualify-report.md` 另一成员）——引擎判定属实；其「模板唯一根、AI 装载非链接引用」的合法形态归 C7 白名单裁决。
2. 边形态（成员投影）：`docs/reference/skill-map.md` 提及 `aind-project-audit` 1 处 → SKILL.md 入边在场，计数 26/26 无误报。
3. 叶在位：归档 change `2026-12-11-add-project-audit-system` 声称的 `skills/aind-project-audit/scripts/footer_freshness.py` 在 HEAD 实存（Test-Path=True）。

## 四、文档影响豁免声明（任务 4.4）

变更-文档映射表（`AGENTS-docs-flow.md` §二）十行对本 change 触碰面（norms / skills / defaults / norm-map）零命中：norms 修订不在映射对象面；`docs/reference/norm-map.md` 同步已由任务 1.4 承载并过 `check_norm_map`。映射表无「规范修订」与「skill 增删」行属 D-53 登记的覆盖缺口，本 change 不顺手扩（主题边界）。

## 五、harden-audit-capability 二轮实跑（tree-view r2，机器读面同目录 tree-view-r2.json）

- checker_map（C3）：entries 16 / unresolvable 0 / no_anchor 2（语言政策 §四 经 norm-map 主题解析器可达）
- 多源互检（C5）：diff 3 组 → 0 组（<lang> 枚举展开 + 目录 README 排除 + 取值面 yaml 成员化）；skill-map §3 五源 26=26
- 孤立候选（C4）：25 条维持（C7 白名单裁决推迟，whitelisted 字段就绪全 False）——机制就绪待后议
- 偏离对拍（V1 首跑）：vs 上轮基线 added 0 / removed 0 / edges +1（AGENTS-audit/AGENTS-docs 修订提及边）
- 单测：tree_view 18 用例 + footer_freshness 3 + anchor 4 = 25 passed；时间炸弹测试修复（footer_freshness TODAY 硬编码 → 动态当天）
- 文档影响豁免：映射表对本 change 触碰面零命中（同 4.4 口径）