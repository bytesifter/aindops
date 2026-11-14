# 2026.11.14 add-dsh-state-reader 迭代索引

本迭代承载 DSH 状态读取面：在既有 `inventory-contract` 源链上接入 DSH 会话 / 项目 / 归档 / 闲置读取，工作树面改用 git 原生事实，并同步消费方判据与 §六 身份链补步。本迭代只做读取面，不含任何宿主写动作。

## 目录

| 文件 | 内容 |
|---|---|
| `requirements.md` | 本迭代需求清单与判据摘要 |
| `design.md` | 技术决策摘要与关键取舍 |
| `test-plan.md` | 分层表态与通过标准 |
| `test-reports/` | 分层测试证据（迭代内） |

## 说明

- 迭代与 worktree / 分支不绑定：本迭代的 change 由下方清单声明，分支名只作执行场地。
- 证据寻址默认落在本目录 `test-reports/`；入口未命中时回落根 `dev-notes/test-reports/<feat_dir>/`。
- DSH 源读取为只读；会话删除等写动作按能力登记表记 `N/A（dsh 不支持 会话删除）`，引导人工。

**批次**：2026.11.14
**change 清单**：add-dsh-state-reader
**内容面**：code
**分支**：feature/add-dsh-state-reader

> 注：`**分支**` 为**兼容注记**（入口迭代解析器仍按它定位 `test-reports/`），规范按「旧行读入忽略」处理，不参与迭代身份判定。
