---
name: aind-requirement-harvest
version: 0.1.2
description: "aind-requirement-harvest 需求采集（capability，只读）：从 docs / norms / code / 台账 / change 五轮采集，产出候选（含**建议**类型）+ 变更覆盖矩阵 + 证据，报告落 dev-notes/analysis/。只采候选、不改 docs、不写台账、不消费他轮审计报告。反触发：设计文档审计（走 aind-design-audit）、规范审计（走 aind-norm-audit）、实现审计（走 aind-implementation-audit）、change 上游审计（走 aind-upstream-audit）、台账登记 / 判型 / 定级（走 aind-workitem-register / aind-workitem-grade）、准出 / 准入（走 aind-feature-qualify / aind-feature-admit）。"
metadata:
  requires:
    bins: [python]
---

# aind-requirement-harvest 需求采集

把 **docs 声明、norms 规则、code 现实、台账、change 覆盖** 放在同一张证据桌上，产出候选（含建议类型）。它不修改任何东西：报告是唯一产物，判型 / 登记交 `aind-workitem-register`。

## 执行入口

执行入口 = 项目根（只读）；操作对象 = 当前树的 docs / norms / skills / 台账。用户手动触发，输入为项目根或指定采集范围。

**模式**（`profile` / `action` 选择）：

| mode | 类型 | 线 | 路径 | 终态 | 门 | 契约 |
|------|------|----|------|------|----|------|
| `harvest` | 能力 | 知识 | observe→assess | — | — | report |

**标准权威源**：`references/harvest-standards.md`（skill 内部唯一权威，随 skill 分发）。

- 执行入口判定权威表：`../_shared/references/safety-redlines.md` §一（锚点域 `object`）；本 skill 只保留下列入口细节，[禁止] 复述表内判据。
- [必须] 报告落 `entry_fingerprint`（`branch` / `worktree` / `host` / `session`；缺映射能力记 `N/A（宿主不支持会话映射）`，判据 `./base-definition.md` §七）。

## 入参

加载面零参数：调用方点名经本表参数传递；缺参数时 [必须] 显式声明作用范围（全量 / 点名）。

| 参数 | 必填 | 默认 | 类型 | 引擎绑定 | 缺席行为 |
|------|------|------|------|----------|----------|
| 项目根 | 必填 | — | 路径 | 不适用（无引擎消费面） | 停止并报原因 |
| 采集范围 | 可选 | `capability-docs` | 枚举(见标准驱动) | 不适用（无引擎消费面） | 取声明默认 |

- 项目根：待采集的树
- 采集范围：`capability-docs` / `full`

输出：`dev-notes/analysis/<YYYYMMDD>-requirements-harvest/report.md`。


## 安全红线

- **只读**：不改 docs / skills / `norms/` / `issues.md` / `backlog.md`；只写自己的 analysis 报告。
- **不替代审计**：不调用 `aind-design-audit` / `aind-norm-audit` / `aind-implementation-audit` / `aind-upstream-audit`；[禁止] 读取其报告与 finding（证据自采）。
- **不承担 gate**：不做准出 / 准入 / 合并 / 归档判定。
- **不评分 / 不登记**：候选与建议类型交 `aind-workitem-register`（最终判型 + 查重由它完成）、评分交 `aind-workitem-grade`。
- **不发明需求**：docs 没声明、code 没实现、台账没登记的事项只能作为 F 或待确认项。

## 目的

产出：

- **候选（含建议类型）**：建议 D = 能力 / 方向缺失；建议 F = 现状与声明不一致；最终类型由 `aind-workitem-register` 判定；
- **变更覆盖矩阵**：现有 change 覆盖哪些、未覆盖哪些；
- **证据**：每条候选带 `<file>:<line>` 或可复核命令输出；
- **报告**：落 `dev-notes/analysis/<YYYYMMDD>-requirements-harvest/report.md`。

不产出：docs 修订、台账条目、准出 / 准入判定、优先级分数。

## 需要做的事（义务）

- **[义务] 三层对账**：规划层（真实度 → 意图）→ 实现层（现实）→ 迭代层（变更映射），台账轮做治理对账。五轮是 `references/harvest-standards.md` 的**推荐方法**，可合并 / 调整轮次；义务是上面的输出与证据，不是“必须按顺序执行”。
- **[义务] 真实度先行**：docs 是投影，不是事实；先跑 `check_docs.py` / 读 `docs/README` 的版本、状态、链接，再读 docs 正文。
- **[义务] 证据可复核**：每条候选带文件行号、命令输出或台账位置；证据全部自采，不凭记忆、不凭对话、不引他轮报告。
- **[义务] 只读**：不改 docs / skills / `issues.md` / `backlog.md`；只写自己的 analysis 报告。候选交 master 侧 `aind-workitem-register`。
- **[义务] 报告结构**：按 `references/harvest-report.md` 七节；候选表固定列（含建议类型）。
- **[义务] 停止**：项目根无法定位、docs 不可读、台账不可读时停止并报事实；不猜。

## 停止（目标塌）

- 项目根 / docs / 台账任一不可读 → 报「输入不可用」并停止。
- 报告无法落 `dev-notes/analysis/`（目录不可写）→ 报事实并停止，不改为写 docs / 台账。

## 标准驱动

- 五轮范围、每轮输入 / 动作 / 输出、证据要求、D/F 判据、只读红线 [必须] 运行时引用 `references/harvest-standards.md`。
- 报告结构 [必须] 引用 `references/harvest-report.md`。

## 反触发

- **设计文档体系**位置 / 结构 / 内容审计 → `aind-design-audit`。
- **规范体系**八维度审计 → `aind-norm-audit`。
- **代码 vs 设计声明**审计 → `aind-implementation-audit`。
- **change 上游引用**审计 → `aind-upstream-audit`。
- **D/F 台账登记 / 定级** → `aind-workitem-register`。
- **准出 / 准入 / 合并 / 归档** → `aind-feature-qualify` / `aind-feature-admit`。

## 与共享模块的协作边界

- [禁止] 消费 `aind-design-audit` / `aind-norm-audit` / `aind-implementation-audit` / `aind-upstream-audit` 的报告；证据全部自采。
- 不运行准出 / 准入 / 台账写操作；不承担 gate。
- 与 `aind-workitem-register` 分工：本 skill 采证据，ledger 定级 / 登记 / 关闭。

**最后更新**：2026-11-19
**版本**：0.2.0
