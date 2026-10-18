# 端到端测试报告 master

- 时间：2026-10-18 13:12:43
- 应用：andops
- 分支：master
- 提交：`85c979a`
- 档位（profile）：smoke
- 标准版本：1.9（skill 内部 `references/integration-standards.md`）

## 摘要

- 用例数：0
- 通过：0
- 失败：0
- 覆盖率：未测量
- 结论：未执行（不适用：已声明 `env: skip`）

## 说明

- `.opencode/andops.yaml` 声明 `env: "skip"` → 无环境层：不部署、不跑端到端（见 `references/integration-standards.md` §九）。
- 无 `deploy/deploy.sh` 标准入口 → 供给 / 预热 / `build` / `up` 均无对象（[禁止] 臆断预热方式）；目标机 `101` 无本项目 base clone，无目标机工作树。
- 端到端层面的替代证据：`openspec validate --all`（17 passed / 0 failed）+ 合并门禁 / 归档的确定性判定结果，见集成收口报告。

## 关键风险

- 真机端到端未执行；本仓无运行时产物，首次具备环境层时需按入口契约重新验证并补齐 `env: auto` 声明。
- 因无环境层，本轮并入的算力容量策略（`CPUQuota`）与消费者级观测端点在真机上的实际效果未获端到端证据，只有离线守卫与单元层证据。
