# Design：携带集剔除幽灵 change

动机见 `proposal.md`「Why」；本文件只写「怎么改」。

## Context

- `named_change(branch)`（`worktree_branch_changes.py`）只看分支名前缀，不查 change 目录是否存在。
- `collect` 把命名命中与三点 diff 命中并集后逐条读 `tasks.md` 判 `status`；目录不存在 → `total 0` → `unknown` → `verdict=undecidable`。
- 迭代 README 页脚已有 `**change 清单**` 机制（`read_iter_declaration_at`），当前未被携带集派生消费。
- 现有测试已覆盖「未知 status → undecidable」的合法场景（`test_collect_unknown_status_is_undecidable`），本 change 要区分「未知**存在**的 change」与「不存在的幽灵」。

## Goals / Non-Goals

**Goals:**
- 「分支名 = 迭代 feat_dir」这一常规形态不再产生 undecidable。
- 真幽灵（分支名像 change 但目录不存在）在输出里可见，且不阻断判定。

**Non-Goals:**
- 不改 `--completeness-only` 对单个 change 的三态语义。
- 不改三点 diff 派生的口径。
- 不把迭代页脚名单升级为**唯一**权威（命名匹配与 diff 派生仍是补充来源）。

## Decisions

### D1 命名命中要过存在性

`named_change(branch)` 返回的名字，只有在 `openspec/changes/<name>/` 目录存在（且非 `archive/`）时才进入携带集；否则记入 `phantom` 列表（含 `name` 与 `source: "branch-name"`）。

- 理由：change 身份的真实载体是 change 目录（`tasks.md` + 提案），不是分支名。
- 替代否掉：分支名一律不采用——会漏掉「分支名 = change 名」的常规场景。

### D2 `verdict` 只看真实 change

`verdict` 由真实携带集的 `status` 聚合：全部 `complete` → `complete`；存在 `incomplete` → `incomplete`；真实集为空 → `undecidable`（原语义保留：零集不可信）；`phantom` 非空只写 `phantom` 字段与 `reason` 提示，[禁止] 参与 `undecidable` 判定。

### D3 迭代页脚 `**change 清单**` 作为补充来源

若迭代 README 页脚声明了 `**change 清单**`，把其中每项并入携带集（同样过存在性：清单点到不存在的 change 记 `phantom` 并报「声明了但未建」）。

- 理由：批次多 change 时，分支名天然不等于任何单个 change；声明面是唯一能表达「本批有哪些 change」的地方。
- 替代否掉：以 `openspec list` 全量代替——会把其它分支的 change 混进来。

## Risks / Trade-offs

- [存在性过滤把「目录尚未创建」的合法规划态记成 phantom] → 如实可见；该态本就不能判完整性，提示建目录即可。
- [页脚清单与真实目录不一致] → 记 phantom 并报「声明了但未建」，由准出前置交人判，不静默。
- [旧报告里的 undecidable 结论] → 不回改历史报告；本 change 只影响新判定。

## Migration Plan

1. 提交 D1+D2（存在性过滤 + verdict 口径）；
2. 提交 D3（页脚清单补充来源）；
3. 回归 `test_worktree_branch_changes.py` 与准出前置第 3 门；
4. 以本轮批次分支实跑一次，确认 `verdict=complete` 且 `phantom=[skill-evidence-engine]`。

回滚：单点回滚即恢复「命名一律采用」；不产生假 `complete`（真实 change 的 `status` 仍逐条读）。

## Open Questions

- 无（D3 的「声明了但未建」是否阻断，已定为「记 phantom 交人判」）。
