# 2026.11.13 add-ghcr-mirror-acceleration 迭代索引

本迭代承载 AndOps 机器域的 ghcr 出网链路修复：声明面 PROXY 激活（宿主 xray 混合入站 10808）、本地直连不变量守卫，及五链路实测证据归档。背景与决策演进见 openspec change `add-ghcr-mirror-acceleration`（proposal / design / tasks）。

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
- 观测轮实拉证据（五链路实测、代理端到端、镜像补齐）由 change tasks 3.2 / 3.3 与 115.env 注释、design.md D3/D7 承载，本目录归档测试证据。
- **文档影响评估（tasks 5.2）豁免声明**：PROXY 激活形态已被机器域标准 §4.3（显式开关 `PROXY_ENABLE` + 注入）与 §三（出网事实归声明面）既有正文覆盖，本次仅声明面键值错正、零规则变更 → `norms/` 零 diff；`cli/README.md` 只承载分发器契约（init/update/list/forget），不涉机器域供给参数 → 无缺口。零文档改动，依据留本行。

**批次**：2026.11.13
**change 清单**：add-ghcr-mirror-acceleration
**内容面**：code
**分支**：feature/add-ghcr-mirror-acceleration

> 注：`**分支**` 为**兼容注记**（入口迭代解析器仍按它定位迭代与 `test-reports/`），规范按「旧行读入忽略」处理，不参与迭代身份判定（`./norms/AGENTS-docs.md` §1.8）。
