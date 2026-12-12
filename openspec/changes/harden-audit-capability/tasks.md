# Tasks

## 1. 规范自洽与判据（先行——checker / 引擎 / 编排消费）

- [x] 1.1 `norms/core/AGENTS-audit.md` §3.1 组织补树词族坐标句（「结构完整性缺陷另依 §2.1 词族判定，格子断言可引词族」）+ §3.2 格子字段闭集「谓词」列允许取值补词族；验证：check_norms rc=0
- [x] 1.2 `norms/core/AGENTS-audit.md` §2.1 判据细化：断层行补「映射行条件目标缺失为候选，语义格按『权威面声称存在而缺失』收紧」；孤立行补「白名单豁免形态见取值面 whitelist（§六.5）」；验证：check_norms rc=0
- [x] 1.3 §3.3 C3 状态改写解阻：断言改「CHECKS 表依据锚可达且依据条款在场（前向）；反向覆盖矩阵语义格复核」，引擎改 `scripts/tree_view.py`（checker_map），状态改「就绪」；验证：check_norms rc=0
- [x] 1.4 AGENTS-audit.md 元数据 bump + `docs/reference/norm-map.md` 主题行核对；验证：check_norm_map rc=0 + check_bom_free rc=0

## 2. checker 修复（锚归属 + F-210 消费）

- [x] 2.1 `skills/_shared/tests/check_norms.py` `check_anchor_resolves` 双候选兜底（同句最近 .md + 本文件 + 根 AGENTS.md，报错信息列全部候选）；验证：新增锚形态单测 3 例（同句 .md 命中 / 裸自指本文件命中 / 双候选皆失报错含两目标）全绿 + 全仓扫描 errors=0
- [x] 2.2 `norms/core/AGENTS-docs.md:101` 死锚文本一行修（指引改指 `./norms/flow/AGENTS-docs-flow.md` §二，消费台账行 F-210，关闭注记交 admit）；验证：check_norms rc=0 且人工确认 §1.6 指引与 flow §二 权威一致。注：死锚机械面不显形——根 AGENTS.md §三 兜底巧合遮蔽（锚归属修复价值 = 误报目标修正 + 裸自指支持；死锚发现靠语义格 N2）

## 3. C7 白名单（裁决推迟——用户 2026-12-12 裁定：候选为引擎标定数据非缺陷，留待后议）

（本节无 tracked 任务。）C7 白名单裁决推迟：候选材料永久在案 = `dev-notes/feature/2026.12.12-iterate-audit-capability/test-reports/latest/checks/tree-view/tree-view.json`（孤立三类 25 条 / 候选对 12 对 / 映射真候选 2 条）；后议触发 = 任一轮审计视噪音税再议。裁决时落库路径照 design D2 建议稿：`audit.tree_view.whitelist` + `baseline.date`。

## 4. 引擎二轮（`tree_view.py`，TDD 配对）

- [x] 4.1 编写 `tests/test_tree_view.py` 增补用例：白名单豁免孤立、`<lang>` 通配展开、目录 README 排除、skill-map §3 源互检、retired `old` 键解析豁免、checker_map 段、`--baseline` 对拍；验证：pytest 收集成功（先红）
- [x] 4.2 实现白名单消费（孤立扫描跳过 whitelist 命中节点，报告带 `whitelisted: true` 标注；**段缺省 = 无豁免现状行为**——裁决推迟，机制就绪）；验证：4.1 白名单用例绿
- [x] 4.3 实现 C5 降噪：路由表 `<lang>` 泛型行按枚举展开（解析「（go / java / …）」枚举）+ 目录级 README 排除（读取norms 层 README「不属层成员」明文形态，扫描层跳过）；验证：4.1 对应用例绿 + 本仓实跑 diff 3 组 → 1 组以内
- [x] 4.4 实现 skill-map §3 表格 `aind-*` 名提取源（第五源）互检；验证：4.1 用例绿
- [x] 4.5 实现占位闭集③细化（retired-names `old` 键集合解析，节点基名 ∈ old 集才豁免）；验证：4.1 用例绿
- [x] 4.6 实现 checker_map 段（提取 check_norms `CHECKS` 表 id ↔ 依据，锚可达对拍）；验证：4.1 用例绿 + 本仓实跑 checker_map 全可达
- [x] 4.7 实现 `--baseline <json>` 偏离对拍（节点增删 / 入度漂移 / 候选池变化 → deviation 候选段，不判定）；验证：4.1 对拍用例绿

## 5. 编排与流程（SKILL.md + run-standards）

- [x] 5.1 `references/audit-run-standards.md` §四 rollup 细化：候选格首跑未跑 = `未验证`；半沉淀格 = `已沉淀`（语义面复审保留）；验证：check_docs rc=0 + 与 AGENTS-audit.md §四/§五 语义互检
- [x] 5.2 悬空提醒：run-standards §五 报告段 + SKILL.md 义务增「报告产出 [必须] 比对上轮待登记清单 ↔ 台账登记行，悬空项写入『上轮清单悬空』小节」；验证：check_docs rc=0
- [x] 5.3 复审机械预检：run-standards 复审规则段增「复审 [必须] 先机械预检（关闭依据 commit 可达 / 归档目录在场），后方入语义核对」；验证：check_docs rc=0
- [x] 5.4 增量选格档：run-standards §一 增「增量档 = 台账挂账行所属格子 ∪ 窗口 diff 触碰面格子」；验证：check_docs rc=0
- [x] 5.5 `SKILL.md` 编排同步（义务段挂 5.2/5.3，标准驱动章挂 run-standards 修订）；验证：check_skill_contracts rc=0

## 6. 集成回归与实跑验证

- [x] 6.1 `.dsh/` 镜像同步（`local_copy_sync.py`）；验证：check_skill_copy_sync rc=0
- [x] 6.2 全套守卫回归：check_norms / check_norm_map / check_bom_free / check_skill_contracts / check_skill_copy_sync / check_docs / check_trigger_load（--paths + --report）全 rc=0 + pytest 全绿；验证：逐条贴输出
- [x] 6.3 实跑二轮：`tree_view.py --root . --baseline <上轮快照>`——孤立候选降噪验证（25 条 → whitelist 豁免后剩余）、偏离对拍首跑、checker_map 全可达；验证：输出 JSON 落迭代 test-reports + 抽检结论入报告
- [x] 6.4 文档影响分析与豁免声明：映射表对本 change 触碰面（norms / checker / skill / defaults）零命中——norm-map 同步由 1.4 承载；豁免声明落本行；验证：本行声明即验收

## Workflow follow-up

- 归档与上一 change（iterate-audit-capability）同批走 `aind-feature-qualify` → `aind-feature-admit` 主链（迭代页脚 change 清单扩为两项）。
- F-210 关闭注记交 admit 台账复核（本 change 承载修复，去向列注记）。
- 下轮 `aind-project-audit` 复审清单：#1 自洽验证、C3 首跑、白名单降噪验证、偏离候选首评。
- 若 3.1 人裁修订 D2 建议稿：修订回写 `audit.tree_view` 段并同步 design.md 记因。

> 6.3 验证注记：C7 白名单裁决推迟（见 §3）——降噪验证以机制就绪形态完成（whitelisted 字段全 False），checker_map 16 条全可达、多源互检 3→0 组、偏离对拍首跑（+0/-0/边+1）；详见 verify-apply.md 二轮节。
