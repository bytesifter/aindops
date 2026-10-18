# 端到端测试报告：add-andops-install-registry-and-update-all

- **层**：端到端（临时目录手工 smoke，真实 CLI 进程）
- **状态**：已执行（范围限于临时环境）
- **用例数**：1 个主场景（含 7 个步骤）
- **通过**：1
- **失败**：0
- **覆盖率**：不适用（手工场景）
- **关键风险**：真实 `D:\code` 存量迁移按本 change 边界未在实现阶段执行，需合并后在 `D:\code\andops\cli` 构建并按 README 迁移步骤人工复核。

## 场景

临时根目录：`C:\Users\nixgn\Downloads\cache\Temp\opencode\andops-smoke-final`（fake 源仓库 + 两个项目 + 临时 `ANDOPS_HOME`）。

| 步骤 | 命令 | 结果 |
|------|------|------|
| 1 | `and init --repo <fake-repo> --yes`（项目 1） | 退出 0，部署并登记 |
| 2 | `and init --repo <fake-repo> --yes`（项目 2） | 退出 0，部署并登记 |
| 3 | `and update --repo <fake-repo> --yes`（项目 1） | 退出 0，内容未变 |
| 4 | `and list --json` | 退出 0，两个项目均为 `ok` |
| 5 | `and forget <项目1> --json` | 退出 0，`removed` 含项目 1，`notFound` 为空 |
| 6 | `and update --repo <fake-repo> --yes`（项目 1） | 退出 0，自动重新登记 |
| 7 | `and update --all --dry-run --json` | 退出 0，`total=2`、`unchanged=2`；登记表与两个项目文件哈希前后完全一致（零写入） |
| 8 | `and update --all --yes --json` | 退出 0，JSON 可解析，两项 `unchanged` |

## 结果

- dry-run 前后 `installs.json` 内容一致、项目文件哈希一致，确认零写入。
- 第二次 update 项目文件不变。
- 所有 JSON 输出均可解析；命令退出码符合预期。
- 未写 `D:\code` 项目，未执行 `git commit/push`，未改 `openspec-*` / `opsx-*`。
- fake 源仓库不是 git 仓库，脏检测按设计输出警告并继续，不影响结果。

**最后更新**：2026-10-18
