# Proposal

## Why

机器取值口径只覆盖 change 工件三件（`_PIN_ARTIFACTS = proposal/design/tasks`），`openspec/specs/**` 的持久条目写死机名既无口径也无机械信号——spec 比 change 更隐蔽（change 归档即冻结，spec 持续生效）。豁免面又靠 change 名正则猜主题：实测 `fix-machine-115` 被整条豁免（可能是「在 115 上修功能」，误免），`repair-115-testbox` 不被豁免（主题正是机器自身，误报）。

## What Changes

- **口径扩到持久条目**（`norms/flow/AGENTS-deploy.md` §九）：`openspec/specs/**` 条目无 change 的时间上下文——写具体机名 [必须] 附日期（历史事实）或改写机制表述（`<声明面根>/machines/active` 解析）；指针迁移主题的持久条目用显式声明豁免。
- **扫域扩展**（`worktree_merge_check.py`）：`machine_pinning_findings` 增加 `openspec/specs/**/*.md`（目录存在时才扫，本仓无 specs 不改变既有行为）；change 工件清单由目录枚举取得，不再写死三件。
- **豁免声明化**：优先读 change `.openspec.yaml` 的 `machine_scope: pointer` 声明；名字正则降为兜底并在 `exempted_changes` 记 `via: name`，供 assess 复核。声明缺失且名字不命中 → 照常出信号。
- **单测**：临时目录 fixture 覆盖 specs 扫描、声明豁免、正则兜底三条路径。
- **非目标**：不建通用「工件自声明」框架（与另一迭代的 openspec 准入判据裁决对齐，本 change 只落 `machine_scope` 单键）。

## Capabilities

### New Capabilities

- 无。本仓 `openspec/` 不设 specs（根 `AGENTS.md` §六.9），`.openspec.yaml` 已声明 `skip_specs: true`。

### Modified Capabilities

- 无。

## Impact

- `skills/_shared/worktree_merge_check.py`（`machine_pinning_findings` 扫域 / 豁免 / 返回结构）
- `skills/_shared/tests/test_worktree_merge_check.py`（新增 fixture 用例）
- `norms/flow/AGENTS-deploy.md` §九（口径正文）
- 下游项目：specs 存在时生效；信号仍为 advisory，不进 `reasons` / `allowed`
- 消费面 `aind-feature-assess` 的 `machine_pinning_judgment` 映射不变（多一个 `via` 字段可读）

## 触碰路径

```
norms/flow/AGENTS-deploy.md
skills/_shared/worktree_merge_check.py
skills/_shared/tests/test_worktree_merge_check.py
```
