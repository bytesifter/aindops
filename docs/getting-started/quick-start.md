# 快速开始

面向目标项目接入者：从零到「规范入口 + skill 副本就绪、可以进入迭代环」的最短路径。命令以 [`cli/README.md`](../../cli/README.md)「快速开始」节为一致权威；部署面细节（init 做什么、登记表、安全边界）见同文件对应章节，本页不复述。

## 1. 部署到目标项目

```bash
cd <你的项目>
and init --repo D:/code/andops

# 之后反复更新（AndOps 侧能力演进后同步到本项目）
and update --yes

# 查看登记与安装状态
and list
```

`and init` 会在当前项目生成 `AGENTS.md` 规范入口指针、部署 `and-*` command 与 skills 副本到 `.opencode/`；项目已有 `AGENTS.md` 时 init 严格中断，先人工处理再重试。

多项目批量接入与日常全量更新（`and update --all`）见 [`cli/README.md`](../../cli/README.md)「多项目接入与日常更新」节。

## 2. 项目就绪诊断

部署完成后，在项目内运行 `and-env-ready` skill（opencode 内 `/and-env-ready` 或让 agent 加载）做五面只读诊断（配置 / skill / 机器 / 项目实现 / 制品），红项智能修复并复检为绿：

- 五面诊断口径与修复边界：见 `skills/and-env-ready/SKILL.md`（行为标准权威在其 `references/`）。

## 3. 进入迭代环

就绪后即可按团队迭代环工作：feature worktree 开发 → `and-feature-qualify` 准出 → `and-feature-admit` 准入 → `and-env-tidy` 看管 →（受控废弃 `and-feature-discard`）。

- 每步怎么用、何时用、交接什么：见[收口、看管与废弃 skill 操作手册](../user-guide/ops-skills-manual.md)。
- 系统全貌（业务域 / 架构 / 部署）：见[架构文档族](../architecture/business.md)与[路线图](../roadmap.md)。

**最后更新**：2026-10-24
**版本**：1.0
