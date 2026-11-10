# 系统内测试报告 define-deploy-domain-coordinates

- 时间：2026-10-18
- 应用：andops
- 分支：feature/define-deploy-domain-coordinates（提交 be588ea）
- 档位（profile）：delivery
- 标准版本：1.7
- 对象：目标测试环境上的入口 `check` / `smoke` 行为

## 摘要

- 用例数：0
- 通过：0
- 失败：0
- 覆盖率：未测量
- 结论：未执行（不适用，已声明 `env: skip`）

## 判定依据

`.opencode/andops.yaml` 声明 `env: "skip"`，本仓为规范 / 工具仓，无 `deploy/`、无标准入口 `deploy/deploy.sh`、无运行时产物。按 `references/verify-standards.md` §五与 §七：

- 环境层「已声明 skip」→ 记「不适用（已声明）」，不部署、不跑环境层测试；unit 照跑。
- 本报告据此记「未执行」，不构成目标塌。

## 未覆盖

- 目标机上 `check --json` 的真实 JSON 形态（凭据 reason / 镜像就绪 / host）由下游启用外部入口的项目在其自身 change 中验证。
- 机器侧泛解析供给的端到端解析结果属基础设施结果，按 `./norms/AGENTS-deploy.md` §4.1 仅作 advisory，不在验收范围。

**最后更新**：2026-10-18 ｜ **版本**：1.0
