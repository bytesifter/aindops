# mode 矩阵

## 1. 定位与读者

- **本文**：29 个 `aind-*` skill 的 **skill × mode × 环** 查表，也是本仓唯一的 skill × mode 清单；mode schema 见 [`../technical/mode-system/README.md`](../technical/mode-system/README.md)。
- **读者**：操作者、维护者。
- **不覆盖**：各 mode 行为见 `SKILL.md`。

## 2. 矩阵

| skill | mode | 类型 | 环 | 线 | 终态 / 门 |
|---|---|---|---|---|---|
| aind-feature-qualify | qualify | 流程 | 实现 | 交付 | 可合并分支 / 入口+三件套+证据 |
| aind-feature-assess | assess | 能力 | 实现 | 交付 | — |
| aind-feature-admit | admit | 流程 | 实现 | 交付 | master 已集成 / merge gate |
| aind-feature-abandon | abandon | 流程 | 实现 | 交付 | 在途迭代已废弃 / 确认+丢件清单 |
| aind-env-diagnose | diagnose | 能力 | 环境 | 环境.项目环境 | — |
| aind-env-fix | fix | 能力 | 环境 | 环境.项目环境 | — |
| aind-env-warm | warm | 能力 | 环境 | 环境.项目环境 | — |
| aind-machine-provision | provision | 流程 | 环境 | 环境.基础设施 | 基线就绪 / 确认+G7 |
| aind-machine-repair | repair | 流程 | 环境 | 环境.基础设施 | 基线恢复 / 确认 |
| aind-machine-observe | observe | 能力 | 环境 | 环境.基础设施 | — |
| aind-machine-retire | retire | 流程 | 环境 | 环境.基础设施 | 已退役 / G7 |
| aind-worktree-audit | inventory | 能力 | 环境 | 环境 | — |
| aind-env-tidy | apply | 流程 | 环境 | 环境 | 环境收敛 / 信号+人工 |
| aind-env-inspect | inspect | 能力 | 环境 | 环境 | — |
| aind-feature-discard | apply | 流程 | 环境 | 环境 | 授权对象已删 / 人工+复验 |
| aind-feature-inspect | inspect | 能力 | 环境 | 环境 | — |
| aind-localenv-clean | clean | 流程 | 环境 | 环境.本地 | 已清理 / 风险+提权 |
| aind-localenv-migrate | migrate | 流程 | 环境 | 环境.本地 | 已迁移 / 风险+提权 |
| aind-norm-audit | audit | 能力 | 全环 | 知识 | — |
| aind-design-audit | audit | 能力 | 全环 | 知识 | — |
| aind-implementation-audit | audit | 能力 | 全环 | 知识 | — |
| aind-upstream-audit | audit | 能力 | 全环 | 知识 | — |
| aind-article-validate | validate | 能力 | 全环 | 知识 | — |
| aind-workitem-register | register | 能力 | 全环 | 治理 | — |
| aind-workitem-grade | grade | 能力 | 全环 | 治理 | — |
| aind-workitem-close | close | 能力 | 全环 | 治理 | — |
| aind-workitem-dispatch | dispatch | 流程 | 全环 | 治理 | 已派发并承接就绪 / 人工确认 |
| aind-requirement-harvest | harvest | 能力 | 定义 | 知识 | — |
| aind-iteration-draft | draft | 能力 | 定义 | 知识 | — |

## 3. 读法

- **环** = 活动归属；一个 mode 一个主环；审计 / 台账为跨环传感器，记“全环”。
- **类型** = 流程 / 能力；环不是第三类；流程 = 环内跨格子路径 + 终态 + 门；能力 = 单格，无门。
- 基础设施线已标 `环境.基础设施`，不把「机器」当整个基础设施。
- 入口 `deploy.sh` 不是 skill，不在此表。

**最后更新**：2026-12-06
**版本**：1.3.0
**相关文件**：[../technical/mode-system/README.md](../technical/mode-system/README.md)、[../architecture/system-model.md](../architecture/system-model.md)、[loops.md](loops.md)

