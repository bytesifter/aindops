# 2026.11.11 close-async-evidence 迭代索引

本迭代承载异步测试证据链闭合：`collect` 收证即派生、`wait` 暴露 runner 事实、e2e 缺省环境解析，以及同步判定去聚合污染。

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

**批次**：2026.11.11
**change 清单**：close-async-evidence
**内容面**：code
**分支**：feature/close-async-evidence

> 注：`**分支**` 为**兼容注记**（入口迭代解析器仍按它定位 `test-reports/`），规范按「旧行读入忽略」处理，不参与迭代身份判定。
