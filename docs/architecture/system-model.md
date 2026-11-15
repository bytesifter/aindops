# AndOps 2.x 系统模型

## 1. 定位与读者

- **本文**：AndOps 2.x 的**系统模型单一权威**——5 条线、8 条缝、6 档权限、mode / contract / carrier。所有架构文档、skill 规划、mode 声明都指向本文，不另立 taxonomy。
- **读者**：AndOps 维护者、skill 作者、架构评审者。
- **不覆盖**：规则正文见 `../../norms/`；skill 行为见 `../../skills/`；具体 schema 见 `../../skills/_shared/references/`；本文只定义坐标系与边界。

## 2. 三轴坐标系

```text
Z 层（抽象层级）              Y 权限（能做什么）
L4 载体：skill / entry / CLI   G gate   放行 / 阻断
L3 流程：有终态的路径          X execute 执行 / 状态推进
L2 能力：单元格子              P prepare 受控准备
L1 契约：声明 / 证据 / 缝      A assess  判定（只读出结论）
L0 规范：不变量 / 规则         O observe 观测（只读取数）
                    +----------------------------> X 线（对象生命周期）
                     知识 / 交付 / 环境 / 治理 / 分发
```

- **线** = 一组共享同一生命周期、同一 owner、同一 gate、同一证据契约的对象。
- **权限** = 一个单元对对象能做的事，6 档：observe / assess / prepare / execute / gate / destroy。
- **层** = 规范 / 契约 / 能力 / 流程 / 载体；线是 L1 对象的生命周期，权限是 L2/L3 的动作。

## 3. 5 条线

| 线 | 对象 | 状态链 | 主 owner | Gate | 证据 |
|---|---|---|---|---|---|
| **知识** | 章程 / 架构 / 设计 / change / 迭代文档 / 文章 | 愿景 → 立项 → 变更 → 设计 → 归档 | 5 审计 + openspec（外部） | upstream / design / content / doc triad | change 工件、审计报告 |
| **交付** | change / 迭代 / 分支 / 证据 / master / release | 开发 → 提交 → 验证 → 推送 → 门禁 → 合并 → 归档 → 集成 | `and-feature-qualify` → `and-feature-admit` | merge gate（`worktree_merge_check`） | `summary.json`、integration report、指纹 |
| **环境** | 机器 / 项目 / worktree / 分支 / 会话 / ns / 镜像 / Job / runtime | 裸机 → 就绪 → 装配 → 部署 → 运行 → 空闲 → 残留 → 回收 | `and-machine-manage` / `and-env-ready` / `and-worktree-audit` / `and-env-tidy` / `and-feature-discard` | readiness / 人工确认 / SHA / 禁 force | 机器结果、就绪报告、治理报告、回收四态账 |
| **治理** | 问题 F / 需求 D / 优先级 | 发现 / 提出 → 查重 → 定级 → 派发 / 暂缓 → 关闭 | `and-workitem-ledger` | 无（不是门禁） | `issues.md` / `backlog.md` / 报告 |
| **分发** | 源仓 / CLI / 装配面 / manifest / command | 未装 → 安装 → 更新 → 漂移 / 退役 | `and` CLI | dirty source / `--force-agents` / `--force-norms` | manifest / installs.json / sync check |

**A/B/C 三条时间线**（机器初始化 → 项目接入 → 目标机代码供给）不是第五条线，而是**环境线的三个子阶段**。

## 4. 8 条缝

| 缝 | 交换物 | 契约 | 典型失败记录 |
|---|---|---|---|
| **S1 知识 ↔ 交付** | change / 迭代文档 / 内容面 | doc triad + content audit | F-14 / F-06 / F-07 |
| **S2 治理 ↔ 交付** | issue / demand / priority | ledger 契约 + 待登记清单 | 待登记清单丢失、F-37 |
| **S3 交付 ↔ 环境** | deploy / test / evidence / plan stance | verification-pipeline + entry | F-30 / F-31 / F-27 / F-02 / F-32 / F-33 / F-36 |
| **S4 环境 ↔ 机器** | 机器就绪 / 会话 / 声明 | machines/active + check | F-22 / F-28 / F-13 |
| **S5 分发 ↔ 环境** | 装配 / manifest / 副本 | CLI + manifest | F-26 / F-25 |
| **S6 交付内部** | qualify ↔ admit 分支 / 证据 / 豁免 | merge check + assessment | F-08 / F-09 / F-30 |
| **S7 环境内部** | tidy ↔ discard 候选报告 | 治理报告 + reclaim 契约 | F-36 / F-24 |
| **S8 知识内部** | 审计 ↔ 生产者 | audits | F-14 |

- 缝不是「跨线罪」；跨线必须有**契约**。没有契约的跨线就是 bug。
- 一个 mode 跨线 = 越界；一个 skill 包多个线的 mode = 合法，只要每条 mode 有 line 契约。

## 5. 6 档权限

| 权限 | 含义 | 典型 | 是否可 gate |
|---|---|---|---|
| **O observe** | 只读取数，不改状态 | inventory / audit 读取 / readiness read | 否 |
| **A assess** | 只读出结论（findings / verdict） | 5 审计 / `and-feature-assess` / 台账定级 | 否（可出建议） |
| **P prepare** | 受控写自身产物，幂等 | env-ready 配置修复 / ledger 登记 / report render | 否 |
| **X execute** | 在自身 scope 内推进状态 | qualify 提交推送 / tidy 固化 / machine provision | 否 |
| **G gate** | 对另一对象的迁移放行 / 阻断 | merge gate / readiness gate / human selection | 是（流程专属） |
| **D destroy** | 不可逆删除 / 回收 | discard 删除 / admit 回收 / retire | 是（需授权） |

**关键区分**：判定（A）与放行（G）是两件事。能力可以出 `findings + 建议处置`；放行 / 阻断动作只能由流程或入口执行。

## 6. mode / contract / carrier

```text
Line（对象生命周期）
  |
  +-- Mode（格子或路径：权限 / 终态 / 门 / 契约）
        |
        +-- Skill（一组 mode 的包）
              |
              +-- Carrier（SKILL.md / entry / CLI）
```

- **mode**：一个格子（能力）或一条路径（流程）。`profile` / `action` 是 mode 选择器。
- **skill**：mode 的包；一个 skill 可有多个 mode；类型属于 mode，不属于 skill。
- **contract**：声明 / 证据 / 缝的规则正文；报告、证据、声明、台账、回收、规范归属都是契约族。
- **生命周期对象**：对象类型 / 寿命（ephemeral / durable / released）/ 归属（repo / host / machine）/ 动作 DAG / 阶段 owner 的唯一权威 = skills/_shared/references/lifecycle-object-contract.md（A/B/C 三表）；主链 qualify → admit，	idy / discard / elease 为 admit 后旁路。
- **carrier**：skill（AI 编排）、entry（`deploy/deploy.sh` 动词）、CLI（分发）；carrier 只承载，不定义判定。

**流程 vs 能力**：

- 流程 = 同线跨格子的路径，至少一个 gate 与终态；有停止纪律；可编排能力与入口。
- 能力 = 单格，无 gate 动作；可被任意流程调用；只读或受控写自身产物；可带内部方法（步骤 / 检查表），方法不是流程状态机。
- 入口 = 能力的另一种载体；流程以动词调用，skill [禁止] 绕过直连。

## 7. 当前 skill 投影

| 线 | skill | 角色 |
|---|---|---|
| 交付 | `and-feature-qualify` / `and-feature-admit` / `and-version-release` | 准出 / 准入 / 发布（占位） |
| 交付 | `and-feature-assess`（新） | 判定器（能力） |
| 环境 | `and-machine-manage` / `and-env-ready` / `and-worktree-audit` / `and-env-tidy` / `and-feature-discard` / `and-localenv-govern` | 机器 / 项目就绪 / 盘点 / 看管 / 废弃 / 本地 |
| 知识 | `and-norm-audit` / `and-design-audit` / `and-implementation-audit` / `and-upstream-audit` / `and-article-validate` | 5 审计（能力） |
| 治理 | `and-workitem-ledger`（新） | 台账登记 / 定级 / 关闭（能力） |
| 分发 | `and` CLI | 安装 / 更新（carrier） |

mode 的逐条声明见各 `SKILL.md` 的 `**模式**` 表（P2 落地）；本表只给线归属。

## 8. 与 1.x 的关系

2.x 文档原地重写，不并存；1.x 由 tag `v1.1` 保留。旧 taxonomy（多套域 / 层 / skill 命名）不再作为架构正文，所有视图统一投影到本文的 5 线 / 8 缝 / 6 权限 / mode / contract / carrier。

## 9. 决策源与版本

本模型的决策源为本 change `define-andops-2x` 的 design D1-D8（5 线 / 6 权限 / skill 组合 / 判定器 / 报告契约 / 规范归属 / docs 模型 / 阶段门）；change 归档后以本文为准。

**最后更新**：2026-11-15
**版本**：2.1
**相关文件**：[README.md](README.md)（架构导航）、[../README.md](../README.md)（文档地图）、[../../openspec/changes/archive/2026-11-13-define-andops-2x/design.md](../../openspec/changes/archive/2026-11-13-define-andops-2x/design.md)（决策源）
