# 迭代技术方案：2026.11.12 declare-priority-rules

- 分支：feature/declare-priority-rules
- 批次：2026.11.12

## 背景与约束

- 工作项定级现状无判据：需求模板要求「写依据」但不说什么算 P0；台账只有 P0/P1/P2 闭集；`docs_triad` 门禁只判占位。
- 传统成本口径（行数 / 人天）在 AI-native 下失效：本仓实测一次提交 418 行（`a2329bb4`）、一轮集成验证约 12 分钟且每轮沉淀 2–4 个 Completed Job。
- 不可动的边界：审计类 skill（and-design-audit / and-norm-audit / and-implementation-audit）的「[禁止] 引入严重度/优先级分级」约束；台账不参与门禁；规范数值走 `agents-defaults.yaml`（`AGENTS.md` §六.5）；`docs/` 不承载规则（`openspec/config.yaml` context）。
- 分发面事实：`norms/` 与根 `AGENTS.md` 是**单源指针面**（目标项目指针指向本机源仓，`installs.json` 登记 `source.repoRoot`）；`skills/` 是随包副本面。判据与数值配套 → 归指针面；源仓缺失时判据不可达，须写降级。

## 决策摘要

| 序号 | 决策 | 理由 | 备选与否决原因 |
|------|------|------|----------------|
| D1 | 落点四处：`norms/AGENTS-priority.md` 正文 + `agents-defaults.yaml` 数值 + 根 `AGENTS.md` 触发行 + 台账指针 | 判据约束「登记 / 定级行为」（非运行期被代码读取）且与数值配套 → 归指针面；`AGENTS.md` 是唯一无条件注入读物，缺触发行则判据不可发现 | `docs/technical/` 违反「docs 不承载规则」；`skills/_shared/references/` 会形成「契约随包、数值远引」混搭且本轮不涉 skill；`openspec/config.yaml` context 越界 |
| D2 | 五维权重 30/25/20/15/10（D1 影响 / D2 频率 / D3 不可逆 / D4 解锁 / D5 成本） | D1 主导；治理带宽固定使复发最贵（D2 高）；批量执行放大误操作（D3=20）；D5 降为 10 避免「便宜但无用」冒头 | 四维合并丢「可还原来源」区分；D5=15 抬高低价值项相对位次 |
| D3 | 标签制：每维 0–5 闭集，标签必附可指认证据；禁止跨条目比较式打分 | 把「判断」压成「选标签」，抑制生成侧打分通胀 | 连续 0–100 打分不可复核、必然通胀 |
| D4 | 成本重定义为「人类介入点 + 验证轮次」 | AI-native 下行数与风险不相关；稀缺资源是验证轮次与确认点 | 行数 / 人天已证失效（背景事实） |
| D5 | 两条保底（D1=5→≥65；D3=5→≥60）+ 分带只作阅读、执行按分数降序取前 N | 防「阻断但贵」被价格拖低；档位是标签不是承诺，容量决策由取前 N 承载 | 无保底时 F-28（不可逆但偶发）会掉出 P0；按分带直接执行会与历史承诺范围偏差 |

> 完整决策（含九条 D1–D9 论证、29 行校准表与全部否决备选）见 `../../openspec/changes/declare-priority-rules/design.md`（单一权威，本节为执行摘要）。

## 关键取舍

- 判据只做「怎么算」，不做「谁来算」的义务接线（四 skill 标准指针与 checker 断言留下游 change）：代价是本轮无机械校验，靠「登记时复核上一行记法」过渡（判据 §十 已写明）。
- 台账既有行**不追溯重算**：换取消除与 `close-reclaim-chain`（在途，将改写 F-15/21/23/24/29 五行）在 `issues.md` 上的大面积合并冲突；回填时机 = 下一轮 admit / tidy（判据 §九）。
- 打分对象为「工作项」（需求 / 问题），[禁止] 外溢到审计发现：保住三个 audit skill 的「禁止分级」约束不被架空。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| and-feature-qualify / and-feature-admit / and-env-tidy / and-feature-discard | 各自 references 标准加判据指针（定级 / 登记义务） | 否 | 拟立 `wire-priority-contract-consumers` |
| check_issue_ledger.py | 四条机械断言（P0⇒待修 / 已派发⇒change 存在 / P0 与 P1 行须含量化锚 / 归档收口） | 否 | 同上 |
| dev-notes/issues.md | 既有 24 行按新记法回填分数（避开在途 close-reclaim-chain 的行级改写） | 否 | 下一轮 admit / tidy 顺手重算 |
