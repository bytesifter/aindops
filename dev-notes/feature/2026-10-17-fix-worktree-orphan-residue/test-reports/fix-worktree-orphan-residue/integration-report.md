# 分层测试报告 · 系统内（fix-worktree-orphan-residue）

- 层：系统内（目标环境）
- 运行位置：目标环境（经标准入口 `deploy/deploy.sh` 动词）
- 时间：2026-10-17
- 结果：**未执行**
- 原因：本仓 `.opencode/andops.yaml` 声明 `env: "skip"`（无部署、无环境层测试）→ **不适用（已声明 skip）**；且本仓无标准部署入口 `deploy/deploy.sh`
- 用例数：0
- 通过：0
- 失败：0
- 关键风险：无（本 change 为规范 / skill / 工具变更，无运行时产物）

> 依据 `skills/and-feature-qualify/references/verify-standards.md` §五 / §六：「已声明 skip」记「不适用」，跳过部署与环境层测试（unit 仍本地必跑），不阻断闭环。
