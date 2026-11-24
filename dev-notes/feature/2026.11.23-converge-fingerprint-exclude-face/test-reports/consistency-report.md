# change↔代码一致性核对报告：converge-fingerprint-exclude-face

- **核对对象**：`openspec/changes/converge-fingerprint-exclude-face/`（proposal / design / tasks；skip_specs=true，spec 依赖面按声明豁免）
- **核对口径**：宿主能力 `openspec-verify-change` 语义（Completeness / Correctness / Coherence 三维）；只读
- **判定档位**：`delivery`
- **核对范围**：`master...HEAD` diff（71840e61..f5fccd6b，含 merge master）

## 结论

**可复核 CRITICAL 数：0**

| 维度 | 状态 |
|------|------|
| Completeness | 6/6 tasks complete（apply instructions 聚合面） |
| Correctness | Not applicable（skip_specs=true，无 delta spec 需求面——声明豁免，非未验证） |
| Coherence | Design Adherence 5/5 决策遵循；Code Pattern Consistency 无偏差 |

## 分组 finding

### CRITICAL

无。

### WARNING

无。

### SUGGESTION

无。

## Design Adherence 对照明细

| 决策 | 实现证据 | 结论 |
|------|----------|------|
| D1 排除段四增量 | `skills/_shared/worktree_merge_check.py` `_FINGERPRINT_EXCLUDES_FALLBACK` 九段含 `tasks.md` / `lifecycle.json` / `issues.md` / `backlog.md` | 遵循 |
| D2 默认值单源 + 读取 + 兜底 + parity | `load_fingerprint_excludes(root)`（模块根与被测目录两路）+ `FINGERPRINT_EXCLUDES = load(...) or fallback` + `test_fingerprint_excludes_parity_with_defaults` | 遵循 |
| D3 规范 §3.2 三句式改写 | `norms/AGENTS-test.md` 代码指纹条：指针 + 语义判据 + 三件套保持计入；「`docs/` 保持计入」已删除；页脚 2.15 | 遵循 |
| D4 存量证据不迁移 | 全 diff 无证据改写代码；scheme 三态如实判定（judge-gate.json 缺失态带指纹寻址） | 遵循 |
| D5 三件套保持计入 | defaults 九段不含 `requirements.md` / `design.md` / `test-plan.md`；既有用例 `test_code_fingerprint_ignores_governance_but_not_triad` 仍绿 | 遵循 |

## 实施发现 + 去向

1. **判定器迭代反查滞后于声明制**：`resolve_iteration` 仍以页脚 `**分支**` 行为确认依据（`AGENTS-docs.md` §1.8 已删除该行、声明制口径），新格式迭代反查 mismatch → `judge` 的 `iteration` 变量空 → 计划/证据寻址退化（本轮以 `--iteration` 显式传参绕开，判定面已验证正确）。证据：`worktree_merge_check.py:704-757`（`matched` 过滤依赖 `read_iter_footer` 的 ref 行）；本轮 `judge-smoke.json` notes「迭代未按分支解析（mismatch）」。**去向**：暂缓（下一轮修订判定器迭代身份链时；与 F-02「入口迭代入参」同域，登记归 master 侧 `and-workitem-register`）。
2. **C 表 checker 对历史冻结快照报红**：`check_lifecycle_object_list.py` 递归扫全部 `lifecycle.json`，`2026.11.22-docs-restructure`（纯文档迭代）17 处命中（lifetime=`durable` 与 A 表 `source=ephemeral` 不一致、`next_action: "-"` 自由值）——归档冻结快照 [禁止] 回改（契约 §4.3），本轮自身 C 表 0 命中。证据：checker 输出全文。**去向**：暂缓（下一轮 `check_lifecycle_object_list` 增加「归档冻结豁免 / 仅校活跃实例」判据时；登记归 master 侧）。
