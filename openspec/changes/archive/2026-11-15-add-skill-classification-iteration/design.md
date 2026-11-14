# Design

## Context

- W7 `define-skill-classification` 已 25/25 complete；当前分支 `feature/define-skill-classification`；master `a99951fa`（ahead 0）。
- `worktree_merge_check` 判定：`iteration_binding=violated`（孤儿 W7）、`docs_triad` 全 missing、`test-plan` missing、`unit/systest/e2e` missing、`checks/shell-syntax=not_executed`。
- 本 change 是**迭代文档** change，不是 W7 的实现 change；不触发 qualify。

## Goals / Non-Goals

**Goals:**

- 建 `dev-notes/feature/2026.11.14-define-skill-classification/` 四文件，结构与模板骨架一致；
- README 声明批次 / change 清单（W7 + 本 meta change）/ 内容面 / 分支兼容注记；
- requirements 给 R-1..R-4；design 给 D1..D7；test-plan 给 `test-stances`（unit needed；systest/e2e not_needed）；
- 机械验证 `docs_triad=ok`、`iteration_binding=ok`（不跑 qualify / 测试）。

**Non-Goals:**

- 不执行 `/and-feature-qualify`；
- 不跑 unit / systest / e2e / 部署 / 静态检查；
- 不生成 `test-reports/` 证据；
- 不改 W7 的代码 / 规范 / docs；
- 不合并、不推送、不归档。

## Decisions

### D1 迭代目录名

**选择**：`dev-notes/feature/2026.11.14-define-skill-classification/`（分支 `feature/define-skill-classification` 可解析；迭代身份以 README 声明为准）。

### D2 README 元数据

**选择**：

```text
**批次**：2026.11.14
**change 清单**：define-skill-classification, add-skill-classification-iteration
**内容面**：norm
**分支**：feature/define-skill-classification   ← 兼容注记
```

- `change 清单` 必须同时含 W7 与本 meta change：本 change 与 W7 同 worktree 携带；只写 W7 会让本 change 变「未声明」，只写本 change 会让 W7 变「孤儿」。
- 内容面 `norm`：本轮交付是规范 / 契约；docs 是投影；checker 是执行面。`mixed` 会额外触发 `and-design-audit`；本 change 不默认。

### D3 requirements R-1..R-4

**选择**：

| R | 内容 | 判据 |
|---|---|---|
| R-1 | 分类模型（skill=载体/包；mode=类型单位；flow/capability 判据） | `AGENTS-skill` 无 skill 级类型表；`mode-schema` 含定义 |
| R-2 | capability 可带方法，不因步骤改判 flow | `mode-schema` / `mode-system` 含方法句；`and-machine-manage` 5 mode 通过 |
| R-3 | description / checker 强制分类规则 | 16 description 无标签；checker 0 命中；4 个负样例 |
| R-4 | F-40 Q2/Q4/Q5 已修；Q1/Q3 仍开 | 死引用 0；章号连续；14/16/17 计数 0；F-40 保持待修 |

### D4 design D1..D7

**选择**：汇总 W7 design 的 7 条决策：载体 / 包 / mode；两类型不加 procedure；capability 方法；删 skill 级表；checker 收紧；W3/W4/W6 follow-up；F-40 Q2/Q4/Q5 + D-06 边界。

### D5 test-plan 表态

**选择**：

```yaml
layer_stances:
  - layer: unit
    stance: needed
    reason: "checker 代码与测试改动，需入口 unit 证据"
  - layer: systest
    stance: not_needed
    reason: "无运行时行为、无入口部署路径变更"
  - layer: e2e
    stance: not_needed
    reason: "无目标环境行为变更"
```

- test-plan 必须引用 `R-1..R-4`，否则 `cross_refs=broken`。
- `static_checks` 的 `shell-syntax` 仍需 evidence；本 change 不生成，留给 qualify。
- 若评审要「规范型全豁免」，把 unit 改 `not_needed` 并给理由；但这会失去 checker 的 unit 证据。

### D6 与 W7 的绑定

**选择**：本 meta change 在 W7 worktree apply；README 清单含两者。W7 重跑 qualify 时两者都 complete；`iteration_binding` 通过。若本 change 另起 worktree，README 清单只写 W7，并把本 change 的产物复制进 W7；但当前不采用。

### D7 不执行 qualify

**选择**：本 change 的 tasks 止于四文件 + docs_triad 机械检查；不 `git add` / commit？——**实施时**需要提交四文件，但**不** merge / push / 测试 / 部署。提交是 W7 qualify 的前置，不属于本 change 的验证闭环。

### D8 内容面 / 测试档位可改

**选择**：默认 `norm + unit needed`；若评审要求 `mixed` 或全 `not_needed`，改 README 一行 + test-plan 表态，并重跑 `docs_triad`。不改 W7 代码。

## Risks / Trade-offs

- [README 清单含自身 → 自引用] → 这是同 worktree 携带两个 change 的必要声明；W7 重跑 qualify 时两者均 complete，iteration_binding 才过。
- [`norm` 不审 docs] → W7 docs 变更较小；若担心，切 `mixed` 并补 `and-design-audit`。
- [`unit needed` 但暂不跑] → 本 change 只补计划；W7 qualify 仍需 target 101 unit + static；不提前造证据。
- [四文件结构与模板不符] → 用 `skills/_shared/templates/dev-notes/` 骨架；`worktree_merge_check --iteration` 验 `docs_triad=ok`。

## Migration Plan

1. 建目录与 README。
2. 写 requirements / design / test-plan。
3. 跑 `worktree_merge_check --iteration 2026.11.14-define-skill-classification`，确认 `docs_triad=ok`、`iteration_binding=ok`；证据缺失仍会报，属预期（未 qualify）。
4. `openspec validate add-skill-classification-iteration`。
5. 提交四文件 + meta change（提交是 W7 qualify 前置；不 push / 不测试）。
6. 回滚：删除迭代目录与 meta change；不影响 W7 实现。

## Open Questions

- 内容面 `norm` vs `mixed`？默认 norm；mixed 多调 `and-design-audit`。
- unit `needed` vs 全 `not_needed`？默认 needed；全豁免更快但 checker 无 unit 证据。
- 是否把四文件提交放在本 change 内？默认提交；不提交则 W7 qualify 仍看不到。
