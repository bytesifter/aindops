# 系统内测试报告：add-andops-install-registry-and-update-all

- **层**：系统内（临时项目 + fake 源仓库 + 临时 `ANDOPS_HOME`，真实 CLI 进程）
- **命令**：`npm test` 中的 `cli/test/cli.test.mjs`
- **用例数**：24
- **通过**：24
- **失败**：0
- **跳过**：0
- **覆盖率**：未测量（未配置覆盖率工具）
- **关键风险**：真实 TTY 交互未覆盖（仅用 stdin 覆盖取消路径）；登记表写入失败导致批量停止的场景由原子写单元测试与代码路径保证，未做进程级故障注入。

## 明细

| 用例 | 结果 |
|------|------|
| init 成功部署并登记 | passed |
| init 遇已有 AGENTS 中断且不登记 | passed |
| init 对已安装项目提示并继续；`--no-register` 不登记 | passed |
| init 遇损坏登记表在部署前失败 | passed |
| update 未安装报错；已装未登记自动登记；已登记保留 `registeredAt` | passed |
| update `--no-register` 不写登记表 | passed |
| update `--dry-run` 零写入且不创建 `ANDOPS_HOME`；JSON 可解析 | passed |
| update `--json` 非 dry-run 缺 `--yes` 报错；有 `--yes` 输出单一 JSON | passed |
| blocked AGENTS：非 strict 0 / strict 1 | passed |
| 来源解析：`--repo` / env / 登记项优先级与重钉 | passed |
| 脏源阻止与 `--allow-dirty-source` | passed |
| `--all` 状态：updated / unchanged / missing / not-installed / skipped | passed |
| `--all --repo` 一次性覆盖不回写；`--no-register` 零写入 | passed |
| 空登记表 `--all` 退出 0 | passed |
| `and list` / `list --json` 状态与 JSON | passed |
| `and forget` 多项、未知路径 no-op、项目文件保留 | passed |
| `and forget` 后 update 自动重新登记；`--no-register` 不登记 | passed |
| 单项目 update 取消后零写入 | passed |
| `update --all` 取消后零写入 | passed |
| `update --all` 单项 apply 失败隔离，其他项继续 | passed |
| init 对脏源仅警告并继续 | passed |
| `update --all` 多源脏检查按源隔离 | passed |
| 目标项目脏仅警告，不阻止 update | passed |
| list 对无效源仓库给出警告 | passed |

## 结果

`npm test` 共 74 个用例全部通过；本层 24 个用例失败 0、跳过 0。批量取消与单项失败隔离均验证为零写入 / 后续继续。

**最后更新**：2026-10-18
