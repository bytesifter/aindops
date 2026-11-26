# Design

## Context

- 两个消费方各自持有切分正则：`worktree_merge_check.py:182` / `:209`（`[,，、]`）与 `worktree_branch_changes.py:79`（`[、,，/|]`）。
- 门禁侧 `iteration_binding` 用前者把页脚声明与携带集做双向一致（`worktree_merge_check.py:270-292`）；携带集侧用后者把页脚并入 `carried`（`worktree_branch_changes.py:360-368`）。
- 现有全部迭代页脚实测只用 `,` 与 `、`（`dev-notes/feature/*/README.md` 35 份清单），无 `/`、`|` 用例。
- 测试助手 `test_worktree_merge_check.py:1715` 用 `", ".join(changes)` 写页脚，未覆盖其他分隔符。

## Goals / Non-Goals

**Goals**：切分规则单一实现、两消费方同文同集；非法分隔符给出可执行错误而不是静默多解；回归覆盖三种合法分隔符。

**Non-Goals**：不改页脚声明格式本身（`norms/core/AGENTS-docs.md` §1.8「逗号分隔」原文不动）；不做「清单容错猜测」（不猜作者意图）；不改 `openspec list` 的 change 来源。

## Decisions

### D1 共享函数落在 `dev_notes_layout.py`

新增 `split_change_list(raw) -> (items, error)`：闭集 `,`（半角）/ `，`（全角）/ `、`（顿号）；返回去空白、去反引号后的名字列表与错误串（`error=None` 表示合法）。

- 理由：该模块已是布局/三件套判据的共享实现，且被 `worktree_merge_check` 直接引用；不新建模块，避免又一处「实现分家」。
- 备选：放到 `worktree_branch_changes` 再被门禁引用——否决：门禁不应反向依赖携带集模块（后者依赖 `data_plane`，耦合更重）。

### D2 非法分隔符 fail-closed，不静默容忍

原文含 `/` 或 `|` → `error = "页脚 change 清单含非法分隔符（/ 或 |）：请用逗号 / 顿号"`：

- `worktree_merge_check`：进 `iteration_binding.reasons`（门禁阻断，执行者可读）；
- `worktree_branch_changes`：进 `collect()` 的 `reason`，页脚名字不入 `carried`（其余来源仍生效）。

- 理由：静默容忍正是两消费方分家的原因；显式拒绝使口径漂移立刻可见。
- 备选：把 `/`、`|` 也纳入闭集——否决：会让「`a/b` 到底是一个名字还是两个」继续无解，且与 §1.8 的逗号声明冲突。

### D3 两入口同文同集断言

回归用例构造同一份 README 文本，分别喂 `worktree_merge_check.read_iter_declaration` 与 `worktree_branch_changes.iter_declared_changes`，断言两侧集合相等（三种合法分隔符各一组）。

- 理由：单测两处各自正确仍可能漂移，同文同集断言直接锁住不变量。

### D4 测试助手参数化

`test_worktree_merge_check.py` 的页脚构造助手改为 `sep` 参数（默认 `", "`），并让非法分隔符用例显式传入 `/`。

## Risks / Trade-offs

- [Risk] 目标项目存量页脚用了 `/` 或 `|` → 缓解：错误文案直接给合法分隔符；报错发生在门禁而非静默解析，可迁移。
- [Trade-off] `、` 被容错但规范原文仍写「逗号分隔」 → 接受：容错是事实口径，规范正文不改，避免为一件小事改规范。

## Migration Plan

1. 新增 `split_change_list` + 单测；
2. 两消费方改调共享函数（保持各自错误通道）；
3. 回归三态 + 非法分隔 + 同文同集；
4. 本迭代页脚（五条 change、半角逗号）作为首个实例复核。

回滚：共享函数保留、两消费方各自回退到原正则即可；无数据迁移。
