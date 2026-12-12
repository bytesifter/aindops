# 迭代需求：iterate-audit-capability（审计能力二轮演进）

- 分支：feature/iterate-audit-capability
- 批次：2026.12.12

## 需求清单

- R-1 树结构缺陷判定词族入规范（孤立 / 重叠 / 断层 / 偏离）+「无父必声明，声明必可指认」核心判据；I4 正词统一为「偏离」，「跑偏」退役
- R-2 检查矩阵五格解阻：C4（全仓活跃面孤儿）、C5（成员多源互检同值，无基准索引）、C11（映射恰一 = 边表父唯一）、BC1 转正（叶在位核对）、C3（CHECKS 表依据锚可达前向对拍）
- R-3 沉淀退役机制首批实装：N1/N2/N7 机械面沉淀标记、N6 全沉淀，报告「已沉淀」态可用
- R-4 树视图引擎 tree_view.py：六种边形态识别、孤立 / 多源互检 / 叶在位 / 候选对池四判定、`--json` 机读面
- R-5 审计发现修复：check_norms 锚归属双候选兜底（裸自指支持 + 报错列全部候选）与 AGENTS-docs.md §1.6 死锚文本修正（F-210）
- R-6 引擎精度二轮：路由表 `<lang>` 枚举展开、目录级 README 成员排除、norms 取值面 yaml 成员化、skill-map §3 五源、占位闭集③ retired `old` 键解析、checker_map 主题词解析（norm-map 主题清单作解析器）
- R-7 偏离对拍 V1：`--baseline <上轮快照>` 产出节点增删 / 边漂移候选（不判定）
- R-8 流程编排四件：rollup 细化（候选格 / 半沉淀格）、待登记清单悬空提醒、复审机械预检、增量选格档
- R-9 审计发现修复：footer_freshness 测试时间炸弹（硬编码日期过零误报）动态化

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1/R-2/R-3 | P1 | 审计能力可信度根：词族与解阻直接决定「未检查面 6→2」与判定权威 |
| R-4 | P1 | 引擎是五格解阻的执行载体，无引擎则格断言空转 |
| R-5/R-9 | P2 | 确定性 bug 修复（F-210 台账行 / 测试卫生），量小面窄 |
| R-6 | P2 | 实跑降噪（互检 diff 3→0、checker_map 全可达）直接决定 C5/C3 可用性 |
| R-7/R-8 | P2 | 偏离依赖跨轮基线（首跑铺路）；流程四件提升循环闭环质量 |

## 判据摘要

- R-1：check_norms rc=0；AGENTS-audit.md §2.1/§3.1/§3.2 词族与坐标句在场；活跃面「跑偏」零命中
- R-2：§3.3 C4/C5/C11/BC1/C3 状态 =「就绪」且断言为可执行形态；check_norms rc=0
- R-3：§3.3 N1/N2/N7 = 半沉淀标记、N6 = 全沉淀；§五 沉淀标记语法在场
- R-4：pytest skills/aind-project-audit/tests 全绿（含六边形态正反例与四判定用例）；`tree_view.py --root . --format json` 结构可解析
- R-5：check_norms 锚归属单测 4 例全绿；AGENTS-docs.md:101 指引指向 AGENTS-docs-flow §二；check_norms rc=0
- R-6：本仓实跑互检 diff 3 组 → 0 组；checker_map 16 条 unresolvable=0；单测覆盖各修复点
- R-7：`--baseline <上轮快照>` 输出 deviation 段（added/removed/edges_delta）；单测覆盖
- R-8：run-standards rollup / 悬空提醒 / 机械预检 / 增量档条目在场；check_docs rc=0
- R-9：footer_freshness 测试 TODAY 动态化；pytest 全绿（跨日期不再误报）

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无 | 否 | 无 |
