# Design

## Context

见 `proposal.md` — Why。设计上需要落地两个现状：

1. `worktree_branch_changes.py` 现口径 = 命名匹配 ∪ `git diff --name-only <base>...HEAD`。游离态（无分支名）+ 未跟踪 change 目录时两者皆空，返回 `[]`。
2. `worktree_merge_check.py --completeness-only` 读 `openspec/changes/<name>/tasks.md` 计 done/total；**tasks.md 缺失时返回 `{total:0, done:0, incomplete:0}`**，`incomplete 0` 被读作「complete」。

两者都产生「空集 / 零集 → 恒真放行」的短路。调用方 `verify-standards.md` §二 只消费「全部 complete」这一布尔结论，无法区分「确实是零改动」与「判不出来」。

约束：`and-qualify` 的 spec 声明为「采用声明 + 指针」（`openspec/specs/and-qualify/spec.md`），行为规则正文在 `references/`；本 change 只把**可观测的门禁结论**写进 spec，机制留在共享模块与 references。

## Goals / Non-Goals

**Goals:**

- 让「worktree 携带的 changes」在游离态 + 未跟踪状态下仍可判定。
- 把两种「恒真短路」显式化为第三种结论「**不可判定**」，并规定其归宿为「交人判」，而非放行。
- 保持 `and-qualify` 入口契约（游离态允许）与 `and-admit` 契约不变。

**Non-Goals:**

- 不改入口放行/拒绝规则（游离态仍允许）。
- 不引入「多 change 共处一个 worktree → 硬停」的新规则（属独立议题）。
- 不移动门禁时序（仍在固化之前）。
- 不统一 `worktree_inventory.py` 与门禁的口径语义（二者用途不同，见 Decisions）。

## Decisions

### D1 — 识别口径：以「工作树实有」为准，叠加到命名 ∪ diff

门禁问的是「当前 worktree 实际携带什么」，故在命名匹配 ∪ 已提交 diff 之外，**再叠加工作树中未提交 / 未跟踪的 `openspec/changes/<name>/` 目录**（排除 `archive/`）。

- 判据：`git status --porcelain` 命中该路径，且目录实有、含 `.openspec.yaml`（避免误命中同名普通目录）。
- **只认「本 worktree 引入或改动」的 change**：相对基线已存在且干净的 change 不计入——否则基线（master）上滞留的未完成 change 会被误判为本 worktree 携带，令门禁对所有新建 worktree 恒判未完成（实现中实测确认）。
- 备选：扫描 `.opencode`… 无关；备选：扫描 `openspec/changes/` 下**全部**实有目录。放弃原因即上一条的恒判未完成。
- 备选：`git ls-files --others` 只见未跟踪、不见已修改，覆盖不全。

### D2 — 结论三态化：complete / incomplete / undecidable

门禁结论从布尔「全部 complete」升级为三态，且**只有 complete 放行**：

| 结论 | 条件 | 归宿 |
|------|------|------|
| complete | 实有 changes 非空，且全部 `incomplete == 0` 且任务数可信（`total > 0`） | 放行 |
| incomplete | 存在 change 的 `incomplete > 0` | 列出未完成任务 + 交人判 |
| undecidable | ① 实有 changes 非空但无法取得可信任务数（如缺 `tasks.md`）；或 ② 解析为空集且工作树无法证明「确实零 change」 | 交人判 |

关键：`total == 0` 的既有 change 目录**不得**读作 complete（这是第二种短路），必须落到 undecidable。

- 备选：保留布尔、仅把空集判 incomplete。放弃原因是无法覆盖 `total 0` 这一同样危险的短路，且调用方无从区分「真完成」与「判不出」。

### D3 — 输出契约承载三态

`worktree_branch_changes.py` 与 `worktree_merge_check.py --completeness-only` 需要把三态暴露给调用方（skill 判定），而非只给布尔。倾向：返回结构化对象（含 `verdict` 与 `reason`），保持既有字段向后兼容，新增字段为增量。

### D4 — 与 `worktree_inventory.py` 分道但不矛盾

`worktree_inventory.py` 的关联口径（命名 ∪ diff）用于**治理盘点分支关联**，语义是「分支触及过哪些 change」；门禁语义是「这个 worktree 现在实有什么」。二者**应不同**，故不强行统一：

- 保留 inventory 口径不变。
- 修改 `worktree_branch_changes.py` docstring 中「与 inventory 口径一致」的表述，澄清差异。
- `docs/ops-skills-manual.md` 的前置门禁条目同步为新口径。

### D5 — `and-admit` 传导限于「报数语义」

`and-admit` 消费 `worktree_merge_check.py` 的 `task_completeness`（只报数，不自动阻断）与 `worktree_inventory`。本 change 澄清 `total 0` 语义后，准入侧对同一报数的解读自然收敛（`0` 不再等于「无待办」），**不改其契约与判定分档**。

## Risks / Trade-offs

- [口径扩围误命中无关目录] → 以 `.openspec.yaml` 为判据、排除 `archive/`。
- [游离态正常开发中途被门禁拦成 incomplete] → 这正是期望行为（交人判），非回归；避免的是「静默放行」。
- [`total == 0` 放宽为 undecidable 可能让少量合法的空任务 change 多走一次人判] → 可接受；宁可多问一次，不可静默放行。
- [文档/口径分叉引起困惑（inventory vs 门禁）] → D4 在 docstring 与 manual 明写差异。
- [单测需覆盖游离态真实场景] → 以 temp git 仓构造 detached + 未跟踪 change 目录，断言 `[]` 变为实有集合且 `total 0` 判 undecidable。

## Migration Plan

纯 skill 行为契约，无数据迁移、无部署。变更随分支准出、经 `and-admit` 合入；回滚 = 还原 `worktree_branch_changes.py` / `verify-standards.md` / docstring 与文档。
