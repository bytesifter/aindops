# unit 层测试证据 recast-worktree-audit-into-inflight-discovery / cli

- 时间：2026-11-07T12:45:58+08:00
- 层：unit
- 被测单位：cli
- 分支：master
- 档位（profile）：delivery
- 代码指纹：`99d786a3`
- 执行载体：shared-runner
- 标准版本：verify-standards.md（feature 侧随包标准，指纹时点 2026-11-07）

## 摘要

| 项 | 值 |
|----|----|
| 用例数 | 100 |
| 通过 | 100 |
| 失败 | 0 |
| 错误 | 0 |
| 跳过 | 0（无理由跳过 0） |
| 未执行 | 0 |
| 结论 | pass |

## 用例数变化

- 相对同一「层 × 被测单位」上一份证据（pin-host-baseline-and-gate-provision 2026-11-07，unit 100）：持平。本 change 未触碰 `cli/` 源码，本轮为回归锁（`npm run test` = `tsc -p tsconfig.json` 构建通过 + `node --test` 6 个测试文件 100 用例全绿）。

## 明细

| 测试文件 | 结果 |
|----------|------|
| `test/args.test.mjs` | 通过 |
| `test/agents.test.mjs` | 通过 |
| `test/installs.test.mjs` | 通过 |
| `test/paths.test.mjs` | 通过 |
| `test/opencode.test.mjs` | 通过 |
| `test/cli.test.mjs` | 通过 |

（node --test 逐用例输出与 pin-host 轮同构：args 解析 / AGENTS 门禁 / 安装登记 / 路径语义 / opencode 面 / CLI 端到端，合计 100 断言全过；构建步骤 tsc 零错误。）

## 关键风险

- 无
