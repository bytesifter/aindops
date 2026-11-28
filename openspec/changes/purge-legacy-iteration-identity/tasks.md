# Tasks

## 1. 规范正文（`AGENTS-docs.md`）

- [x] 1.1 `norms/core/AGENTS-docs.md:130` 删除「（worktree = 分支 = feature）」括注，保留「一个迭代一个目录」与批次前缀语义，身份口径改为指向 §1.8（只留指针、不复述）；验证：`python skills/_shared/tests/check_norms.py .` rc=0，且该行与 `:144` 对读无相反表述
- [x] 1.2 复核该文件内不再存在两种身份口径；验证：全文检索「worktree = 分支」零命中，且 §1.8 声明制条款仍在

## 2. 默认值面（`layout.dev_notes`）

- [x] 2.1 `norms/agents-defaults.yaml:141` 删除注释中的恒等式（保留「前缀是受理日批次，不是发布版本」）；验证：检索「worktree = 分支」在该文件零命中，`check_declaration_keys.py` rc=0
- [x] 2.2 `norms/agents-defaults.yaml:142` 页脚说明改为「`**批次**` / `**change 清单**`（声明制，见 `AGENTS-docs.md` §1.8）」并删除「`**分支**` 全 ref」；验证：该行零命中「`**分支**` 全 ref」，`check_norms.py` rc=0

## 3. 项目 context 面

- [x] 3.1 `openspec/config.yaml:12` 的 dev-notes 行删除「（worktree = 分支 = feature）」；验证：`openspec list --json` 正常，且该行检索零命中该恒等式
- [x] 3.2 复核 context 行其余信息（目录、三件套、历史迭代目录、台账、权威指针）未被误删；验证：与改动前逐项对读并在 `test-reports/consistency-report.md` 记「保留项清单」

## 4. 集成复核

- [x] 4.1 `norms/` 与 `openspec/` 两个面检索「worktree = 分支」零命中；`dev-notes/` 存量按 `AGENTS-docs.md:144` 不回改，记存量命中数作为已知事实；验证：两命令各零命中，存量计数写入 `test-reports/consistency-report.md`
- [x] 4.2 `norms/core/AGENTS-test.md` 复核结论留痕（台账记「:102 存疑」实为已清）；验证：该文件检索「worktree = 分支」零命中，结论写入同一报告
- [x] 4.3 `check_norms.py` 与 `check_declaration_keys.py` 全绿；验证：两命令均 rc=0

## Workflow follow-up

- 归档阶段由 `and-feature-admit` 关闭台账 F-153，并在报告中记明 F-10 / F-02 为同域关联但不在本 change 范围。
## 5. 引擎侧声明制放行（实施期新增）

- [x] 5.1 skills/_shared/worktree_merge_check.py 的 esolve_iteration 在唯一候选且页脚无 ` **分支** ` 时按 **change 清单** 声明放行，两者皆无仍 mismatch；验证：真实树 esolve_iteration(., feature/align-declaration-surface) 返回 ok（reason 含「声明制形态」）
- [x] 5.2 补两条回归用例（声明制放行 / 两者皆无 → mismatch）；验证：pytest test_worktree_merge_check.py -k resolve_iteration 全通过（8 passed）
