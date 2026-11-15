# 迭代测试计划：add-requirement-harvest

- 分支：feature/w6-requirement-harvest
- 批次：2026.11.15

## 覆盖取舍

- 覆盖 R-1..R-5：新 skill / 五轮方法 / 报告 / mode-matrix / D-06。
- 本轮无代码、无运行时行为、无入口部署路径变更；可判定面是 **静态检查 + 五轮样例**：
  - `check_skill_contracts.py`：17 skill 的 mode 表 / 类型标签；
  - `check_docs.py`：mode-matrix 行与 docs 链接；
  - `check_norms.py` / `check_contracts.py`：规范 / 契约；
  - 五轮样例：用样例 docs / 台账产出 D/F 候选且不改源文件。
- unit / systest / e2e：无对象，显式 `not_needed`。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: not_needed
    reason: "W6 不新增代码；checker 是 W7 已有执行面，W6 只运行"
  - layer: systest
    stance: not_needed
    reason: "无部署 / 入口 / 运行时对象变化"
  - layer: e2e
    stance: not_needed
    reason: "无目标环境路径变化"
```

## 通过标准

- R-1：`check_skill_contracts.py` 对 17 skill rc=0；`harvest` mode 表含 capability / 知识 / `observe→assess` / 无门 / report。
- R-2：`harvest-standards.md` 含五轮与「推荐方法 / 可调整」句；样例报告含 D/F 候选 + 覆盖矩阵。
- R-3：报告路径存在；`git diff -- dev-notes/issues.md dev-notes/backlog.md` 为空。
- R-4：`docs/reference/mode-matrix.md` 含 harvest 行；`check_docs.py` rc=0；`git diff -- norms/AGENTS-skill.md` 为空。
- R-5：W6 proposal/design 含 D-06 与三选项；未拆 skill；`git diff -- dev-notes/backlog.md` 为空。
- 静态：`check_norms.py` / `check_contracts.py` rc=0；无新增失败。
- 五轮样例：报告留痕在 `test-reports/`，`git status` 只含迭代 / skill / docs / change 文件。

**最后更新**：2026-11-15
**版本**：1.0
