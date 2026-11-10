# 分层测试报告 · 端到端（fix-worktree-orphan-residue）

- 层：端到端（目标环境，按需）
- 运行位置：目标环境（经标准入口动词）
- 时间：2026-10-17
- 结果：**未执行**
- 原因：`.opencode/andops.yaml` 声明 `env: "skip"`（无环境层）→ **不适用（已声明 skip）**；无端到端对象
- 用例数：0
- 通过：0
- 失败：0
- 关键风险：无

> 同上，依据 `verify-standards.md` §五 / §六，「已声明 skip」不阻断闭环。
