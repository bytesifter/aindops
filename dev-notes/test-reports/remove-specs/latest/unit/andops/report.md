# unit 测试证据 remove-specs / andops

- 时间：2026-10-25 14:16:21 ~ 2026-10-25 14:45:10
- 层：unit
- 应用：andops（本仓无部署域 → 整个项目视为 1 个单位，见 `./norms/AGENTS-test.md` §1.1 退化规则）
- 分支：feature/remove-specs
- 档位（profile）：delivery
- 代码指纹：a8ea21a36d485（剔除 `dev-notes/test-reports/` 后全仓已跟踪文件 sha256）
- 标准版本：verify-standards 2.0
- **本轮有效性**：环境层（部署 / 系统内 / e2e）按 `.opencode/andops.yaml` `env: "skip"` 记「不适用（已声明 skip）」，本轮仅跑 unit。

## 摘要

| 项 | 值 |
|----|----|
| 用例数 | 263 |
| 通过 | 263 |
| 失败 | 0 |
| 错误 | 0 |
| 跳过 | 0（无理由跳过 0） |
| 未执行 | 0 |
| 结论 | pass |
| 原因 | — |

## 用例数变化

- 相对上一轮（269）：-6（同口径：pytest shared 128→122、`and-article-validate` 26、shell 套件 15、CLI 100 不变）。

## 明细

| 用例 | 结果 | 备注 |
|------|------|------|
| `python -m pytest skills/_shared/tests -q` | 通过 | 122 passed / 0 failed |
| `python -m pytest skills/and-article-validate/tests -q` | 通过 | 26 passed / 0 failed |
| shell 套件 15 个（`skills/*/tests/*.test.sh`：and-env-ready 1 + and-machine-manage 14） | 15 通过 / 0 失败 | 显式 git-bash 路径执行（`D:\Program Files\Git\bin\bash.exe`，沿 2026-10-24 教训规避 WSL bash 误命中） |
| `cd cli && npm test`（`tsc` 构建 + `node --test`） | 通过 | 100 pass / 0 fail；本 worktree 首跑补装 `cli/node_modules` 后全绿 |

## 关键风险

- pytest shared 用例数 -6 与本轮 remove-specs 守卫四面化对契约用例（`test_check_skill_contracts.py`）的重构一致，全数通过、无失败，判非回归。
- CLI 套件在本 worktree 首跑因 `node_modules` 缺失报 `tsc` 不识别，属环境面（worktree 不共享 gitignore 目录），`npm install` 后复跑即绿，非代码缺陷。
