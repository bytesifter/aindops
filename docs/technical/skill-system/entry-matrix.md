# 执行入口矩阵

## 1. 定位与读者

- **本文**：13 个 skill 的**执行入口 × 操作对象**全量矩阵——`../../architecture/application.md` §5 编排面的方案化展开。运行者视角的逐步操作说明见手册 §一 / §三，本文不替代。
- **读者**：判断「这个 skill 该在哪跑、会碰什么」的调用方与审查者。

## 2. 矩阵

| skill | 执行入口（在哪跑） | 操作对象（作用于谁） | 主产物 |
|-------|-------------------|---------------------|--------|
| `and-env-ready` | 当前项目（源仓库 / 下游，可分发） | 当前项目五面（配置 / skill / 机器 / 项目实现 / 制品） | 就绪度报告；配置修复；整备 |
| `and-machine-manage` | 仅 andops（`.opencode/skills/and-machine-manage/`，不分发） | 机器域声明机器（供给 / 修复 / 观测 / 执行） | 机器可读结果；首验证据 |
| `and-localenv-govern` | 本地执行主机（agent 独跑；仅本仓，不分发） | 本机 agent 开发环境声明边界内的垃圾对象（clean）与可搬移对象（migrate，需显式） | `dev-notes/host/<hostname>/`（result.json + 报告 + 账本 + 建议箱） |
| `and-feature-qualify` | 非 master worktree | 当前 worktree | `dev-notes/feature/<迭代>/test-reports/`；已推分支 |
| `and-feature-admit` | master worktree（唯一合并 / 归档 / 收口主干结构） | feature 分支 / master / change / 分支派生对象（目标机工作树 + ns + 镜像）/ 本地工作树 + 分支 | `dev-notes/governance/<ts>/report.md`；`dev-notes/test-reports/<master>/` |
| `and-env-tidy` | master worktree | 全部本地工作树 / 分支 / 会话（含游离态）+ 目标机分支派生（审计） | `dev-notes/governance/<ts>/report.md` |
| `and-feature-discard` | master worktree（硬顺序于 `and-env-tidy` 之后） | 候选清单中经人挑选的未合并对象 | `dev-notes/governance/<ts>/report.md` |
| `and-version-release` | —（占位 · 未实现） | — | 被调用即停下报告 |
| `and-norm-audit` | 用户手动触发 | 规范体系自身（`AGENTS-*.md`） | 可分维度问题清单 |
| `and-implementation-audit` | 用户手动触发 | 代码 vs 设计声明（四类声明源） | 四态判定只读报告 |
| `and-design-audit` | 用户手动触发 | 程序项目设计文档体系 | 双口径审计报告 |
| `and-upstream-audit` | 用户手动触发 | 新生成的 openspec change | 三层审计只读报告 |
| `and-article-validate` | 用户手动触发 | 技术文章（markdown） | 每源独立评审报告 |

> 与手册 §一 表互证：运行环七行数据同源（手册为运行者视角的同一事实），审计五行以各 `SKILL.md` 执行入口章为权威；本文是全量矩阵视图，[禁止] 在两处各自演化——事实变更先改权威源，矩阵随指针更新。

## 3. 设计理由

- **入口与对象正交**（手册 §一 注记）：两坐标独立变化——同为 master worktree 入口，admit 动主干而 tidy 只看环境；同为机器对象，machine-manage 写而 env-ready 只读。矩阵把这条边界变成可查表的事实。
- **入口约束是安全面的可判定部分**：master worktree 唯一合并者、machine-manage 仅本仓、审计全手动触发——对应安全红线「只写自己该写的对象」（`skills/_shared/references/safety-redlines.md`）。入口写错即越权，可被机械拦下；对象内动作的语义安全则交各 skill 红线与人工关口。

**最后更新**：2026-10-31
**版本**：1.1
**相关文件**：../../architecture/application.md §5（编排面）、../../user-guide/ops-skills-manual.md §一（运行环七件操作视角）、../../skills/_shared/references/safety-redlines.md（安全地板）
