---
name: and-requirement-harvest
version: 0.1.0
description: "and-requirement-harvest 需求采集（capability，只读）：从 docs / norms / code / 台账 / change 五轮采集，产出 D/F 候选 + 变更覆盖矩阵 + 证据，报告落 dev-notes/analysis/。只采 D/F 候选、不改 docs、不写台账、不替代 5 审计。反触发：设计文档审计（走 and-design-audit）、规范审计（走 and-norm-audit）、实现审计（走 and-implementation-audit）、change 上游审计（走 and-upstream-audit）、台账登记（走 and-workitem-ledger）、准出 / 准入（走 and-feature-qualify / and-feature-admit）。"
metadata:
  requires:
    bins: [python]
---

# and-requirement-harvest 需求采集

把 **docs 声明、norms 规则、code 现实、台账、change 覆盖** 放在同一张证据桌上，产出可登记的 D/F 候选。它不修改任何东西：报告是唯一产物，登记交 `and-workitem-ledger`。

## 执行入口

执行入口 = 项目根（只读）；操作对象 = 当前树的 docs / norms / skills / 台账。用户手动触发，输入为项目根或指定采集范围。

**模式**（`profile` / `action` 选择；类型属于 mode，不属于 skill）：

| mode | 类型 | 线 | 路径 | 终态 | 门 | 契约 |
|------|------|----|------|------|----|------|
| `harvest` | 能力 | 知识 | observe→assess | — | — | report |

**标准权威源**：`references/harvest-standards.md`（skill 内部唯一权威，随 skill 分发）。

## 入参

| 参数 | 含义 | 默认 |
|------|------|------|
| 项目根 | 待采集的树 | 无（须可定位） |
| 采集范围 | `capability-docs` / `full` | `capability-docs` |

输出：`dev-notes/analysis/<YYYYMMDD>-requirements-harvest/report.md`。

## 安全红线

- **只读**：不改 docs / skills / `norms/` / `issues.md` / `backlog.md`；只写自己的 analysis 报告。
- **不替代审计**：不调用 `and-design-audit` / `and-norm-audit` / `and-implementation-audit` / `and-upstream-audit`；只消费既有报告。
- **不承担 gate**：不做准出 / 准入 / 合并 / 归档判定。
- **不评分 / 不登记**：D/F 候选交 `and-workitem-ledger` 的 master 侧 `register` / `grade`。
- **不发明需求**：docs 没声明、code 没实现、台账没登记的事项只能作为 F 或待确认项。

## 目的

产出：

- **D/F 候选**：D = 能力 / 方向缺失；F = 现状与声明不一致；
- **变更覆盖矩阵**：现有 change 覆盖哪些、未覆盖哪些；
- **证据**：每条候选带 `<file>:<line>` 或可复核命令输出；
- **报告**：落 `dev-notes/analysis/<YYYYMMDD>-requirements-harvest/report.md`。

不产出：docs 修订、台账条目、准出 / 准入判定、优先级分数。

## 需要做的事（义务）

- **[义务] 五轮采集**：真实度 → 意图 → 现实 → 台账 → 变更映射。五轮是 `references/harvest-standards.md` 的**推荐方法**，可合并 / 调整轮次；义务是上面的输出与证据，不是“必须按顺序执行”。
- **[义务] 真实度先行**：docs 是投影，不是事实；先跑 `check_docs.py` / 读 `docs/README` 的版本、状态、链接，再读 docs 正文。
- **[义务] 证据可复核**：每条 D/F 带文件行号、命令输出或台账位置；不凭记忆、不凭对话。
- **[义务] 只读**：不改 docs / skills / `issues.md` / `backlog.md`；只写自己的 analysis 报告。D/F 交 master 侧 `and-workitem-ledger`。
- **[义务] 报告结构**：按 `references/harvest-report.md` 七节；D/F 候选表固定列。
- **[义务] 停止**：项目根无法定位、docs 不可读、台账不可读时停止并报事实；不猜。

## 停止（目标塌）

- 项目根 / docs / 台账任一不可读 → 报「输入不可用」并停止。
- 报告无法落 `dev-notes/analysis/`（目录不可写）→ 报事实并停止，不改为写 docs / 台账。

## 标准驱动

- 五轮范围、每轮输入 / 动作 / 输出、证据要求、D/F 判据、只读红线 [必须] 运行时引用 `references/harvest-standards.md`。
- 报告结构 [必须] 引用 `references/harvest-report.md`。

## 反触发

- **设计文档体系**位置 / 结构 / 内容审计 → `and-design-audit`。
- **规范体系**八维度审计 → `and-norm-audit`。
- **代码 vs 设计声明**审计 → `and-implementation-audit`。
- **change 上游引用**审计 → `and-upstream-audit`。
- **D/F 台账登记 / 定级** → `and-workitem-ledger`。
- **准出 / 准入 / 合并 / 归档** → `and-feature-qualify` / `and-feature-admit`。

## 与共享模块的协作边界

- 可消费 `and-design-audit` / `and-norm-audit` / `and-implementation-audit` / `and-upstream-audit` 的既有报告；不调用这些 skill。
- 不运行准出 / 准入 / 台账写操作；不承担 gate。
- 与 `and-workitem-ledger` 分工：本 skill 采证据，ledger 定级 / 登记 / 关闭。

**最后更新**：2026-11-15
**版本**：0.1
