# change↔代码一致性核对报告：enforce-branch-change-binding

- 核对时间：2026-11-09
- 核对对象：openspec change `enforce-branch-change-binding`（口径重取：`worktree_branch_changes.py` 命名 ∪ diff ∪ 工作树，source=branch，列表非空 1 项）
- 核对能力：openspec 自带 `openspec-verify-change` 工作流（只读，[禁止] 修改代码或 change 产物）
- 档位（profile）：`delivery`
- 判定口径：仅「带 `<file>:<lines>` 证据的 CRITICAL」停下；无位置证据 finding 一律显式标注

**结论字段：可复核 CRITICAL 数：0**

## Summary Scorecard

| Dimension    | Status |
|--------------|--------|
| Completeness | 11/11 tasks（state all_done）；Spec Coverage = Not applicable（change 声明 `skip_specs: true`，本仓宪法 §六.9 不设 specs——尊重既定豁免，不臆造产物） |
| Correctness  | Not applicable（无 delta specs，无 ADDED / MODIFIED / REMOVED / RENAMED requirements 可核） |
| Coherence    | Design Adherence 全遵（D1-D6 逐条对树证据见下）；Code Pattern Consistency 无偏离 |

## Design Adherence（D1-D6 对树证据）

| 决策 | 实现证据（可复核位置） | 判定 |
|------|------------------------|------|
| D1 口径复用 `worktree_branch_changes`，不引第三口径 | `skills/_shared/worktree_merge_check.py:106`（`import worktree_branch_changes as wbc`）；`skills/_shared/worktree_merge_check.py:1031` 起 `branch_binding` 只消费 `named_change` / `diff_changes` / `worktree_changes` 名字集，未复制口径实现、未跑三态结论 | 遵循 |
| D2 fail-closed 无豁免、基数 0 放行 | `skills/_shared/worktree_merge_check.py:1044-1060`（仅基数 > 1 判 violated；0 / 1 ok）；judge 内绑定计算独立于 pure_doc 分支，纯文档豁免不触及绑定 | 遵循 |
| D3 `judge()` 内判定块、JSON `branch_binding` 字段剔 reasons、无 CLI 新参数 | `skills/_shared/worktree_merge_check.py:1216`（fail-closed 早退 return）与 `:1368`（正常 return）均含 `{k: v for k, v in binding.items() if k != "reasons"}`；`main()` argparse 未新增参数（diff 仅判定块与注释） | 遵循 |
| D4 三点 diff 无 master 侧污染由测试固定 | `skills/_shared/tests/test_worktree_merge_check.py:1566`（`test_branch_binding_merge_master_no_master_side_pollution`：分支合入 master 后关联集恒等自身） | 遵循 |
| D5 S3 归 AI 门禁层、零新检查器 | `skills/and-feature-admit/references/integration-standards.md:128`（§八「声称对树核对」检查项：写入时点核对 + 历史快照语义 + T2 追加更正行）；diff 清单无任何新增检查器文件（全为既有文件编辑） | 遵循 |
| D6 义务向前生效 + 在途预检 | `openspec/changes/enforce-branch-change-binding/tasks.md:5`（1.1 已勾）；`dev-notes/feature/2026.11.09-enforce-branch-change-binding/README.md`（两在途分支基数 1 预检表）；引擎/门禁均无过渡期开关 | 遵循 |

## Code Pattern Consistency

- 新增引擎代码遵循本文件既有惯例：共享模块 `sys.path.insert` + `import ... as ...  # noqa: E402` 注释式分工说明（`skills/_shared/worktree_merge_check.py:106` 与既有 `:105` 同款）；reasons 透出与字段剔重复用 `docs_triad` 同款模式；docstring 判定口径与输出契约同步更新。
- 新增测试遵循测试文件惯例：节注释分隔、`_git_repo` / `_triad` 复用、中文 docstring 声明判据；模块头行为清单同步补 bullet。
- finding：无（无显著偏离，不以风格细节凑数）。

## Findings 分组

### CRITICAL（带位置证据）

（无。）

### CRITICAL（无位置证据）

（无。）

### WARNING

（无。）

### SUGGESTION

（无。）

## Not applicable / Not verified 清单

- Spec Coverage / Requirement Implementation Mapping / Scenario Coverage：**Not applicable**——change 声明 `skip_specs: true`（`.openspec.yaml`），status 对 specs 标 skipped；按核对规范不将其计为跳过检查、不计入就绪评估，也不为取净报告补造 spec 产物。
- 其余适用检查（Task Completion / Design Adherence / Code Pattern Consistency）均有可用证据，无 Not verified 项。

## Final Assessment

**All checks passed（适用检查全部通过）。Ready for archive。**
核对退出判定：可复核 CRITICAL 数 0 → 按 verify-standards §三 不触发停止（目标塌），闭环继续。
