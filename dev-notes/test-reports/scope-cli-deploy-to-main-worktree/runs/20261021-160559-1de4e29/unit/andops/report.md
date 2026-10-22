# 单元测试证据 scope-cli-deploy-to-main-worktree / andops

- 时间：2026-10-21 16:05:59 ~ 2026-10-21 16:14:08
- 层：unit
- 应用：andops（本仓无部署域 → 整个项目视为 1 个单位，见 `./norms/AGENTS-test.md` §1.1 退化规则）
- 分支：feature/scope-cli-deploy-to-main-worktree
- 档位（profile）：delivery
- 代码指纹：1de4e290041e
- 标准版本：verify-standards 1.9 / AGENTS-test 2.1

## 摘要

| 项 | 值 |
|----|----|
| 用例数 | 248 |
| 通过 | 248 |
| 失败 | 0 |
| 错误 | 0 |
| 跳过 | 0（无理由跳过 0） |
| 未执行 | 0 |
| 结论 | pass |
| 原因 | — |

## 用例数变化

- 相对 master 基线（242）：+6。新增 CLI 用例覆盖：`init` / `update` 在 linked worktree 内拒绝且零写入、`--all` 默认跳过、`--include-worktrees` 纳入、dry-run 零写入与候选报告、迁移幂等、`--skip-worktrees` 退役报错。

## 明细

| 用例 | 结果 | 备注 |
|------|------|------|
| pytest: skills/_shared/tests | 通过 | 107 用例 |
| pytest: skills/and-article-validate/tests | 通过 | 26 用例 |
| cli: npm test（tsc + node --test） | 通过 | 100 用例 |
| shell: and-env-ready/read-face-contract | 通过 | 1 套件（20 断言） |
| shell: and-machine-manage/addressing | 通过 | 1 套件（41 断言） |
| shell: and-machine-manage/cpu-quota-default | 通过 | 1 套件 |
| shell: and-machine-manage/floor | 通过 | 1 套件（53 断言） |
| shell: and-machine-manage/image-name-align | 通过 | 1 套件 |
| shell: and-machine-manage/invariants | 通过 | 1 套件（11 断言） |
| shell: and-machine-manage/machine-env-prefix | 通过 | 1 套件（43 断言） |
| shell: and-machine-manage/observe-consistency | 通过 | 1 套件（6 断言） |
| shell: and-machine-manage/observe-readonly | 通过 | 1 套件（目标机 101 可达） |
| shell: and-machine-manage/owner-coverage | 通过 | 1 套件（26 断言） |
| shell: and-machine-manage/prepare-configure-contract | 通过 | 1 套件 |
| shell: and-machine-manage/provision-dag | 通过 | 1 套件 |
| shell: and-machine-manage/registry-ui-surface | 通过 | 1 套件 |
| shell: and-machine-manage/storage-class | 通过 | 1 套件（10 断言） |
| shell: and-machine-manage/version-defaults | 通过 | 1 套件（49 断言） |

## 关键风险

- 机器域 shell 套件依赖声明面 env（`norms/agents-defaults.yaml` 的 machine 段 + `.opencode/machines/101.env`）；本轮已注入，未注入时会因缺 `DNS_SERVERS` / `LOCAL_PATH_DIR` / `REGISTRY_DATA_DIR` / `CONTAINERD_ENDPOINT` / `STORAGE_CLASS` 硬失败（非回归）。
- `read-face-contract` 与 `observe-readonly` 依赖本机到目标机 101 的网络与 SSH；本轮两次均通过，仍是环境敏感项。
- 静态检查（`tsc`、`check_norms.py`、`openspec validate`）不计入本证据计数，结论另记于本 change 的收口记录。
