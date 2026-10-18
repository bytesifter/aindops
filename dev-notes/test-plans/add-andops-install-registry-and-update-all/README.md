# 测试计划 —— add-andops-install-registry-and-update-all

> 对象：`@andops/cli` 的用户级安装登记表（`~/.andops/installs.json` / `ANDOPS_HOME`）与命令面扩展——`and init` 登记、`and update`（单项目 plan/apply + 自动登记 + 来源解析 + 脏源防护 + AGENTS 归属）、`and update --all`（一次确认、失败隔离、汇总）、`and list`、`and forget`。
> 环境：Windows 11 / Node.js 24.21.0 / npm 11.19.0 / git 可用。测试均在临时目录与临时 `ANDOPS_HOME` 内执行，不触碰真实用户目录与 `D:\code` 项目。
> 目的：证明命令面、登记表、AGENTS 状态机与批量执行在**重复更新**场景下可预测、可恢复，且写入边界可控（不 commit / 不 push / 不越界清理）。

## 分层

| 层 | 覆盖 | 手段 |
|----|------|------|
| 单元 | 参数矩阵与 flag 适用性；AGENTS 规范化 / SHA-256 / legacy 判定 / 分类；登记表 schema、损坏、去重、路径规范化、upsert/touch/remove、并发锁、stale lock、原子写、预检；plan 只读性、apply 动作、blocked/partial、prune、`isInstalled`、worktree 检测 | `cli/test/args.test.mjs`、`agents.test.mjs`、`installs.test.mjs`、`opencode.test.mjs`；命令 `npm test` |
| 系统内（本地进程级） | 真实 CLI 进程（`bin/and.js`）在临时项目 / fake 源仓库 / 临时 home 中的完整流程：init、update、`--dry-run`、`--json`、`--strict`、`--no-register`、`--all`、list、forget、取消零写入、单项失败隔离 | `cli/test/cli.test.mjs`（spawn + 目录树快照 + 登记表快照）；本仓 `env: "skip"`，目标环境系统内层不适用 |
| 端到端（本地手工 smoke） | `init → update → list → forget → 重新 update → update --all --dry-run → update --all --yes`，核对 dry-run 零写入、第二次 update 文件不变、JSON 可解析 | 临时目录手工执行；目标环境 e2e 不适用；真实 `D:\code` 迁移按本 change 边界**不在本次执行**（见任务 9.3） |

## 判定

- 单元层与系统内层（本地进程级）：`npm test` 构建通过、74/74 通过（单元 50 + 系统内 24）、失败=0、无跳过。
- 端到端层（本地手工 smoke）：完整旅程退出码符合预期，dry-run 前后项目树与登记表哈希一致，JSON 输出可解析。
- 目标环境系统内 / 端到端：按 `.opencode/andops.yaml` 的 `env: "skip"` 记「不适用（已声明）」；本地层证据不冒充目标环境层。
- 边界：测试过程不写 `D:\code` 项目、不执行 `git commit/push`、不改 `openspec-*` / `opsx-*`。
- 自动化层与本地 smoke 失败=0；目标环境层不适用，不阻塞本 change 的 CLI 行为交付。

## 覆盖取舍

- 按「验证成本 × 风险」：登记表并发/损坏、AGENTS blocked、批量失败隔离为高风险，均设自动化用例；真实 `D:\code` 迁移风险由人工步骤与 dry-run 复核承担，不纳入自动测试。
- 交互确认仅覆盖取消路径（stdin `n`）；真实 TTY 提示文案不在自动化范围。
- 未配置覆盖率工具，覆盖率记「未测量」。
- git 相关用例在非 git 临时仓库下按实现预期走「警告并继续」，报告中说明。
- 目标环境系统内 / e2e 按 `.opencode/andops.yaml` 的 `env: "skip"` 记「不适用（已声明）」；`cli.test.mjs` 的 24 个进程级用例作为本地补充，不冒充环境层证据。

**最后更新**：2026-10-18 ｜ **版本**：1.0
