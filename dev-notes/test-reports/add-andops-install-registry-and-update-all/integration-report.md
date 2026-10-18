# 系统内测试报告 —— add-andops-install-registry-and-update-all

- **层**：系统内（本地进程级；目标环境不适用）
- **档位（profile）**：delivery
- **标准版本**：1.7
- **分支**：feature/add-andops-install-registry-and-update-all
- **命令**：`npm test` 中的 `node --test test/cli.test.mjs`（spawn 真实 CLI 进程 `cli/bin/and.js`）
- **用例数**：24
- **通过**：24
- **失败**：0
- 失败：0（门禁解析字段）
- **跳过**：0
- **覆盖率**：不适用（进程级行为断言，未测量代码覆盖率）
- **结论**：通过（本地进程级）

## 环境说明

本仓 `.opencode/andops.yaml` 声明 `env: "skip"`（规范 / 工具仓，无部署、无目标环境）。按测试计划，系统内层以**真实 CLI 进程**在临时项目 / 假源仓库 / 临时 `ANDOPS_HOME` 中执行，验证跨进程与命令接口；它不依赖部署环境，也不冒充目标环境系统内层。目标环境系统内层不适用（已声明 skip）。

## 明细

| 用例组 | 用例数 | 结果 | 覆盖 |
|--------|--------|------|------|
| init 与登记 | 5 | 5 passed | 成功部署并登记；已有 AGENTS 中断且不登记；已安装提示继续；`--no-register`；损坏登记表部署前失败；脏源仅警告 |
| 单项目 update | 9 | 9 passed | 未安装拒绝；已装未登记自动登记；保留 `registeredAt`；`--no-register`；`--dry-run` 零写入且不建 home；`--json` 缺 `--yes` 报错；blocked / strict / `--force-agents`；源解析与重钉；脏源阻止 / 放行 / 源仓库豁免；取消零写入；目标脏仅警告 |
| update --all | 6 | 6 passed | 只遍历登记项；missing / not-installed / skipped / 汇总 / strict；`--repo` 一次性覆盖不回写；`--no-register`；空登记表退出 0 且不扫描；取消零写入；单项 apply 失败隔离；多源脏检查按源隔离 |
| list | 2 | 2 passed | ok / missing / not-installed；JSON 可解析且零写入；无效源仓库警告 |
| forget | 1 | 1 passed | 移除登记不删项目；重新 update 自动登记；`--no-register` 不登记 |
| 命令面参数 | 1 | 1 passed | `update all` 报错提示 `--all`；init 拒绝批量参数 |

## 关键风险

- 本地进程级用例覆盖命令接口与文件副作用，但不等同于部署环境中的跨机、网络、权限与并发压力验证。
- Windows 路径 / 大小写 / 原子 rename 差异已由专项用例覆盖；非 Windows 平台未在本轮执行。
- 未测量代码覆盖率；高风险失败路径（登记失败、批量中途停止、致命错误 JSON）的自动化覆盖缺口已记入 `consistency-report.md` W4。
- 真实 `D:\code` 多项目迁移不在本次验证范围（按 change 边界由人工迁移步骤与 dry-run 复核承担）。

**最后更新**：2026-10-18 ｜ **版本**：1.1
