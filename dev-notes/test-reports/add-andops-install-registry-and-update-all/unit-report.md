# 单元测试报告 —— add-andops-install-registry-and-update-all

- **层**：单元（本地，零依赖）
- **档位（profile）**：delivery
- **标准版本**：1.7
- **分支**：feature/add-andops-install-registry-and-update-all
- **命令**：`npm test`（先 `npm run build`，再 `node --test test/args.test.mjs test/agents.test.mjs test/installs.test.mjs test/opencode.test.mjs test/cli.test.mjs`）
- **用例数**：50
- **通过**：50
- **失败**：0
- 失败：0（门禁解析字段）
- **跳过**：0
- **覆盖率**：未测量（未配置覆盖率工具）
- **结论**：通过

## 明细

| 文件 | 用例数 | 结果 | 覆盖 |
|------|--------|------|------|
| `cli/test/args.test.mjs` | 13 | 13 passed | `update all` 提示、init 拒绝批量/dry-run/json/force-agents、`--skip-worktrees` 依赖 `--all`、list/forget 拒绝 `--no-register`、未知参数/命令、合法组合、`--` 位置参数、缺值、布尔 `=`、多余 positional、help/version、`-y` |
| `cli/test/agents.test.mjs` | 11 | 11 passed | BOM/CRLF/尾随空白/尾空行等价；legacy 结构；模板渲染；create/noop/refresh/blocked/无哈希/legacy/force/skip |
| `cli/test/installs.test.mjs` | 15 | 15 passed | 缺失=空、空登记、非法 JSON、非法版本/条目、upsert 保留 `registeredAt`、touch、remove、remove 未匹配不建文件、重复项去重、路径规范化、`ANDOPS_HOME`、并发 upsert、stale lock、原子写失败无半文件、预检、`findInstall` |
| `cli/test/opencode.test.mjs` | 11 | 11 passed | `isInstalled` 判据、linked worktree、init 写入与哈希、plan 只读、apply 刷新、blocked 保留旧哈希、partial、plan 后用户改 AGENTS 降级、prune 边界、声明面/机器面、源仓库 skip |

## 系统内层（本地进程级）

`cli/test/cli.test.mjs` 的 24 个用例通过真实 CLI 进程（`cli/bin/and.js`）在临时项目 / 假源仓库 / 临时 `ANDOPS_HOME` 中执行完整流程，作为**本地系统内层**证据记录在 `integration-report.md`；本报告只统计单元层 50 个用例。

| 用例数 | 通过 | 失败 | 跳过 |
|--------|------|------|------|
| 24 | 24 | 0 | 0 |

`npm test` 合计：**74 个用例，74 通过，0 失败，0 跳过**（Node.js 24.21.0，退出码 0；单元 50 + 系统内 24）。

## 验证命令与结果

- `npm run build`：通过（`tsc -p tsconfig.json`）。
- `npm test`：74/74 通过，0 失败、0 跳过。
- `openspec validate add-andops-install-registry-and-update-all --strict`：通过（change 有效）。

## 关键风险

- Windows 短路径（8.3）与 `realpath` 长路径差异已由 `findInstall` 内的二次规范化覆盖。
- git 不可用时脏检测按设计降级为警告，非本层断言；相关 CLI 用例在非 git 临时仓库下走「警告并继续」。
- 未测量覆盖率，不能据此判断分支覆盖充分性；高风险路径（登记表并发/损坏、AGENTS blocked、批量失败隔离）已有专项用例。
- 目标环境系统内层与 e2e 层按 `env: "skip"` 记「不适用（已声明）」，见 `integration-report.md` / `e2e-report.md`。

**最后更新**：2026-10-18 ｜ **版本**：1.1
