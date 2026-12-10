# 迭代技术方案：checker-consistency

- 分支：feature/checker-consistency
- 批次：2026.12.09

## 背景与约束

- `skills/_shared/tests/check_norms.py` 是根 `AGENTS.md` §六 声明的唯一规范一致性检查器；其元数据断言只作用于 norms 文件，`SKILL.md` 不进该断言面（29/29 用 frontmatter `x.y.z`、仅 3/29 有结尾页脚，不影响 `rc`）。
- 本仓 `openspec/` 不设 specs（§六.9）；`.openspec.yaml` 已由 `loop_ops_metrics.py` 读取，新增单键解析成本低。
- 治理报告结构存在两个权威：`templates/reports/governance.md`（schema，停在 2026-11-13）与 `templates/governance-report.md`（骨架，经 5 轮演进到 14 H2 + 8 H3）；`check()` 以整表列名精确比对、必填节顺序强校验。
- 审计面适用性无判据；`gate-rubric.md` 只为 `code` 面立「不适用（无 audit 面）」，其口径由另一 change 承载。
- 机器取值 guard 现状：扫域写死 change 三件工件、豁免靠 change 名正则；本仓无 specs，下游有。
- 边界：不动 `closeout-orchestration.md` / `gate-rubric.md`（与另一迭代的闭集扩展隔离）；不改 `deploy/`。

## 决策摘要

| 序号 | 决策 | 理由 | 备选与否决原因 |
|------|------|------|----------------|
| D1 | 版本唯一锚 = frontmatter `version`；结尾字段只约束规范 / 标准 / `docs/` | 双锚会产生两种契约版本真值 | 「可选页脚」：仍留双真值，否决 |
| D2 | 计数断言改声明驱动：缺声明 `note`、有声明强断言 | 本仓永远绿，价值在下游；降级避免无声明位的规范体系假红 | 继续写死（脆）；从目录自动生成（造第二权威） |
| D3 | 新守卫 `norm-path-existence`：仓内前缀路径存在性 + 外置层 / 示例 / 退役层分档；首版 warning，同 change 转 error | 只读探测 199 处候选、11 处缺失可收敛；退役层单独 `note` 不白名单，避免真缺陷被放掉 | 直接 error（11 条需一次人裁）；永远 warning（等于没装门） |
| D4 | 新守卫不并入 `check_docs` | `check_docs` 只管 `docs/` 元数据与链接；norms 基址层感知（F-178 未收）需要独立解析 | 双解析器会分叉 |
| D5 | 治理报告权威 = 现行骨架，schema 收敛为交接契约 | 候选表含会话对象（无 SHA），schema 的「尖端 SHA」列对会话行不可填；骨架三小节已明文标注「契约小节」 | schema 权威（砍 5 轮长尾节）；誊写式（schema 变影子，下轮复发） |
| D6 | 必填收敛为 6 节（要点 / 总览 / 候选对象 / 派生残留 / 已合并载体残留 / 结果），长尾节转可选 | 漂移源是长尾节的「必填」约束 | 保留 8 节必填（迫使骨架改名 / 合并） |
| D7 | 骨架补 `## 结果`（动作结果之后、图例之前） | `report-contract.md` §五「结果节非空是完成前置」 | 把「动作结果」改名结果（语义不同：台账 vs 结论） |
| D8 | 审计三态判据落 `aind-design-audit/references/audit-standards.md`；路由表不动 | 谁审计谁判；避开与闭集扩展同文件冲突 | 落 `gate-rubric.md`（同文件冲突）；落 `closeout-orchestration.md`（路由表非判定位） |
| D9 | 机器豁免：`.openspec.yaml` 的 `machine_scope: pointer` 声明优先，名字正则兜底并记 `via` | 实测 `fix-machine-115` 误免、`repair-115-testbox` 误报；名字不可靠 | 扩正则（治标）；只认声明（存量迁移面大） |
| D10 | specs 持久条目无豁免面：写具体机名须带日期，否则写机制表述 | spec 无 `.openspec.yaml`，另造声明位会引出第二套约定 | 给 spec 造声明位：否决 |

## 关键取舍

- **守卫转 `error` 的代价**：规范里任何「示例性路径」都必须进白名单或带示例标记，新增示例要走一次评审；换来的是「规范写的仓内路径不再失真」。白名单当前 5 项（外置层 1 / 下游文档类型 1 / 已删除别名 1 / 退役层 2 走 note）。
- **schema 收敛为交接契约**：长尾节的体例约束下沉到 `aind-env-tidy` 内部标准，schema 不再兜底；代价是新增长尾节可能偏离人读惯例，收益是 schema 不再每轮追骨架。
- **声明优先 + 名字兜底**：存量未声明的 change 仍可能有误免，但 `via=name` 使误免可见；完全只认声明则存量全部要补声明，迁移面过大。
- **F-106 不入本轮**：实测已修完（示例已是 `provision`、导语已是 29 个、计数断言已存在），无工作可做；关闭交 master 侧台账动作。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 所有已接入项目 | `aind update` 刷新技能副本与规范指针 | 是（`SKILL.md` 结尾双锚形态不再合规；新守卫对下游规范体系生效，缺声明位记 `note` 不阻断） | 无（随包分发） |

## 非目标

- 不统一规范链接基址；不扩审计路由闭集；不建通用工件声明框架；不做报告类型 / 落点分离
