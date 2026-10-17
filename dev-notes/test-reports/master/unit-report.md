# 单元测试报告 master

- 时间：2026-10-17 14:05:03
- 应用：3381949a6a784e6d7ad92b28025c45963eec03d0
- 分支：master
- 档位（profile）：delivery
- 标准版本：1.8（skill 内部 `references/integration-standards.md`）

## 摘要

- 用例数：90（pytest 83 + 确定性检查 7）
- 通过：89
- 失败：1
- 覆盖率：未统计（项目未接入覆盖率工具，不计失败）
- 结论：fail（1 项确定性检查失败：`check_skill_copy_sync.py` 6 处不一致；**非本轮合并引入**，见「关键风险」）

## 明细

| 用例 | 结果 | 备注 |
|------|------|------|
| `python -m pytest skills/_shared/tests -q` | pass | 57 passed（退出码 0） |
| `python -m pytest skills/and-article-validate/tests -q` | pass | 26 passed（退出码 0） |
| `check_base_definition.py` | pass | [4.5] 基础定义不变量：0 处违规 |
| `check_declaration_keys.py` | pass | [4.3] 声明面键校验：0 处缺失 |
| `check_norms.py .` | pass | errors 0 / warnings 0 |
| `check_no_action_verbs.py` | pass | [4.1] 共享契约动作动词：0 处命中 |
| `check_no_loose_defaults.py` | pass | [4.2] 默认常量散落：0 处命中（扫 34 文件） |
| `check_skill_copy_sync.py` | fail | [4.4] 副本同步：6 处不一致（逐项见下） |
| `openspec validate --all` | pass | 18 passed / 0 failed（另含 2 条 INFO 预告归档拒绝、2 条 WARNING 占位 Purpose） |
| `cli: node node_modules/typescript/bin/tsc --noEmit -p tsconfig.json` | pass | 退出码 0 |
| `bash -n`（`skills/` + `.opencode/skills/` shell 脚本 58 个，Git Bash） | pass | 全部退出码 0 |

`check_skill_copy_sync.py` 报的 6 处不一致（`skills/` ↔ `.opencode/skills/`）：

- `_shared/worktree_branch_changes.py`
- `_shared/worktree_merge_check.py`
- `_shared/tests/test_worktree_branch_changes.py`
- `_shared/tests/test_worktree_merge_check.py`
- `and-feature-qualify/SKILL.md`
- `and-feature-qualify/references/verify-standards.md`

## 关键风险

- **[中] 运行期副本漂移（非本轮引入）**：`.opencode/skills/**` 与 `skills/**` 在上述 6 个文件不一致，由本轮并入的 `fix-qualify-completeness-gate-determinacy` 分支引入——该 change 的 `unit-report.md` 已留痕声明「副本同步归 `and update` / `and-readiness`，不在本 change 范围」。后果：运行期加载的是旧契约（该 change 的三态前置门禁在运行期不生效）。修复建议：由后续迭代跑 `and update --repo . --yes` 重新同步副本（归新的 change，不属本次收口）。
- **[中] 改名 ↔ 待归档 change 的能力 ID 失联**：并入 `align-skill-naming`（重命名 8 个 skill 及其 spec 能力 ID）后，仍留在 `openspec/changes/` 的 change 其 spec delta 能力 ID 为旧名（`and-qualify` / `and-machine`），致 `openspec archive` 拒绝或落到旧 ID 下新建 spec；详见集成收口报告「异常」。
- **[低] 旧能力 ID spec 占位 Purpose**：`openspec validate --all` 对归档新建的 `and-qualify` / `and-readiness` 旧 ID spec 报 Purpose 占位 WARNING（同一改名联动的副产物）。

**说明**：master 集成验证的单元层（`.opencode/andops.yaml` 声明 `env: skip` 仅跳过环境层，unit 仍跑）证据。
