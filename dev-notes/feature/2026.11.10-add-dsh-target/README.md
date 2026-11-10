# 2026.11.10 add-dsh-target 迭代索引

本迭代承载 AndOps 的 DSH 宿主适配：装配面（`add-dsh-target`）、迭代声明制（`iteration-as-declared-unit`），以及尚未开工的状态读取面（`add-dsh-state-reader`，仅登记）。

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

**批次**：2026.11.10
**change 清单**：add-dsh-target, iteration-as-declared-unit, add-dsh-state-reader, closeout-chain-gaps
**内容面**：code
**分支**：feature/add-dsh-target

> 注：`**分支**` 为**兼容注记**（入口迭代解析器仍按它定位 `test-reports/`），规范按「旧行读入忽略」处理，不参与迭代身份判定。
