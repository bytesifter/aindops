# Tasks

## 1. C 表闭集与准出前置接线（设计 D1）

- [x] 1.1 编写测试：`skills/_shared/tests/test_check_lifecycle_object_list.py` 增「合规 C 表全绿」「A 表外 object_type 红」「自由词 state 红」「B 表外 next_action 红」用例；验证：先跑出失败断言（TDD 红）
- [x] 1.2 实现：`verify-standards.md` §三 前置门禁增「C 表闭集」项（fail-closed，调用 `check_lifecycle_object_list.py <迭代目录>`）；验证：1.1 用例转绿
- [x] 1.3 文档更新：`templates/qualify-report.md` 的 C 表示例值改闭集词（[禁止] 自由词示例）+ 模板版本记录；验证：`check_skill_contracts.py` 绿

## 2. 报告骨架与 schema 对齐（设计 D4）

- [x] 2.1 编写测试：构造「缺第 7 必选节」「审计表 4 列」「节序错乱」三份样例报告，验证 validator 分别红、合规样例绿；验证：先跑出失败断言
- [x] 2.2 实现：`templates/qualify-report.md` 补第 7 必选节（实施发现 + 去向 / 待登记清单）、「阶段耗时与目标」「图例」标 `optional`、内容面审计表对齐 5 列；验证：2.1 用例转绿
- [x] 2.3 实现：准出前置接 `report-contract.md` §七 的 validator 检查集（对本轮产出报告执行）；验证：样例报告可机械复核，历史冻结报告不被回改
- [x] 2.4 文档更新：`report-contract.md` §五 / §七 的接线口径与「历史报告不回改」注记；验证：`check_contracts.py` 绿

## 3. static 批次收证与 runs 断言（设计 D2）

- [x] 3.1 编写测试：迭代 `runs/` 与目标机集合相等（绿）/ 缺件（红）/ 无法比对（记 not_executed 不伪造绿）；验证：先跑出失败断言
- [x] 3.2 实现：`verify-standards.md` §7.1 增 static / checks 批次回传义务 + 准出前置「runs 集合相等」断言（文件名集合 + 逐件 blob）；验证：3.1 用例转绿
- [x] 3.3 集成验证：对本轮迭代目录跑一次断言，确认「无 static 证据」时如实红或如实 not_executed（不出现假绿）；验证：结果可复核
- [x] 3.4 文档更新：`verify-standards.md` §7.1 与 `deploy/README.md` 的 static 批次口径同步；验证：`check_norms.py` 绿

## 4. T2 unit 段环境隔离（设计 D3）

- [x] 4.1 编写测试：序列前置断言「unit 前必须先 down」；`down` 不可用时记「竞争环境」且不阻断闭环；验证：先跑出失败断言
- [x] 4.2 实现：`integration-standards.md` §8.3 序列插 `down`（只拆服务、不删 ns）+ 竞争环境标注口径；验证：4.1 用例转绿
- [x] 4.3 实现：同文件第二个「§8.3 证据入库前复跑门禁」改 §8.4（重号修复，F-63 同源）；验证：章节编号唯一
- [x] 4.4 文档更新：§8.3 序列表与报告「阶段耗时」栏的口径同步；验证：`check_skill_contracts.py` 绿

## 5. 回归与集成

- [x] 5.1 全量跑 `test_check_lifecycle_object_list.py`、`check_contracts.py`、`check_skill_contracts.py`、`check_norms.py`；验证：全部 rc=0
- [x] 5.2 对本轮迭代目录跑一次准出前置门禁，核对四项新增检查（C 表 / 报告体例 / runs 集合 / T2 序列）共存且不互相冲突；验证：结果中每项要么绿、要么如实记缺口，无假绿

## Workflow follow-up

- 归档前满足项目评审要求（由上层治理能力从 `openspec list` 的 `complete` 状态驱动）。
- 合并后由 master 侧复核本轮 C 表与报告体例两项新门禁的实际效果。
