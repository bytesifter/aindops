# 系统内测试报告 master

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

- `.opencode/andops.yaml` 声明 `env: "skip"` → 本项目无环境层：不部署、不跑系统内测试（见 `references/integration-standards.md` §九、`./norms/AGENTS-deploy.md`）。
- 本仓为规范 / 工具仓，无 `deploy/deploy.sh` 标准入口、无运行时产物；目标机 `101` 上无本项目 base clone（`~/.andops/repos/andops.git` 不存在），无目标机工作树可供验证。
- 本轮并入 2 个 feature 分支（`align-machine-image-reclaim-guard` / `extend-machine-observability-and-cpu-cap`），跨变更集成面由单元层确定性检查覆盖：`check_skill_copy_sync.py`（副本同步 0 处不一致）、`check_skill_self_ref.py`（0 处命中）、`check_norms.py`（errors 0 / warnings 0）、`openspec validate --all`（17 passed / 0 failed）、`bash -n`（82 文件 0 失败）。

## 关键风险

- 无环境层验证，故「部署后跨变更集成问题」只能由单元层确定性检查与后续真机迭代覆盖；本仓既无运行时产物，风险不落在本轮。
- 本轮合并的机器面改造（算力上限写入 systemd `CPUQuota`、containerd / registry 指标端点仅回环、registry UI 四闭合归属独立能力单元）在真机上的行为**未获系统内证据**，仅由离线套件覆盖（`cpu-quota-default` / `observe-consistency` / `registry-ui-surface`）。
- 单元层 3 个 shell 套件红（既有，非本轮引入），详见 `unit-report.md`「失败根因」。
