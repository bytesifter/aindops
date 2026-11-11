# 2026.11.11 record-known-issues 迭代索引

本迭代承载「实施中发现的问题」的记录落点：在 `docs/roadmap.md` 增「已知问题（状态快照）」表，并把「发现即登记」义务落到两个收口 skill 标准。

## 目录

| 文件 | 内容 |
|---|---|
| `requirements.md` | 本迭代需求清单与判据摘要 |
| `design.md` | 技术决策摘要与关键取舍 |
| `test-plan.md` | 分层表态与通过标准 |
| `test-reports/` | 分层测试证据（迭代内） |

## 说明

- 迭代与 worktree / 分支不绑定：本迭代的 change 由下方清单声明，分支名只作执行场地。
- 证据寻址默认落在本目录 `test-reports/`（入口按分支解析）；门禁按 `code_fingerprint` 寻址证据。

**批次**：2026.11.11
**change 清单**：record-known-issues, backfill-known-issues, migrate-self-host-face-to-dsh
**内容面**：code
**分支**：feature/record-known-issues

> 注：`**分支**` 为**兼容注记**（入口迭代解析器仍按它定位 `test-reports/`），规范按「旧行读入忽略」处理，不参与迭代身份判定。
