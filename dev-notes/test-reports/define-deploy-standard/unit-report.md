# 单元测试报告：define-deploy-standard

- **层**：单元（本地，零依赖）
- **命令**：`python -m pytest skills/_shared/tests -q`；契约自检 `check_skill_copy_sync.py` / `check_no_action_verbs.py` / `check_declaration_keys.py`
- **用例数**：41
- **通过**：41
- **失败：0**
- **覆盖率**：—（本 change 无新增可测单元；引擎既有测试未改）
- **关键风险**：无

## 明细

| 项 | 结果 |
|----|------|
| `_shared/tests` 单元测试 | 41 passed |
| 副本同步（skills/ ↔ .opencode/skills/） | 0 处不一致 |
| 共享契约动作动词扫描 | 0 处命中 |
| 声明面键校验 | 0 处缺失 |

本 change 为**规范 / skill 行为 / 文档**变更，单元层复用既有 `skills/_shared` 引擎测试与契约自检，全绿。

**最后更新**：2026-10-07
