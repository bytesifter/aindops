# Tasks

## 1. 规范修订（判定标准入文，先行——引擎与审计消费断言）

- [x] 1.1 `norms/core/AGENTS-audit.md` §二 后新增树结构缺陷判定词族（孤立 / 重叠 / 断层 / 偏离）与「无父必声明，声明必可指认」核心判据（含占位声明闭集：charter §七 占位桩 / 规范显式未实现条款 / retired-names.yaml；重叠语义判据锚 `./norms/core/AGENTS-docs.md` §1.3）；I4 括注口语词「跑偏」删除（正词「偏离」；同批统一 code-face.md 与 implementation-audit-report.md 模板用词，词级旧名入 retired-names.yaml 守卫）；验证：`python skills/_shared/tests/check_norms.py . --format text` rc=0 且模态标记仅 [必须]/[禁止]/[推荐]
- [x] 1.2 §三 全量格表断言改写：C4 对象域扩全仓活跃面（孤儿 = 入度零且无占位声明）、C5/C11 改多源互检口径（互检同值，无基准索引）、C11 补「映射恰一 = 边表父唯一」、BC1 候选格转正（叶在位核对，blocked_by 清空）、N3 扩域（全树同题唯一，判据锚 §1.3）；验证：check_norms rc=0 + 按 §3.1 逐格自查无同题双格
- [x] 1.3 §3.3 状态字段沉淀标记：N1/N2/N7 = `已沉淀（机械面→check_norms；语义面保留）`、N6 = `已沉淀（→check_norms）`；验证：check_norms rc=0 + 报告对账「已沉淀」态取数口径在 §四/§五 语义自洽
- [x] 1.4 AGENTS-audit.md 元数据（「最后更新」+ 版本 x.y bump）+ `docs/reference/norm-map.md` AGENTS-audit.md 主题行同步核对；验证：`check_norm_map.py` rc=0 + `check_bom_free.py` rc=0

## 2. 取值面

- [ ] 2.1 `norms/agents-defaults.yaml` 增 `audit.tree_view:` 段（shingle 相似阈值 / n-gram / 扫描范围 / 排除面 / 候选池上限，注释注明 [禁止] 当作判据第二份正文）；验证：python yaml 解析 rc=0 + 2.3 引擎测试断言读取该段

## 3. 树视图引擎（`skills/aind-project-audit/`，TDD 配对）

- [ ] 3.1 编写 `tests/test_tree_view.py`：fixture 迷你仓覆盖六种边形态各一正反例、占位声明三形态、孤立 / 断层 / 叶缺 / 候选对四判定用例；验证：`pytest skills/aind-project-audit/tests/test_tree_view.py` 收集成功（先红）
- [ ] 3.2 实现 `scripts/tree_view.py` 边识别层（六形态）+ 树视图构建；验证：3.1 边识别与视图构建用例全绿
- [ ] 3.3 实现四判定：入度+占位（孤立）、多源互检（源闭集任一缺失降级记因）、叶在位（页脚 change 清单 ↔ 归档实存）、同域候选对池（shingle 预筛，读 `audit.tree_view` 段）；验证：3.1 判定用例全绿
- [ ] 3.4 `--json` 机读面（孤立 / 多源互检 / 叶在位 / 候选对四段 + 候选池大小字段）；验证：单测断言输出 schema + `python skills/aind-project-audit/scripts/tree_view.py --root .` 结构可解析

## 4. 集成回归与实跑验证

- [ ] 4.1 `.dsh/` 镜像同步（`local_copy_sync.py`）；验证：`check_skill_copy_sync.py` rc=0
- [ ] 4.2 全套守卫回归：`check_norms` / `check_norm_map` / `check_bom_free` / `check_skill_contracts` / `check_skill_copy_sync` / `check_docs` / `check_trigger_load` 全 rc=0；验证：逐条贴输出
- [ ] 4.3 本仓实跑首份树视图：四段输出在场、mode-matrix 计数 26=26 不误报、抽检 3 节点人工核对（1 孤立候选 + 1 边 + 1 叶在位）；验证：输出 JSON + 抽检结论记入迭代验证报告
- [ ] 4.4 文档影响分析与豁免声明：变更-文档映射表（`AGENTS-docs-flow.md` §二）十行对本 change 触碰面（norms / skills / defaults / norm-map）零命中——norms 修订不在映射对象面，norm-map 同步已由 1.4 承载；映射表无「规范修订」与「skill 增删」行属 D-53 登记的覆盖缺口，本 change 不顺手扩（主题边界）；验证：本行声明即验收

## Workflow follow-up

- 归档走 `aind-feature-admit` 主链（准出先走 `aind-feature-qualify`：分层测试证据 + 推送分支）。
- 下轮 `aind-project-audit` 复审义务：N1/N2/N6/N7 沉淀验证 + C4/C5/C11/BC1 首跑（关闭行所属格子必跑规则）。
- C7 白名单人裁会：待引擎首轮候选对池产出后裁决跨面合法形态清单。
- C6 主干同步免核口径修订、checker 自指检测（F-210 线）：各自独立 change，不在本批。
