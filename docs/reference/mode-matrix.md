# mode 矩阵

## 1. 定位与读者

- **本文**：17 个 `and-*` skill 的 **skill × mode** 查表，也是本仓唯一的 skill × mode 清单；mode schema 见 [`../technical/mode-system.md`](../technical/mode-system.md)。
- **读者**：操作者、维护者。
- **不覆盖**：各 mode 行为见 `SKILL.md`。

## 2. 矩阵

| skill | mode | 类型 | 线 | 终态 / 门 |
|---|---|---|---|---|
| and-feature-qualify | qualify | 流程 | 交付 | 可合并分支 / 入口+三件套+证据 |
| and-feature-assess | assess | 能力 | 交付 | — |
| and-feature-admit | admit | 流程 | 交付 | master 已集成 / merge gate |
| and-version-release | release | 流程 | 交付 | 已发布 / 发布审批（占位） |
| and-env-ready | diagnose / fix / warm | 能力 | 环境.项目 | — |
| and-machine-manage | provision / repair | 流程 | 环境.机器 | 基线就绪 / 确认+G7 |
| | observe / act | 能力 | 环境.机器 | — |
| | retire | 流程 | 环境.机器 | 已退役 / G7 |
| and-worktree-audit | inventory | 能力 | 环境 | — |
| and-env-tidy | apply | 流程 | 环境 | 环境收敛 / 信号+人工 |
| | report-only | 能力 | 环境 | — |
| and-feature-discard | apply | 流程 | 环境 | 授权对象已删 / 人工+复验 |
| | report-only | 能力 | 环境 | — |
| and-localenv-govern | clean / migrate | 流程 | 环境.本地 | 已清理/已迁移 / 风险+提权 |
| and-norm-audit | audit | 能力 | 知识 | — |
| and-design-audit | audit | 能力 | 知识 | — |
| and-implementation-audit | audit | 能力 | 知识 | — |
| and-upstream-audit | audit | 能力 | 知识 | — |
| and-article-validate | validate | 能力 | 知识 | — |
| and-workitem-ledger | register / grade / close | 能力 | 治理 | — |
| and-requirement-harvest | harvest | 能力 | 知识 | — |

## 3. 读法

- 流程 = 同线跨格子路径 + 终态 + 门；能力 = 单格，无门。
- 一个 skill 可包多个 mode；类型属于 mode。
- 入口 `deploy.sh` 不是 skill，不在此表。

**最后更新**：2026-11-14
**版本**：2.1
**相关文件**：[../technical/mode-system.md](../technical/mode-system.md)、[../architecture/system-model.md](../architecture/system-model.md)
