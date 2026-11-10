# 一致性核对报告：add-g3-reverify-guidance

- **核对日期**：2026-11-10
- **核对方式**：openspec-verify-change skill 流程（只读；openspec CLI 无原生 verify 子命令，`openspec --help` 已确认仅 `validate`）
- **核对对象**：change 工件（proposal.md / design.md / tasks.md）↔ 实现侧（`skills/_shared/worktree_merge_check.py` 引擎 + 用例组 + 双 skill 透传声明）
- **工作树**：`feature/add-g3-reverify-guidance` @ `2702ed0`（HEAD...master = 11/0）
- **档位留痕**：判定按证据强度——仅带 `<file>:<lines>` 的 CRITICAL 才阻断本轮闭环，其余记账继续

## Verification Report: add-g3-reverify-guidance

### Summary

| 维度 | 结论 |
|------|------|
| Completeness | 13/13 任务完成（`openspec instructions apply` progress 全勾，state=all_done）；Spec Coverage **Not applicable**（specs 工件 `skip_specs: true`，`.openspec.yaml` 声明，validate INFO 留痕） |
| Correctness | **Not applicable**（spec 依赖项：delta specs 不存在，无 ADDED/MODIFIED/REMOVED/RENAMED 需求可核对） |
| Coherence | Design Adherence **通过**（D1–D7 逐条与实现对照，见证据）；Code Pattern Consistency **通过** |

### Design Adherence（D1–D7 对照证据）

| 决策 | 实现证据（file:lines） | 判定 |
|------|----------------------|------|
| D1 块落引擎单一权威 | 组装 `_reverify_block` `worktree_merge_check.py:1139-1154`；早退路径填充 `:1305-1326`；主路径填充 `:1486-1487`；双 skill 侧无任何拼装实现——全仓 grep `reverify` 仅两处透传声明 + 引擎 + 用例 | 一致 |
| D2 仅 `allowed=false` 填充 | `:1486` `None if allowed else _reverify_block(...)`；用例 `test_reverify_none_when_allowed`（`test_worktree_merge_check.py:1632-1646`）+ 早退路径同样填充用例（`:1649-1665`） | 一致 |
| D3 义务面复用现算 | 层循环内 `expected = _expected_units_for(layer, units)` `:1400` → 收集 `:1414`；纯文档豁免 → `{}` `:1377`；表态畸形重投影 `:1425`；早退路径同构投影 `:1305-1306`；三态用例组 `test_worktree_merge_check.py:1749-1816` | 一致 |
| D4 机器指针读装配面 | `_machine_pointer` `:1089-1106`（缺失 / 空 / 多行 → `(None, note)`，note 并入 notes 不阻断）；降级用例 `:1667-1697` | 一致 |
| D5 `master_ahead_commits` 本地 ref | `_master_ahead_commits` `:1109-1123`（`HEAD..master` 经 `_git_ok`，取不到 / 非数字 → None）；用例 `:1719-1747` | 一致 |
| D6 不复制 reasons | `_reverify_block` docstring `:1140-1144` 显式声明；块结构仅四字段（`:1149-1154`） | 一致 |
| D7 契约落点 | 引擎 docstring「输出」段 `:94-116`（含「判定时刻快照」「不参与判定、不是豁免通道」）；双 skill 透传句 `verify-standards.md:33` / `integration-standards.md:56`（各一句、[禁止] 复述字段清单、契约指针 = `../_shared/worktree_merge_check.py` docstring「输出」段）；version bump `and-feature-qualify` 0.5.2→0.5.3、`and-feature-admit` 0.6.3→0.6.4 | 一致 |

### 实测透传留痕（本 worktree 实跑）

`judge()` 输出（本迭代树）：`reverify.expected_fingerprint = 9b1f1e6b…`、`needed_layers = {"unit": ["andops", "cli"]}`（unit needed ×声明面两单位，systest/e2e 显式 not_needed 不入块）、`machine_pointer = "101"`、`master_ahead_commits = 0`——与本 worktree 实际状态（分支绑定基数 1、落后 0、机器指针 101）一致。

### Issues by Priority

- **CRITICAL**：（无）
- **WARNING**：（无）
- **SUGGESTION**：（无）

### 新鲜守卫证据（本轮核对时实跑）

| 守卫 | 结果 |
|------|------|
| `check_skill_contracts.py` | 0 处命中（退出码 0） |
| `check_skill_copy_sync.py` | 0 处不一致（退出码 0） |
| `openspec validate --strict` | valid（退出码 0；skip_specs 零 delta 留痕） |
| 全量 `pytest skills/_shared/tests/ -q` | 312 passed（退出码 0） |

### Final Assessment

All checks passed. Ready for archive.（spec 依赖三项核对按 skill 规则记 Not applicable，非跳过失败；未验证项：无）

**可复核 CRITICAL 数：0**
