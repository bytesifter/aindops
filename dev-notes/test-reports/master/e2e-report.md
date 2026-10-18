# 端到端测试报告 master

- 时间：2026-10-18 18:13:43
- 应用：andops
- 分支：master
- 提交：`cf1bb8d`
- 档位（profile）：delivery
- 标准版本：1.9（skill 内部 `references/integration-standards.md`）

## 摘要

- 用例数：0
- 通过：0
- 失败：0
- 覆盖率：未测量
- 结论：未执行（不适用：已声明 `env: "skip"`）

## 说明

- `.opencode/andops.yaml` 声明 `env: "skip"` → 无环境层：不部署、不跑端到端（见 `integration-standards.md` §九）。
- 无 `deploy/deploy.sh` 标准入口 → 供给 / `build` / `up` / `smoke` 无对象；目标机 101 不可达（ssh exit 2）且无本项目 base clone，无目标机工作树。
- 端到端层面的替代证据：`openspec validate --all --strict`（14 passed / 2 既有 strict 警告）、门禁与归档的确定性判定结果，见 `dev-notes/governance/20261018-181343.md`。

## 关键风险

- 环境层不适用（已声明），跨机 / 网络 / 权限类端到端问题不在本轮取证范围。
- 目标机 101 本次 ssh 不可达（exit 2），不作为本轮结论依据。

**最后更新**：2026-10-18 ｜ **版本**：1.0
