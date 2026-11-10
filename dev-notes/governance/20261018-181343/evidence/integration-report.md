# 系统内测试报告 master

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

- `.opencode/andops.yaml` 声明 `env: "skip"` → 本项目无环境层：不部署、不跑系统内测试（见 `integration-standards.md` §九、`./norms/AGENTS-deploy.md` §七）。
- 本仓为规范 / 工具仓：无 `deploy/deploy.sh` 标准入口，供给 / 预热（`warm`）/ `build` / `up` 均无对象（[禁止] 臆断预热方式）。
- 目标机取机器层 `.opencode/machines/active` = `101`；本次 ssh 探测 101 返回 exit 2（不可达），且本仓无本项目 base clone / 目标机工作树 → 目标机侧无回收或验证对象。
- 系统内层的替代证据：本地进程级 CLI 用例 24（`cli/test/cli.test.mjs`，含在 `npm test` 的 74 用例内）+ 15 个 shell 套件全部 rc=0，见 `unit-report.md`。

## 未覆盖

- 目标环境上的入口就绪读面（`check --json`）与部署链路：本仓无环境层，由启用 `deploy/` 的下游项目自身验证。

**最后更新**：2026-10-18 ｜ **版本**：1.0
