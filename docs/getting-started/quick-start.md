# 快速开始

面向目标项目接入者：从零到「规范入口 + skill 副本就绪，可以进入定义环 / 实现环」的最短路径。命令以 [`cli/README.md`](../../cli/README.md)「快速开始」节为一致权威；部署面细节见同文件对应章节，本页不复述。

## 1. 部署到目标项目

```bash
cd <你的项目>
aind init --repo <AINDops 仓库路径>

# 之后反复更新（AINDops 侧能力演进后同步到本项目）
aind update --yes

# 查看登记与安装状态
aind list
```

`aind init` 会在当前项目生成 `AGENTS.md` 规范入口指针、部署 `aind-*` command 与 skills 副本到 `<宿主装配面>/`；项目已有 `AGENTS.md` 时 init 严格中断，先人工处理再重试。

多项目批量接入与日常全量更新（`aind update --all`）见 [`cli/README.md`](../../cli/README.md)「多项目接入与日常更新」节。

## 2. 环境环：项目就绪

部署完成后，在项目内运行 `aind-env-diagnose` 做五面只读诊断（配置 / skill / 机器 / 项目实现 / 制品），红项智能修复并复检为绿：

- 五面诊断口径与修复边界：见 `skills/aind-env-diagnose/SKILL.md`（行为标准权威在其 `references/`）。
- 未就绪 → 记 `blocked`，不自愈；环境环是并行环，不占价值链阶段。

## 3. 进入定义环 / 实现环

就绪后按两个入口开始：

- **定义环**：需求 / 问题 / 能力升级意图 → `aind-requirement-harvest` 采集 → `aind-workitem-register` 登记；人拍板后进入实现。
- **实现环**：feature worktree 开发 → `aind-feature-qualify` 准出 → `aind-feature-assess` 判定 → `aind-feature-admit` 准入 → 环境看管 / 废弃。

五环全貌见 [`../reference/loops.md`](../reference/loops.md)，对象登记见 [`../reference/objects.md`](../reference/objects.md)。

## 4. 发布环 / 运营环

- 发布环：发布能力未实现（占位见 `../reference/skill-map.md`）；AINDops 版本 / tag / 发布流水线、发布审批、发布部署、回滚未建。
- 运营环：使用运营未建——观测 AINDops 在所有安装处的使用行为；使用事故 / 反馈先进台账，再进定义环。
- 当前只做到开发 / 测试环境部署，不等于发布。

**最后更新**：2026-11-20
**版本**：1.3.0
**相关文件**：[../reference/loops.md](../reference/loops.md)、[../reference/objects.md](../reference/objects.md)、[../user-guide/operator.md](../user-guide/operator.md)
