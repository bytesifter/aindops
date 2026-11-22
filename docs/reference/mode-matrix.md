# mode 矩阵

## 1. 定位与读者

- **本文**：28 个 `and-*` skill 的 **skill × mode × 环** 查表，也是本仓唯一的 skill × mode 清单；mode schema 见 [`../technical/mode-system/README.md`](../technical/mode-system/README.md)。
- **读者**：操作者、维护者。
- **不覆盖**：各 mode 行为见 `SKILL.md`。

## 2. 矩阵

| skill | mode | 类型 | 环 | 线 | 终态 / 门 |
|---|---|---|---|---|---|
| and-feature-qualify | qualify | 流程 | 实现 | 交付 | 可合并分支 / 入口+三件套+证据 |
| and-feature-assess | assess | 能力 | 实现 | 交付 | — |
| and-feature-admit | admit | 流程 | 实现 | 交付 | master 已集成 / merge gate |
| and-env-diagnose | diagnose | 能力 | 环境 | 环境.项目环境 | — |
| and-env-fix | fix | 能力 | 环境 | 环境.项目环境 | — |
| and-env-warm | warm | 能力 | 环境 | 环境.项目环境 | — |
| and-machine-provision | provision | 流程 | 环境 | 环境.基础设施 | 基线就绪 / 确认+G7 |
| and-machine-repair | repair | 流程 | 环境 | 环境.基础设施 | 基线恢复 / 确认 |
| and-machine-observe | observe | 能力 | 环境 | 环境.基础设施 | — |
| and-machine-retire | retire | 流程 | 环境 | 环境.基础设施 | 已退役 / G7 |
| and-worktree-audit | inventory | 能力 | 环境 | 环境 | — |
| and-env-tidy | apply | 流程 | 环境 | 环境 | 环境收敛 / 信号+人工 |
| and-env-inspect | inspect | 能力 | 环境 | 环境 | — |
| and-feature-discard | apply | 流程 | 环境 | 环境 | 授权对象已删 / 人工+复验 |
| and-feature-inspect | inspect | 能力 | 环境 | 环境 | — |
| and-localenv-clean | clean | 流程 | 环境 | 环境.本地 | 已清理 / 风险+提权 |
| and-localenv-migrate | migrate | 流程 | 环境 | 环境.本地 | 已迁移 / 风险+提权 |
| and-norm-audit | audit | 能力 | 全环 | 知识 | — |
| and-design-audit | audit | 能力 | 全环 | 知识 | — |
| and-implementation-audit | audit | 能力 | 全环 | 知识 | — |
| and-upstream-audit | audit | 能力 | 全环 | 知识 | — |
| and-article-validate | validate | 能力 | 全环 | 知识 | — |
| and-workitem-register | register | 能力 | 全环 | 治理 | — |
| and-workitem-grade | grade | 能力 | 全环 | 治理 | — |
| and-workitem-close | close | 能力 | 全环 | 治理 | — |
| and-workitem-dispatch | dispatch | 流程 | 全环 | 治理 | 已派发并承接就绪 / 人工确认 |
| and-requirement-harvest | harvest | 能力 | 定义 | 知识 | — |
| and-iteration-draft | draft | 能力 | 定义 | 知识 | — |

## 3. 读法

- **环** = 活动归属；一个 mode 一个主环；审计 / 台账为跨环传感器，记“全环”。
- **类型** = 流程 / 能力；环不是第三类；流程 = 环内跨格子路径 + 终态 + 门；能力 = 单格，无门。
- 基础设施线已标 `环境.基础设施`，不把「机器」当整个基础设施。
- 入口 `deploy.sh` 不是 skill，不在此表。

**最后更新**：2026-11-22
**版本**：1.3.0
**相关文件**：[../technical/mode-system/README.md](../technical/mode-system/README.md)、[../architecture/system-model.md](../architecture/system-model.md)、[loops.md](loops.md)

