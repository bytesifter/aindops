# 台账操作标准（and-workitem-ledger 内部权威）

本文件是 `and-workitem-ledger` 的**操作标准**：登记 / 定级 / 派发 / 关闭 / 查重 / 索引。台账 schema / 状态闭集在 `dev-notes/issues.md` / `backlog.md` 文件头；定级判据在 `norms/AGENTS-priority.md`；本文件只写操作面，不复述上述正文。

> 引用基准：AndOps 仓库根（`norms/...` 按仓库根解析）。

## 一、输入

| 输入 | 来源 | 说明 |
|---|---|---|
| 待登记清单 | 收口 / 治理报告「实施发现 + 去向 / 待登记清单」 | 每条有去向 |
| 台账 | `dev-notes/issues.md` / `backlog.md` | 单写者，master worktree |
| 定级标签 | AI 逐维判断 | 每条标签带证据 |

## 二、查重

- 同证据 / 同影响面 → 合并，不新增行。
- 证据指针 [必须] 可指认；无证据的待登记项 [禁止] 登记。
- 编号稳定、不复用、不重排；新增取当前最大编号 +1（F-xx / D-xx）。

## 三、登记（register）

1. 读待登记清单；逐条查重。
2. 选目标台账：现状不对 = 问题（issues）；方向 / 能力缺失 = 需求（backlog）。
3. 逐维落标签（D1-D5），按 `AGENTS-priority.md` §四选闭集。
4. 算总分 + 保底，写「评分」列 `总分 [D1,D2,D3,D4,D5]`；「优先级」列按分带。
5. 写状态 / 去向：`待修` / `待立项` / `已派发(<change>)` / `暂缓(<复议触发点>)`。
6. 调用方报告写登记结果（编号 / 评分 / 档位 / 去向）。

## 四、定级（grade）

- 用 `scripts/ledger.py score` 复算：权重 / 保底 / 分带取 `agents-defaults.yaml` 的 `priority` 段。
- 只改当前行；[禁止] 整批重算、跨条目比较式打分。
- `P0 + 暂缓` 非法；`暂缓` 必须写复议触发点。

## 五、关闭（close）

- 关闭依据 = change / commit / 报告；日期 `YYYY-MM-DD`。
- 移入「已关闭（索引）」/「已交付 / 已拒绝（索引）」，写一句话 + 依据 + 日期。
- 归档 change 时 [必须] 复核其派发的台账项并关闭。
- 完整证据留在关闭它的 change / 报告，台账只留索引。

## 六、校验

- `check_issue_ledger.py` / `check_demand_backlog.py` 必须 rc=0。
- 评分列原子记法、P0 状态、暂缓复议点由 checker 断言。
- 台账不参与准出 / 准入门禁；分数只用于排序与取数。

## 七、边界

- 只写台账；不改代码、不做 gate、不合并。
- 不替代收口 / 治理主流程；由调用方触发。
- 跨台账分数不可比；只在同一台账 / 同一迭代内排序。

**最后更新**：2026-11-13
**版本**：0.1.0
**相关文件**：`../../../dev-notes/issues.md`、`../../../dev-notes/backlog.md`、`../../../norms/AGENTS-priority.md`、`scripts/ledger.py`
