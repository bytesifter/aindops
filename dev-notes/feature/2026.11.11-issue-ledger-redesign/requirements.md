# 迭代需求：2026.11.11-issue-ledger-redesign

- 分支：issue-ledger-redesign
- 批次：2026.11.11

## 需求清单

- R-1 问题台账从 `docs/roadmap.md` §7.1 迁出，落到 `dev-notes/issues.md` 单文件常驻台账；roadmap 只留指针。
- R-2 `dev-notes/` 顶层新增「常驻台账页」规则：`issues.md` 非动作目录 / 非动作实例、单文件、活台账、master 侧 skill 可更新、closed 索引、不参与门禁；norms 与布局默认值同步。
- R-3 登记与关闭采用**单写者**：feature 侧（qualify）只在验证报告写「实施发现 + 去向 / 待登记清单」，master 侧（admit / tidy / discard）统一登记、派发与关闭。
- R-4 存量 28 条无损迁移：开放项补领域 / 优先级 / 去向；已关闭项（F-11 / F-17 / F-18）入已关闭索引；`F-xx` 原号保留。
- R-5 最小 checker 与回归：ID 唯一、状态 / 领域 / 优先级闭集、已派发必有去向、已关闭项不入开放表；全量守卫套件退出 0。

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | P0 | roadmap 已被问题表污染到 28 条，方向文档不可读；不先迁出，后续一切治理都继续叠错层 |
| R-2 | P0 | 单文件台账没有位置规则就没有合法性；同时需防「常驻页」被当成动作目录 |
| R-3 | P0 | 单文件在多分支并发写必冲突；单写者是单文件可行的前提 |
| R-4 | P1 | 存量迁移是数据完整性；编号稳定关系到全部报告引用 |
| R-5 | P1 | 没有 checker，28 条之后的格式 / 状态漂移无低成本守卫 |

## 判据摘要

- R-1：`docs/roadmap.md` 匹配 `^\| F-` 行数为 0，且 §7.1 指针指向 `../dev-notes/issues.md`；该文件存在且含开放表 + 已关闭索引。
- R-2：`norms/AGENTS-docs.md` §1.8 与 `norms/agents-defaults.yaml` 的 `layout.dev_notes` 均含 `issues.md`，`dev-notes/README.md` 有常驻页说明；`check_norms.py .` 退出 0。
- R-3：`and-feature-qualify/references/verify-standards.md` §八与 `and-feature-admit/references/integration-standards.md` §八均指向 `dev-notes/issues.md`；镜像副本一致。
- R-4：台账 ID 集合恰为 `F-01`…`F-28` 且无重复；开放项领域 / 优先级 / 状态 / 去向齐全；关闭项带关闭依据与日期。
- R-5：`check_issue_ledger.py .` 对迁移后文件 rc=0；`test_check_issue_ledger.py` 全绿；四条守卫 + 全量 pytest 退出 0。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无 | 否 | 无 |
