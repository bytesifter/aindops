# Design

## Context

- `skills/_shared/worktree_merge_check.py:1898-1944`：`_PIN_ARTIFACTS = ("proposal.md","design.md","tasks.md")`；`_RE_POINTER_THEME = machine|rebind|repoint` 对 change 名做 `search` 整条豁免；`machine_pinning_findings` 只扫 change 工件，返回 `{items, exempted_changes}`，独立字段 fail-open（不进 `reasons` / `allowed`）。
- 消费面：`aind-feature-assess` 把 `items` 映射为 `warning` findings，语义按 `AGENTS-deploy.md` §九 三态判定；`exempted_changes` 不产 finding。
- `.openspec.yaml` 已有读取先例（`loop_ops_metrics.py:203-210` 读 `created`），新增单键解析成本低。
- 本仓 `openspec/` 不设 specs（根 `AGENTS.md` §六.9）→ specs 扫描在本仓为空跑，价值在下游。
- 实测正则行为：`fix-machine-115` → 豁免（误免）；`repair-115-testbox` → 不豁免（误报）。

## Goals / Non-Goals

**Goals:**

- `openspec/specs/**` 持久条目纳入信号面（下游生效）。
- 豁免从「名字猜测」改为「显式声明优先 + 名字兜底」，并让兜底可被复核（记 `via`）。
- 不改变本仓既有行为（无 specs 时不新增信号）。

**Non-Goals:**

- 不建通用「工件自声明」框架（与另一迭代的 openspec 准入判据裁决对齐，只落 `machine_scope` 单键）。
- 不改 assess 映射与 `gate-rubric.md`；不改 spec 目录创建流程。

## Decisions

**D1 扫域：specs 目录存在才扫。**

- 实现：`openspec/specs/**/*.md` 目录存在时遍历；不存在直接跳过。
- 理由：本仓无 specs，硬扫是永久空转；下游有 specs 时自然生效。
- 备选：无条件扫（空目录无害但会把「缺失」当异常）；加 config 开关（多一个声明面）。

**D2 豁免：声明优先，名字正则兜底。**

- 声明位：change `.openspec.yaml` 的 `machine_scope: pointer`；命中则整条豁免，`exempted_changes` 记 `via: "declaration"`。
- 兜底：名字正则仍生效，但记 `via: "name"`，供 assess 复核（误免可见）。
- 理由：名字永远猜不准主题；声明是单一可指认来源。
- 备选：扩正则（只治误报）；只认声明——否决：存量 change 全部要补声明，迁移面过大。

**D3 spec 条目的三态语义：无豁免面。**

- spec 无 change 时间上下文：写具体机名只有**附日期**（历史事实）可接受；其余一律出信号（`warning` 由 assess 判）。
- 指针迁移主题的持久条目**不需要豁免**——写机制表述（`<声明面根>/machines/active` 解析）即可，这正是规范要求的形态。
- 备选：给 spec 也造声明位——否决：spec 无 `.openspec.yaml`，另造 `> 机器主题：…` 标记会引出第二套约定。

**D4 工件清单由目录枚举，不再写死三件。**

- 实现：列出 `openspec/changes/<name>/` 下 `*.md`（限 `proposal` / `design` / `tasks` 命名，防止误扫临时笔记）。
- 理由：新增工件自动纳入；命名白名单避免把笔记类文件当工件。

## Risks / Trade-offs

- [与另一迭代的声明机制重复] → 只落 `machine_scope` 单键，代码注释标「接口留白，等准入判据裁决」；不在本 change 造框架。
- [fixture 污染仓] → 单测用临时目录，不写仓内 `openspec/`。
- [spec 行扫描误报合同类文本] → 沿用 advisory + `dated` 从宽；误报成本 = assess 判一次，不阻断。

## Migration Plan

代码 + 规范同步：先改 `machine_pinning_findings` → 加单测 → 改 `AGENTS-deploy.md` §九 口径。下游无需迁移（advisory 信号；豁免入口向后兼容：无声明时行为与现状一致，仅多 `via` 字段）。
回滚：单文件 revert；`via` 字段为增量字段，回退不影响消费面。
