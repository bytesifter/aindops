# 迭代需求：2026.12.10-clear-open-workitems

- 分支：feature/clear-open-workitems
- 批次：2026.12.10

## 需求清单

- R-1 收口检查器按报告类型分派（F-204），生命周期冻结实例按历史动作别名解析（F-191）
- R-2 CLI `engines` 基线提至 Node ≥22，devDeps 升至 TypeScript 7 / `@types/node` 24（F-156）
- R-3 docs 页脚版本 / 时点与示例路径去个人化（F-148 / F-198）
- R-4 旧名台账重复键修复 + 结构守卫，`mode-schema` 闭集对齐，官方链接修正（F-197）
- R-5 台账证据锚 / 新鲜度四态 / close 键归一 / retype 引用改写（D-51 / F-189 / F-190）
- R-6 内容面 / host 结构 / 轻量通道 / trigger 的单一权威收敛（F-193 / F-195 / F-196）
- R-7 技术方案上游锚对齐现行节标题与 3.x 迁移记录（F-194）
- R-8 五个限定词登记 + 「通道 / CARRIER / 承载形态」消歧（F-192）
- R-9 换测试机两条隐含前提显式登记（F-13）
- R-10 本地测试合规论证与失效条件补登（F-16）
- R-11 优先级纪律四与 checker 断言的时点边界（F-37）
- R-12 三件套逐项引用与确认人格式明确，存量不追溯（F-199 / F-200）
- R-13 `agents-defaults.yaml` `layout.local_private` 私有学习面兜底（D-49）
- R-14 skill 加载面基线棘轮 + 新增 skill 3KB / 200 字上限（D-45）
- R-15 原生加载宿主分类 + frontmatter 兼容 + AAIF 外部锚（D-30）
- R-16 规则集版本化缓存与报告溯源（F-57）
- R-17 规范 / skill 引用基址统一为仓库根，失效路径修正（F-178 / F-147）
- R-18 `runs` 30 天留存窗口与最小保留口径（F-183）
- R-19 产品名为专名、停用 AI-native 展开式（D-43）
- R-20 模板结构权威保留 + 判据正文前向禁令（D-41）

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-5 | P0 | 台账不可复核 / 写链必然红，阻断收口链 |
| R-1 / R-17 | P1 | 检查器假红与全仓引用断裂，影响每轮收口与审计 |
| R-16 / R-14 | P1 | 规则集不可复现、加载面无门，属能力底座 |
| R-2 / R-4 / R-6 / R-7 / R-8 / R-13 / R-15 / R-19 / R-20 | P2 | 规范 / 文档 / 声明面债务，可由后续轮次分批消费 |
| R-3 / R-9 / R-10 / R-11 / R-12 / R-18 | P2 | 文档卫生 / 口径补登，成本低 |

## 判据摘要

- R-1：`check_report_schema.py --type integration --report <报告>` rc=0；`check_lifecycle_object_list.py .` rc=0
- R-2：`cli/package.json` `engines.node=">=22"`；`npm test` 128 passed
- R-3：`docs/**` 无 `D:/code/andops`；8 处页脚版本 / 时点与内容变更日一致
- R-4：`check_skill_contracts.py` 0 命中；`retired-names.yaml` 无重复键；`mode-schema` §一 / §四闭集一致
- R-5：`ledger.py precommit` 0；证据审计开放集 broken=0；close 键归一与 retype 改写单测通过
- R-6：`check_norms.py .` errors=0；内容面闭集 / host 树 / 轻量通道 / trigger 各自单源
- R-7：`check_docs.py .` OK；两处上游锚指到现行节标题
- R-8：词表限定词表 5 行；`check_norms` advisory 不新增
- R-9：`AGENTS-deploy.md` §6.1 含两条换机前置
- R-10：§10.1 含 `local` 合规理由与失效条件
- R-11：§七 纪律四含「登记时点 / 收口时点」区分
- R-12：§1.8 含「逐项引用」与确认人格式；模板同步
- R-13：`layout` 键集含 `local_private`；YAML 解析通过
- R-14：`check_skill_budget.py .` OK；新增 skill 超限/增长单测通过
- R-15：`compatibility.md` §3.2 / §4 含原生宿主分类；`AGENTS-skill` §一 含 AAIF 事实与 frontmatter 裁决
- R-16：`test_cache.py` 33 passed；`engine.py` 输出 `source_hash` / `ruleset_hash`
- R-17：仓根引用复核 806 条 / 0 断裂；`check_norms` advisory 不新增
- R-18：`volume_report.py .` runs over=false；`runs_retention_days=30`
- R-19：charter §二 含命名口径；product-philosophy §4 已更新
- R-20：`AGENTS-docs` §1.8 与 templates README 含「结构契约 / 前向禁令」

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无 | 否 | 无 |
