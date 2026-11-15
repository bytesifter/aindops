# Design

## Context

见 `proposal.md - Why`。当前约束：

- W6 在新 worktree `feature/add-requirement-harvest`，基于 master（含 W7）。
- 新 worktree 只有 W7 的迭代 `2026.11.14-define-skill-classification/`；W6 没有迭代。
- W6 `tasks.md` 仍引用旧 `2026.11.14-closeout-refactor/`。
- W6 自身是 capability（`harvest`）/ 单 mode；不改代码，不改现有 skill 行为。
- 本仓 `openspec/` 不设 specs；本 change `skip_specs: true`。

## Goals / Non-Goals

**Goals:**

- 给 W6 一个独立、可被 `and-feature-qualify` 解析的迭代目录。
- 迭代 README 同时列 W6 与本脚手架 change，避免孤儿。
- 把 W6 的迭代引用改到自己的迭代。
- test-plan 明确「无代码 / 无运行时」的表态。

**Non-Goals:**

- 不实现 `and-requirement-harvest` skill；归 W6。
- 不改 W6 的 proposal / design / tasks 其余内容（A+B+C+D 另走 update-change）。
- 不改 docs 正文、不改 checker、不写台账。
- 不新增 specs。

## Decisions

### D1 迭代身份

**选择**：

```text
目录：dev-notes/feature/2026.11.15-add-requirement-harvest/
批次：2026.11.15
分支：feature/add-requirement-harvest
内容面：norm
change 清单：add-requirement-harvest, add-requirement-harvest-iteration
```

**理由**：W6 在 2026-11-15 移到独立 worktree；日期用当天。内容面取 `norm`：交付是 skill 契约 / references / docs，没有代码；`code` 不适用。`change 清单` 同时列 W6 与本脚手架，避免 W6 或本 change 成为孤儿。

### D2 README 格式

**选择**：仿 W7 迭代 README：

- 标题 `# 迭代：add-requirement-harvest`；
- 一句话说明「W6 的独立迭代；change 契约见 W6；本目录只承载三件套与后续证据」；
- 四行元数据：`**批次**` / `**change 清单**` / `**内容面**` / `**分支**`；
- 注记：`**分支**` 为兼容注记；迭代身份以 `**change 清单**` 为准；
- 结尾 `**最后更新**` / `**版本**`。

### D3 requirements 的 5 条

**选择**：

- R-1：新增 `and-requirement-harvest`；第 17 个 `and-*`；单 mode `harvest`；capability；知识线；`observe→assess`；无终态 / 无门 / 契约 `report`。
- R-2：五轮（真实度 / 意图 / 现实 / 台账 / 变更映射）是**推荐方法**；义务是产出 D/F 候选 + 变更覆盖矩阵 + 证据；只读。
- R-3：报告落 `dev-notes/analysis/<YYYYMMDD>-requirements-harvest/report.md`；不改 docs / skills / `issues.md` / `backlog.md`。
- R-4：`docs/reference/mode-matrix.md` 加 harvest 行；W7 已合并；不改 `AGENTS-skill` 计数 / 清单。
- R-5：D-06 只记录、不实施；台账登记交 master 侧 `and-workitem-ledger`。

**理由**：这 5 条覆盖 W6 的 A/B 与 W7 后的现实；不复制 W6 的完整 proposal，只收验收面。

### D4 design 内容

**选择**：design.md 写：

- skill = 包，mode = 类型单位（W7 口径）；
- `harvest` 是 capability；五轮是 method，不是 flow；
- 报告结构 reference，不新增报告类型；
- 只读红线与台账交接；
- W7 已合并，checker 运行不编辑；
- D-06 边界。

**理由**：给 qualify 一个可读的迭代级设计；细节仍在 W6 的 design / references。

### D5 test-plan 表态

**选择**：

```test-stances
layer_stances:
  - layer: unit
    stance: not_needed
    reason: "W6 不新增代码；checker 是 W7 已有执行面，W6 只运行"
  - layer: systest
    stance: not_needed
    reason: "无部署 / 入口 / 运行时对象变化"
  - layer: e2e
    stance: not_needed
    reason: "无目标环境路径变化"
```

静态通过标准：

- `check_skill_contracts.py`：全仓 17 skill rc=0；
- `check_docs.py`：mode-matrix 行通过；
- `check_norms.py` / `check_contracts.py`：rc=0；
- 五轮样例报告能产出 D/F 候选且不改源文件。

**理由**：W6 是 skill / norm 文档，不是代码或运行时变更；unit/systest/e2e 无对象；静态 checkers 是可判定面。

### D6 W6 迭代引用

**选择**：只改 W6 `tasks.md` 第 44 行：

```text
旧：与 W1-W5 同迭代 2026.11.14-closeout-refactor
新：本 change 使用 2026.11.15-add-requirement-harvest；不再与 W1-W5 共享迭代
```

不改 W6 其他任务；A+B+C+D 另走 W6 update-change。

### D7 无代码 / 无 specs

**选择**：不新增 Python / TS 代码；不新增 specs；只写 `dev-notes/feature/` 与一行 W6 tasks。

## Risks / Trade-offs

- [迭代 `change 清单` 少列本脚手架] → README 同时列 `add-requirement-harvest` 与 `add-requirement-harvest-iteration`。
- [内容面选错] → 首版 `norm`；若 qualify 判 `mixed` / `design`，按实际调整 README，不重建。
- [unit 表态过宽] → W6 不新增代码；静态 checker 仍覆盖 skill 契约；如 W6 后续加脚本，改 `unit: needed`。
- [W6 内容仍 stale] → 本 change 只补迭代；A+B+C+D 由 W6 update-change 处理，不混入。
- [W6 旧迭代引用] → 只改第 44 行；不复制旧 closeout 迭代。

## Migration Plan

1. 新建迭代目录与 README。
2. 写 requirements / design / test-plan。
3. 改 W6 tasks 第 44 行。
4. 跑 `openspec validate add-requirement-harvest-iteration`。
5. 回滚：删迭代目录，恢复 W6 tasks 第 44 行；无代码影响。

## Open Questions

- 批次日期用 `2026.11.15`（移动日）还是 `2026.11.14`（W6 创建日）？默认 `2026.11.15`。
- 内容面 `norm` 是否足够？首版 `norm`；若 W6 被视为 skill 设计，可改 `design`。
- 是否需要一个 `add-requirement-harvest-iteration` 的 apply 任务把 README 的 change 清单列本 change？已列，不再另建。
