# AndOps 业务架构

## 1. 定位与读者

AndOps（AI 原生产研工具）是**仓库形态的工具**（不是运行时服务）：以 git 分发「规范 + skill + 安装器」，装配到各目标项目的 `<宿主装配面>/`。

- **本文**：AndOps 的**业务架构**——业务是什么、切了哪几个域、每个域对外提供什么能力、一轮迭代如何端到端流动。
- **读者**：需要理解 AndOps 职责边界的维护者与目标项目接入者。
- **不覆盖**：规则正文见 `../../norms/AGENTS-*.md` 与各 `SKILL.md`；组件构成与契约见 `application.md`；物理部署见 `deployment.md`；运行手册见 `../user-guide/ops-skills-manual.md`。

## 2. 业务定义与四域划分

AndOps（AI 原生产研工具）的业务是：**为任意目标项目提供 AI 原生研发治理能力**——把团队规范（规定「怎么想」）与执行技能（承载「怎么做」）以仓库形态分发、装配到目标项目 `<宿主装配面>/`，并在真实迭代中执行与审计。

业务切四个域：

| 业务域 | 一句话职责 | 成员 |
|--------|-----------|------|
| 规范域 | 定规则、路由加载、机器自检 | 根 `AGENTS.md`（路由表 + 元规则）、`norms/` 规则正文、规范自检器（`check_norms.py` / `check_skill_contracts.py`，见 `technology.md` §4） |
| 技能执行域 | 环境就绪与迭代环路执行 | `and-env-ready`、`and-machine-manage`、`and-feature-qualify`、`and-feature-admit`、`and-env-tidy`、`and-feature-discard`、`and-version-release`（占位） |
| 审计校验域 | 只读旁路审计，独立于执行 | `and-norm-audit`、`and-implementation-audit`、`and-design-audit`、`and-upstream-audit`、`and-article-validate` |
| 安装分发域 | 把规范入口 + skill 副本装配到目标项目并保持同步 | `and` CLI（`and init` / `and update`，落点 `../../cli/`）、`<宿主装配面>/` 装配面、部署清单 manifest |

切分主张（为什么这样切）：

- **规则的「定」与执行的「做」分离**：规范域只产文本与自检，不含执行逻辑；技能执行域只消费规则，不定义规则。规则改动走规范域的变更程序，执行行为随之演化。
- **审计独立于执行**：审计校验域全部只读、旁路运行，与技能执行域不共享运行状态——「运动员不裁判」。执行族产出的报告与提交，恰是审计族的输入证据。
- **分发机械层最小化**：安装分发域不含业务判断，只做装配、同步与退役清理（manifest 驱动）；什么该部署由 `skills/` 的可分发声明决定，CLI 不做二次裁剪。

## 3. 能力地图（13 个 skill）

`skills/` 下 13 个 skill，按业务域：

| 业务域 | 成员 | 一句辨识 | 权威源 |
|--------|------|----------|--------|
| 技能执行域 | `and-env-ready` | 项目配置五面**只读**诊断 + 智能修复 + 整备 | `../../skills/and-env-ready/SKILL.md` |
| | `and-machine-manage` | 机器域供给 / 修复 / 观测 / 执行（**仅 andops**） | `../../skills/and-machine-manage/SKILL.md` |
| | `and-feature-qualify` | feature 侧准出（固化 → 测试 → 证据 → 推送） | `../../skills/and-feature-qualify/SKILL.md` |
| | `and-feature-admit` | master 侧准入（合并门禁 → 合并 → 归档 → 集成验证） | `../../skills/and-feature-admit/SKILL.md` |
| | `and-env-tidy` | 环境看管（游离态固化 / 会话回收 / 制品分析） | `../../skills/and-env-tidy/SKILL.md` |
| | `and-feature-discard` | 受控废弃（未合并迭代对象的删除） | `../../skills/and-feature-discard/SKILL.md` |
| | `and-localenv-govern` | 本地 agent 开发环境治理（清理 / 迁移 · 观测 / 执行 / 建议 · agent 独跑 · **仅本仓**） | `../../skills/and-localenv-govern/SKILL.md` |
| | `and-version-release` | **占位 · 未实现** | `../../skills/and-version-release/SKILL.md` |
| 审计校验域 | `and-norm-audit` | 规范体系八维自审计（只读） | `../../skills/and-norm-audit/SKILL.md` |
| | `and-implementation-audit` | 实现 vs 设计自洽（只读） | `../../skills/and-implementation-audit/SKILL.md` |
| | `and-design-audit` | 设计文档体系合理性（只读） | `../../skills/and-design-audit/SKILL.md` |
| | `and-upstream-audit` | change 上游引用完整性（只读） | `../../skills/and-upstream-audit/SKILL.md` |
| | `and-article-validate` | 技术文章校验（只读） | `../../skills/and-article-validate/SKILL.md` |

- **运行者视角**（怎么用 / 何时用 / 交接什么）：`../user-guide/ops-skills-manual.md`；**编写者视角**：`../../norms/AGENTS-skill.md`。
- 另有 OpenSpec 自带的 `opsx-*` 命令与 `openspec-*` skill（vendored，非 AndOps 作者维护）。
- 每个 skill 的行为契约随包分发（`skills/<skill>/SKILL.md` + `references/`）；工具行为契约见 `cli/README.md`（`and-version-release` 为占位，无行为标准）。
- skill 之间的交接关系与编排见 `application.md` §5。

## 4. 一轮迭代的端到端流程

```mermaid
flowchart LR
  Dev["一轮开发<br/>feature worktree"] --> Q["and-feature-qualify<br/>固化 / 测试 / 证据 / 推送"]
  Q -->|"test-reports 证据"| A["and-feature-admit<br/>门禁 / 合并 / 归档 / 集成验证"]
  A --> M["master 分支"]
  T["and-env-tidy<br/>游离态 / 会话 / 制品看管"] -.->|"治理报告为候选"| D["and-feature-discard<br/>未合并迭代受控废弃"]
```

- **需求 / 方案环节**产测试计划与迭代需求（落 `../../dev-notes/feature/<迭代>/`，环节待建，见 `../charter.md` 与需求台账 `../../dev-notes/backlog.md`）；当前迭代从「一轮开发」起步。
- **准出**（`and-feature-qualify`）：把开发收口为可合并分支——固化为提交、合入 master（同步主干）、标准入口部署验证、分层测试、落测试证据、推送分支。
- **准入**（`and-feature-admit`）：消费准出证据做合并门禁，`--no-ff` 合并、变更归档、master 集成验证。
- **看管**（`and-env-tidy`）：独立于迭代进行，盘点 change / worktree / 会话，固化游离态、**只读**识别已合并载体残留与集群派生残留（逐条带尖端 SHA 出清单，交 discard）、分析制品占用。
- **兜底废弃**（`and-feature-discard`）：以看管报告 / 收口报告未收敛项 / 分支台账为候选，对未合并对象（甲档，逐对象授权）、**已合并载体残留**（乙档，批量授权 + SHA）与已合并集群残留（丙档，经入口）受控处置。
- 各环节产出什么证据、落在哪：见 `data.md` §4。

## 5. 三条时间线的语义分工

系统有三个独立生命周期，语义分工为：**A 管机器 · B 管项目 · C 管代码到目标机的流动**。

- **A 机器初始化**（`and-machine-manage`）：裸机到运行时 + registry + k8s + 监控 + buildkit 就绪。
- **B 项目接入**（`and` CLI + `and-env-ready`）：目标项目空 `<宿主装配面>/` 到规范入口 + skill 副本 + 声明面就绪。
- **C 目标机代码供给**（收口 / 看管 skill + 项目入口 `deploy/deploy.sh`）：已接入项目 + 已就绪机器到目标机上的 worktree 与部署实例。

三条线**单向依赖**：C 依赖 B 依赖 A；A 未就绪则 B 无法验证环境、C 无法部署。各线的物理过程、环境与部署拓扑见 `deployment.md` §4。

**最后更新**：2026-10-31
**版本**：1.1
**相关文件**：application.md（组件与契约）、deployment.md（部署拓扑）、data.md（证据落点）、../charter.md（立项材料 / 待建方向）
