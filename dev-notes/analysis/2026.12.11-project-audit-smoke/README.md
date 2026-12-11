# 项目审计冒烟首跑报告（add-project-audit-system）

> 身份锚：change = `add-project-audit-system`（worktree `.agents/worktrees/add-project-audit-system`）；执行入口 = 用户点名；工具 = `skills/aind-project-audit/`（C1/C6 机械脚本 + 语义格抽样）。
> 日期：2026-12-11

## 一行结论

审计循环首跑成功：机械格 C1/C6 出候选且 C1 与台账 F-205 逐条一致（回归通过），语义格抽样证据指针齐全，六态齐全（首跑两态如实为空）——审计面收敛后（审计 skill 9→2）系统可运行。

## 循环对账表（五态）

| 态 | 数量 | 说明 |
|---|---|---|
| 新发现 | 46 条候选（C6） | tag 区间合并缺归档候选（主干同步合并已免核），[未核]，建议汇总登记 1 条 F |
| 在途 | 2 条 | C1 → F-205（待修）；C2 → F-206（待修），台账开放行对拍一致 |
| 待复审 | 0 | 首跑无已关闭行 |
| 已沉淀 | 0 | 无毕业格 |
| 未检查面 | 6 格 + 1 候选 | C3（checker 自描述）/ C4（孤儿判定）/ C5、C11（与 N1 盘点）/ C7（白名单）/ C9（blocked_by=F-206）/ BC1（立废待盘点） |

## 跑格明细

- **C1（footer_freshness.py）**：扫描 34 篇，候选 25 条；Top4 = `docs/getting-started/quick-start.md`（20d）+ `docs/technical/{mode-system,assessment,report-renderer}/README.md`（17d）——与 F-205 证据**逐条一致（回归通过）**。复现：`python skills/aind-project-audit/scripts/footer_freshness.py --root .`（T4）
- **C6（tag_closeout.py）**：tags 3 个（1.0.0 / 1.1.0 / 1.2.0），区间合并 193 条 → 主干同步免核 147 条 → 缺归档候选 46 条（[未核]，含历史区间合并 `into feature/X` 与 `merge: 同步主干` 形态多样性，口径修订列矩阵复议点）。复现：`python skills/aind-project-audit/scripts/tag_closeout.py --root .`（T4）
- **语义格抽样（N1 归属加载，规范面）**：`AGENTS-audit.md` 已登记于根 `AGENTS.md` §二.2（触发：审计作业）——证据：根 `AGENTS.md` §二.2 表行 + `agents-defaults.yaml` triggers 段两信号；判定态：**通过**（T4 机械 + T1 语义，证据指针如上）

## 待登记清单（稳定小节，登记由人触发 `aind-workitem-register`）

| # | 一句话 | 证据（短指针） | 建议类型 | 影响面 |
|---|---|---|---|---|
| 1 | C6 首跑：3 个已发布 tag 区间内 46 条合并缺归档对账（含主干同步形态免核后剩余候选），历史合并没有归档 change 与台账闭环的机械对账 | `skills/aind-project-audit/scripts/tag_closeout.py` 全量输出；区间 `1.0.0..HEAD` | F | 历史遗留（审计域） |

## 矩阵修订事项（实跑反馈，列复议点）

1. C6 候选口径：`merge:` 前缀中文合并（qualify 同步形态）识别规则待细化（当前 46 条候选中混有同步形态）
2. BC1 产物存在性格：首跑盘点后定立废
3. C5 / C11 与 N1 的盘点义务（增量格登记）

**最后更新**：2026-12-11
**版本**：1.3.0
