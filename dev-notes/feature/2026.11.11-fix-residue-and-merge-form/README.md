# 2026.11.11 fix-residue-and-merge-form 迭代索引

本迭代承载第二波两条机械缺口：F-19 迁面残留（`fix-declaration-residue`）与 F-05 准入合并形态守卫（`enforce-admit-merge-form`）。两者文件面不相交，同一 worktree / 同一轮验证一并处理。

## 目录

| 文件 | 内容 |
|---|---|
| `requirements.md` | 本迭代需求清单与判据摘要 |
| `design.md` | 技术决策摘要与关键取舍 |
| `test-plan.md` | 分层表态与通过标准 |
| `test-reports/` | 分层测试证据（迭代内；本次先落基线红名单） |

## 说明

- 迭代与 worktree / 分支不绑定：本迭代的 change 由下方清单声明，分支名只作执行场地。
- 证据寻址默认落在本目录 `test-reports/`；门禁按 `code_fingerprint` 寻址证据。
- 两个 change 共用本迭代三件套：需求 / 决策 / 表态按两条都覆盖，change 自身的 proposal / design / tasks 只记该条细节。

**批次**：2026.11.11
**change 清单**：fix-declaration-residue, enforce-admit-merge-form
**内容面**：code
**分支**：feature/fix-residue-and-merge-form

> 注：`**分支**` 为**兼容注记**（入口迭代解析器仍按它定位 `test-reports/`，F-02 待修）；规范按「旧行读入忽略」处理，不参与迭代身份判定。
