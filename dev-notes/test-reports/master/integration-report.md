# 系统内测试报告 master

- 时间：2026-10-18 12:39:33
- 应用：andops
- 分支：master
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
- 本仓为规范 / 工具仓，无 `deploy/deploy.sh` 标准入口、无运行时产物；目标机 `101` 上亦无本项目 base clone（`~/.andops/repos/andops.git` 不存在），无目标机工作树可供验证。
- 本轮并入 3 个 feature 分支（`declare-registry-ui-surface` / `define-machine-addressing-and-transient-workspace` / `align-machine-domain-value-flow`），跨变更集成面由单元层确定性检查覆盖：`check_skill_copy_sync.py`（副本同步 0 处不一致）、`check_norms.py`（errors 0 / warnings 0）、`openspec validate --all`（16 passed / 0 failed）、`bash -n`（76 文件 0 失败）。

## 关键风险

- 无环境层验证，故“部署后跨变更集成问题”只能由单元层确定性检查与后续真机迭代覆盖；本仓既无运行时产物，风险不落在本轮。
- 单元层 3 个 shell 套件转红（同源于 `align-machine-domain-value-flow` 的机器域键注入改造），详见 `unit-report.md`「失败根因」。
