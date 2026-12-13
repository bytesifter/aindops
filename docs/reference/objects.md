# 参考：对象登记与生命周期

## 1. 定位与读者

- **本文**：对象登记（第二轴）的**详细契约**——五类对象的生命周期、owner、门、证据与终态处置。
- **读者**：skill 作者、环境维护者、台账 / 分发维护者。
- **不覆盖**：系统模型见 [`../architecture/system-model.md`](../architecture/system-model.md)；五环见 [`loops.md`](loops.md)；对象生命周期权威表见 [`../../norms/core/lifecycle-object-contract.md`](../../norms/core/lifecycle-object-contract.md)。

对象登记不是“一线一文件”：五类对象共用一张登记表 + 五个分节；环是活动，对象是环里出现的东西。

> 枚举归属注记：本表五类是**生命周期对象**；架构文档的「数据」类（[`../architecture/data-model.md`](../architecture/data-model.md)）是文档视图——数据载体（台账 / 证据 / 声明 / manifest）归治理 / 交付 / 分发 / 知识四类，不新增第六类对象。

## 2. 对象登记总表

| 对象类 | 对象 | 状态链 | 主 owner | 门 | 证据 |
|---|---|---|---|---|---|
| 知识 | 章程 / 架构 / 设计 / change / 迭代文档 / 文章 | 愿景 → 立项 → 变更 → 设计 → 归档 | 项目审计（`aind-project-audit`） + openspec | upstream / design / norm | change 工件、审计报告 |
| 交付 | change / 迭代 / 分支 / 证据 / master / release | 开发 → 提交 → 验证 → 推送 → 门禁 → 合并 → 归档 → 集成 | `aind-feature-qualify` / `aind-feature-admit` | merge gate | `summary.json`、集成报告、指纹 |
| 环境 | 基础设施对象 + 项目环境对象 | 裸机 → 就绪 → 装配 → 部署 → 运行 → 空闲 → 残留 → 回收 | `aind-machine-provision` / `aind-env-diagnose` / `aind-worktree-audit` / `aind-env-tidy` / `aind-feature-discard` / `aind-localenv-clean` | readiness / 授权 | 机器结果、就绪报告、治理报告、回收四态 |
| 治理 | 问题 F / 需求 D / 里程 M / 任务 T / 优先级 | 发现 / 提出 → 查重 → 定级 → 派发 / 暂缓 → 关闭 | `aind-workitem-register` | 无（不是门禁） | `issues.md` / `backlog.md` / `milestones.md` / `tasks.md` / 报告 |
| 分发 | 源仓 / CLI / 装配面 / manifest / command / installs | 未装 → 安装 → 更新 → 漂移 / 退役 | `aind` CLI | dirty source / `--force-agents` / `--force-norms` | manifest / installs.json / sync check |

## 3. 知识对象

- **对象**：章程、架构、设计、change、迭代文档、文章。
- **状态链**：愿景 → 立项 → 变更 → 设计 → 归档。
- **owner**：项目审计（`aind-project-audit`）（只读传感器）+ openspec（外部工作台）；需求 / 问题文档回写由定义环负责。
- **门**：upstream / design / norm audit；doc triad；人拍板。
- **证据**：change 工件、审计报告、文档状态、归档记录。
- **终态**：归档或固化；不删除活文档，废弃走归档 / 旧代保留。
- **边界**：不做代码执行 / 部署 / 回收；审计只出 findings，不自动修；change 合并归实现环。

## 4. 交付对象

- **对象**：change、迭代、分支、证据、master、release。
- **状态链**：开发 → 提交 → 验证 → 推送 → 门禁 → 合并 → 归档 → 集成。
- **owner**：`aind-feature-qualify`（准出）、`aind-feature-admit`（准入 / 合并 / 归档 / 集成）；`aind-feature-assess` 只出判定。
- **门**：入口 / 三件套 / 证据；merge gate。
- **证据**：`summary.json`、集成报告、指纹、评审 / 评估 findings。
- **终态**：master 已集成；临时交付对象（分支 / worktree / 会话 / ns / 镜像 tag）回收；release 对象移交发布环。
- **边界**：S3 例外——分支生命终点由 `aind-feature-admit` 回收获分支的临时对象；T2 在独立 `master-t2-<时间戳>` worktree 执行；计划豁免只免证据义务，不继承 T2 集成覆盖。

## 5. 环境对象

环境对象分两个子层：基础设施与项目环境。

### 5.1 基础设施（infra）

- **对象**：机器、runtime 组件、registry、cluster、network、storage、monitor。
- **状态链**：裸机 / 半装 → 基线就绪 → 供给 / 修复 → 退役。
- **owner**：`aind-machine-provision`（历史名“机器域”，仅 aindops）。
- **门**：就绪判定；人工确认；G7 机主闸门。
- **证据**：机器结果、就绪报告、执行留痕、回执。
- **终态**：就绪、退役或回收；不生产 / 不选择性删除应用制品。

### 5.2 项目环境

- **对象**：项目、worktree、分支、会话、ns、镜像、Job、runtime 实例。
- **状态链**：项目接入 → 装配 → 部署 → 运行 → 空闲 → 残留 → 回收。
- **owner**：`aind-env-diagnose`（就绪）、`aind-worktree-audit`（盘点）、`aind-env-tidy`（看管）、`aind-feature-discard`（受控废弃）、`aind-localenv-clean`（本地环境）。
- **门**：readiness；人工确认；删除 / 回收授权（甲 / 乙 / 丙档）；SHA / 复验。
- **证据**：就绪报告、盘点报告、治理报告、回收四态账、授权回执。
- **终态**：就绪、回收、保留或归档；无主残留有 owner 与去向。
- **边界**：`aind-env-tidy` 只承担 audit（历史 / 孤儿只读盘点），`aind-feature-discard` 只承担 delete；不碰 durable / released；应用制品生产与清理归入口。

## 6. 治理对象

- **对象**：问题 F、需求 D、里程碑 M、任务 T、优先级。
- **判型**：现状不对（缺陷 / 债务）= F；单一方向 / 能力缺失 = D；跨迭代、分阶段、需多次派发的路线图级目标 = M（新行落 `dev-notes/milestones.md`，M 行「子项」列登记其 D / F / T 子项）；值得继续探讨 / 尚未到立项时机的学习或探索事项 = T（新行落 `dev-notes/tasks.md`，**不参与定级与派发**，「关联」列指向 M / D / F）。
- **状态链**：发现 / 提出 → 查重 → 定级（T 不适用） → 派发 / 暂缓（T 不适用） → 关闭。
- **owner**：`aind-workitem-register`（单写者；feature 侧只写待登记清单）。
- **门**：无门禁；定级只用于排序与取数；`P0 + 暂缓` 非法，暂缓必须写复议触发点。
- **证据**：`issues.md` / `backlog.md` / `milestones.md` / `tasks.md` / 报告；F / D / M / T 条目带环锚与来源。
- **终态**：关闭、派发、暂缓；跨台账分数不可比（同册内可排序）；T 终态只有 `已转(<change 或编号>)` / `已完成(<依据>)` / `已拒绝(<理由>)`。
- **边界**：S2 交接——qualify 报告“实施发现 + 待登记清单”；master 侧台账登记；下游逐条核对已登记 / 合并 / 暂缓，[禁止] 静默丢。M / T 的重定类型走 `retype` 事件（编号保留、前缀改），[禁止] 改写历史事件流。

## 7. 分发对象

- **对象**：源仓、CLI、装配面、manifest、command、installs。
- **状态链**：未装 → 安装 → 更新 → 漂移 / 退役。
- **owner**：`aind` CLI（承载形态）。
- **门**：dirty source / `--force-agents`；命名空间边界（`--force-norms` 已退役，接受但空操作）。
- **证据**：manifest、installs.json、sync check。
- **终态**：安装、更新、退役；linked worktree 不是安装目标。
- **边界**：S5——CLI 把 core / flow / team 单源指针 + skills 副本 + 声明面装配到目标项目；`aind update` 刷新指针并把存量规范副本一次性迁移（未改动删除、已改动移入 `norms/project/`）；[禁止] 复制规范正文进项目。
- **运营环观测面**：分发对象同时是运营环（使用运营）的观测对象——安装实例 / manifest / drift 记录 AINDops 在该安装处的状态；使用反馈与使用事故经台账回流定义环。

## 8. 终态处置

| 处置 | 适用对象 | 含义 |
|---|---|---|
| `reclaim` | 临时对象（ephemeral） | 删除 / 回收，回到基线 |
| `keep` | 仍在用的 durable 对象 | 保留，等待下一轮 |
| `promote` | 能力 / 规范 / skill 等成果对象 | 从候选提升为固化产物 |
| `archive` | 历史 / 已结束对象 | 归档，保留证据 |
| `release` | 发布环的 durable 对象 | 从候选版本转为已发布 |

对象生命周期的 A / B / C 三表与 `lifetime` / `owner` 的唯一权威是 [`../../norms/core/lifecycle-object-contract.md`](../../norms/core/lifecycle-object-contract.md)；本文只做登记与投影。

**最后更新**：2026-12-11
**版本**：1.3.0
**相关文件**：[../architecture/system-model.md](../architecture/system-model.md)（系统模型）、[loops.md](loops.md)（五环详情）、[../reference/contracts/lifecycle-object.md](../reference/contracts/lifecycle-object.md)（对象生命周期契约）
