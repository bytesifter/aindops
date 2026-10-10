# 单元测试报告 — relocate-machine-boundary-authority

- 层级：单元（unit）
- 执行位置：本地（零依赖）
- 时间：2026-10-10

## 结果
- 命令：`python -m pytest skills/_shared/tests -q` + 契约自检 `check_*.py`
- 用例数：43；通过：43；失败：0；覆盖率：不适用（规范 / skill 仓，跑契约自检）
- 契约自检：base_definition / declaration_keys / norms / no_action_verbs / no_loose_defaults / skill_copy_sync 全 0 违规
- overall：**通过**

## 关键风险
- 无阻塞项。