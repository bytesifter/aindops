# Proposal：harden-audit-capability（审计能力硬化）

## Why

`iterate-audit-capability` 的实施与本仓全量实跑暴露审计能力自身 15 项问题（规范自洽 1、引擎 V1 局限 6、checker 真缺陷 1、判据未分 3、流程治理 3、编排缺位 1），全部属于同一能力面（审计能力自身的判定质量、引擎精度与流程闭环）。问题清单与实证见本 change design.md Context；其中 #11（check_norms 锚归属）已被本轮规范修订实测踩中，#4–#8 由 189 节点实跑实证。修完本 change，审计能力从「V1 可跑」收敛到「判定可信、候选可裁、流程自洽」。

## What Changes

- **规范层（#1、#13）**：`AGENTS-audit.md` §3.1/§3.2 同步树缺陷词族坐标（词族在矩阵组织与格子「谓词」字段中的地位）；§2.1 判据细化（映射行条件目标语义、BC1 存量分界基线）；C3 格解阻——断言改写为可执行形态（checker 自述表 ↔ 规范条款对拍，引擎 = `tree_view.py` checker_map 段），状态改「就绪」
- **checker 层（#11）**：`check_norms.py` 锚归属改双候选兜底（同句最近 .md + 本文件 + 根 AGENTS.md；报错信息列全部候选）——修复后 F-210 死锚（`AGENTS-docs.md:101` 自指「本文件 §三」）将自动显形，同批做死锚文本一行修（消费台账行 F-210，关闭注记交 admit 复核）
- **取值面（#4、#7 的人裁产物）**：`agents-defaults.yaml` `audit.tree_view` 增 `whitelist` 段（合法孤立形态三类、候选对池合法形态）与 `baseline` 段（BC1 存量分界日期）——内容为 design D2 建议稿，经人裁确认后落库
- **引擎二轮（#4–#10）**：`tree_view.py` 白名单消费；C5 伪影修复（路由表 `<lang>` 泛型行展开、目录级 README「不属层成员」排除）；skill-map §3 表格源补全（五源闭集兑现）；占位闭集③细化（retired-names 按 `old` 键解析，消除 new 值误豁免）；C3 checker_map 对拍段；偏离 V1（`--baseline` 对拍上轮快照产出偏离候选，不判定）
- **编排与流程（#3、#14–#16）**：`AGENTS-audit.md` §四/`audit-run-standards.md` rollup 规则细化（候选格首跑未跑 = 未验证；半沉淀格 = 已沉淀且语义面复审保留）；SKILL.md / run-standards 编排增强——待登记清单悬空提醒（报告步骤比对台账）、复审机械预检（关闭依据 commit 可达 + 归档在场）、增量选格档（挂账格子 ∪ 窗口 diff 触碰格子）
- **明确不做（边界）**：F-205 / F-206 / F-211 / D-53 台账修复五件（泳道派发，见台账去向列）；C9（blocked_by=F-206 不变）；C6 口径修订（随 F-211）

## Capabilities

skip_specs: true（`.openspec.yaml` 已声明）——规范内容变更 + 无 spec 级行为面，按 `AGENTS-workbench.md` §一 走 skip_specs，不建 spec delta。

- New Capabilities：无
- Modified Capabilities：无

## Impact

- **规范面**：`norms/core/AGENTS-audit.md`（§2.1 判据细化 / §3.1·§3.2 坐标同步 / C3 状态改写，版本 bump）；`norms/core/AGENTS-docs.md:101`（F-210 死锚一行修）
- **取值面**：`norms/agents-defaults.yaml`（`audit.tree_view.whitelist` / `baseline` 段）
- **checker 面**：`skills/_shared/tests/check_norms.py`（锚归属 + 单测）
- **skill 面**：`skills/aind-project-audit/scripts/tree_view.py` + `tests/test_tree_view.py`（引擎二轮）；`SKILL.md` + `references/audit-run-standards.md`（编排与 rollup）；`.dsh/` 镜像
- **联动**：台账行 F-210 的修复由本 change 承载（去向列注记交 admit 复核关闭）；下轮 `aind-project-audit` 复审清单追加：#1 自洽验证、C3 首跑、白名单降噪验证
- **上游锚**：`norms/core/AGENTS-audit.md` §2.1/§3.3/§五（树词族 / 矩阵 / 沉淀规则——本 change 上一轮交付物）、`norms/core/AGENTS-docs.md` §1.3（重叠判据锚）、根 `AGENTS.md` §六.4（锚归属判据）、`dev-notes/feature/2026.12.12-iterate-audit-capability/test-reports/latest/checks/tree-view.json`（实跑实证 + 偏离基线）；技术方案层该层不存在——全部修复落规范正文 / checker / 引擎 / 编排标准，无独立实现方案篇

## 触碰路径

```
norms/core/AGENTS-audit.md
norms/core/AGENTS-docs.md
norms/agents-defaults.yaml
skills/_shared/tests/check_norms.py
skills/aind-project-audit/
docs/reference/norm-map.md
.dsh/
```
