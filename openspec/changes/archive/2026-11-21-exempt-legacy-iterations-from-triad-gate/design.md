# Design

## Context

判据早已存在：`AGENTS-docs.md` §1.8「历史迭代目录（考古还原产物）……不进门禁解析」「三件套不造」；考古目录 README 自身契约「[禁止] 回改 / 无当期三件套」。引擎实现违反判据：`worktree_branch_changes.py` 按 diff 路径分组产出迭代集（含考古目录），`worktree_merge_check.py` 的 `docs_triad_multi` 对全量迭代判三件套。动机与两轮实证见 proposal.md「Why」。约束：过滤必须是「对齐判据」而非「新增豁免白名单」——判据形态从目录名格式 + README 声明双条件机械读取，不引入手工清单。

## Goals / Non-Goals

**Goals**

- 考古层目录（merge 日期格式 + 还原投影声明）不产出任何门禁判定项，留痕 `excluded: legacy-archaeology`。
- 活跃层判定零变化（`YYYY.MM.DD-*` 格式与现有活跃页脚声明照常全判）。
- 判据单一权威在 §1.8，引擎 docstring 指针化。

**Non-Goals**

- F-108 的 norms 全文清点（一次性迁移记录 vs 常驻规则逐条裁决）——另行不变。
- 考古目录的任何回改（README / legacy/ 内容）——其自身契约 [禁止]。
- 「存量不追溯」的宽泛豁免口径落成通用配置——本 change 只处理「考古还原目录」这一个有明确判据锚的形态。

## Decisions

**D1 过滤点 = `worktree_branch_changes.py` 分组出口**
在 diff 路径分组产出迭代集处过滤（上游最窄点）：对每个候选迭代目录判「历史层形态」——目录名匹配 `^\d{4}-\d{2}-\d{2}-`（merge 日期格式，活跃格式为 `YYYY.MM.DD` 点分）**或** README 含「考古还原」声明行；命中即从迭代集移除并记 `excluded`。下游 `docs_triad_multi` / `iteration_binding` 自然收窄，不改判定逻辑本身。备选：在 `docs_triad_multi` 入口过滤（下游点，`iteration_binding` 等其他判定仍会扫到考古层，过滤不全，弃）。

**D2 双条件机械形态**
目录名格式是必要条件；README 声明（「考古还原」行或页脚「还原投影」）是充分确认。单测覆盖：merge 格式 + 考古声明 → 排除；活跃格式 → 保留；merge 格式但无考古声明（异常形态）→ 保留并记 finding（保守不滤）。理由：误排活跃迭代的代价（门禁漏判）远高于误保考古迭代（人判一次）——保守方向从严。

**D3 排除留痕**
判定输出新增 `excluded_iterations: [{dir, reason: "legacy-archaeology"}]`，报告 / 验收可读。排除不是静默跳过——审计面可见。

## Risks / Trade-offs

- [活跃迭代被误排] → D2 双条件 + 保守方向（异常形态保留并记 finding）；单测覆盖双形态边界。
- [过滤点上游化导致其他消费方行为变化] → `worktree_branch_changes.py` 输出结构不变（迭代集变短 + excluded 字段新增），消费方（merge_check / 携带集）语义自然收窄；单测锁定输出契约。
- [F-108 裁决与本法冲突] → 本法只对齐 §1.8 既有条款，无新增口径；F-108 清点若改判 §1.8，随其 change 调整。

## Migration Plan

单点引擎改动 + 单测，随分支合入即生效；无数据迁移。两分支（ledger-systemization / reclaim-and-fingerprint-scope）合入后 docs_triad 考古层 reasons 归零。回滚 = revert 单提交。

## Open Questions

（无——判据锚、过滤点、形态双条件均已定案。）
