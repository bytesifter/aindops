# Design

## Context

见 `proposal.md - Why`。本设计只记录 2.x 的架构选择与落地边界，不复述动机。

当前约束：

- 本仓 `openspec/` 不设 specs；本 change 的 `.openspec.yaml` 已声明 `skip_specs: true`。
- 2.x 工作树基于 tag `v1.1`，1.x docs 有完整快照；docs 原地重写，不建 `docs/v2/`。
- P0-P2 不允许改运行时行为；P3-P5 只改判定 / 盘点 / 登记编排；部署入口与安全红线不动。
- skill 随 `and init/update` 分发；规范 core 单源、business 可改，这一分离必须在分发层可执行。
- qualify 执行入口=非 master worktree，admit 执行入口=master；入口与写权限是安全边界。

## Goals / Non-Goals

**Goals:**

- 一套系统模型：5 线 / 8 缝 / 6 权限 / mode 级类型 / 契约族 / carrier。
- docs 2.x：6 类文档模型、原地重写、一文件一主题、`docs/README.md` 文档地图。
- skill 组合：保留 14 个；提炼 `and-feature-assess`、`and-workitem-ledger`；环境盘点归一到 `and-worktree-audit`；`and-env-tidy` 拆盘点 / 处置。
- 规范归属：core 契约 / business 约定 / 声明值；core 指针、business 副本、混合文件拆分。
- 报告契约族：envelope + 每缝 schema + renderer / validator；不建报告生成 skill。
- 分阶段迁移 P0-P7，每阶段有门与回滚点。

**Non-Goals:**

- 不实现 release、知识线生产者、报告语义审计、reclaim assess。
- 不合并 qualify/admit、5 审计、machine-manage、env-ready。
- 不在本 change 内改部署入口动词与安全红线。
- 不把 1.x docs 与 2.x docs 并存。

## Decisions

### D1 线切法 = 5 条对象生命周期线

| 线 | 对象 | 主 owner |
|---|---|---|
| 交付 | change / 迭代 / 分支 / 证据 / master / release | qualify → admit（release 占位） |
| 环境 | 机器 / 项目 / worktree / 分支 / 会话 / ns / 镜像 / Job / runtime | machine-manage / env-ready / worktree-audit / tidy / discard |
| 知识 | 章程 / 架构 / 设计 / change / 迭代文档 / 文章 | 5 审计 + openspec（外部） |
| 治理 | 问题 F / 需求 D / 优先级 | ledger（本 change 新建） |
| 分发 | 源仓 / CLI / 装配面 / manifest / command | CLI |

备选「A/B/C 三时间线（机器 → 项目 → 代码供给）」被否为主轴：A/B/C 是环境线的三个子阶段，不是全系统五条价值线；保留为环境线内的 subline。

### D2 类型 = 6 档权限，且类型属于 mode 而非 skill

```text
observe -> assess -> prepare -> execute -> gate -> destroy
```

- 一个 mode = 一个格子（能力）或一条路径（流程）。
- 一个 skill = 一组 mode 的包；`profile` / `action` 是 mode 选择器。
- 流程 = 同线跨格子的路径，至少一个 gate 与终态；能力 = 单格，无 gate 动作。
- 判据示例：`machine-manage` 的 provision/repair 是流程（DAG 顺序 + 终态 + G7 门）；observe/act 是能力；discard 的 apply 是流程、report-only 是能力；tidy 的 apply 是流程、report-only 是能力。

备选「skill 级流程/能力二分」被否：它把 `machine-manage`、`localenv-govern` 这类多 mode skill 判错；类型表的作用域从 skill 改为 mode。

### D3 skill 组合 = 保留 14 + 提炼 2 + 归一 1 + 拆 1

| 动作 | 对象 | 说明 |
|---|---|---|
| 保留 | 14 个现有 skill | 第一波不改名、不拆分 |
| 提炼 | `and-feature-assess` | 准入准出判定器，能力；qualify/admit 共用 |
| 提炼 | `and-workitem-ledger` | F/D 登记 / 定级 / 关闭，能力；admit/tidy/discard 共用 |
| 归一 | `and-worktree-audit` | 扩为环境盘点唯一能力（in-flight + 残留 + ns/镜像）；名字后置改 |
| 拆分 | `and-env-tidy` | 盘点读取归 worktree-audit，处置留作流程 |

不合并 qualify/admit（入口与写权限是安全边界）；不合并 5 审计（判据域不同，合并成 god skill）；不拆 machine-manage / env-ready（mode 级类型已表达混合，拆只增命令面）。

### D4 判定器 = 能力，出建议不出放行

`and-feature-assess`：

- **输入**：迭代目录 / 分支或 ref / base / 证据根 / 审计报告路径 / 内容面 / profile。
- **机械面**：调用 `worktree_merge_check.py`，不重写绑定、三件套、计划、G3、指纹、纯文档豁免。
- **语义面**：读 `_shared/references/gate-rubric.md`，判三件套链覆盖（R→D→T）、证据形状与声明矛盾、任务完整性、内容面结论是否足够。
- **输出**：`findings[]` + `recommended_disposition`（allow / block / needs_human）+ 来源指针；不出 `allowed`。
- **消费**：qualify 取证后、admit 合并前各调一次；流程计算 `allowed` 并记录决定；评估报告作为流程报告片段，不另造报告。

规范联动：`AGENTS-skill.md` 的能力类条款从「[禁止] 承担放行判定」改为「[禁止] 放行 / 阻断动作；可产出判定建议」。否则判定器字面违规。

备选「共享 rubric、不建 skill」被否：两边 AI 判断仍各自执行，漂移仍在；备选「并入引擎」被否：语义判断不能脚本化。

### D5 报告 = 契约族，不建生成 skill

```text
Report = Envelope（共享） + Schema（缝） + Content（流程）
         + Renderer/Validator（脚本） + Lifecycle（契约）
```

- `_shared/references/report-contract.md`：envelope（时间 / 应用 / 入口 / 档位 / 标准版本 / 受众三面 / 状态）、路径、T1-T2 追加、归档冻结、失败即证据。
- `_shared/templates/reports/<type>.md`：每类 schema。
- `_shared/report.py`：JSON → Markdown 渲染 + 结构 / 字段 / 追加校验。
- 流程拥有事实与判断；`and-report-audit` 仅作为可选语义审计，不在本 change。
- 不建 `and-report` 生成 skill：渲染/校验是机械层，内容归流程，schema 归缝。

### D6 规范归属 = core / business / 声明值

| 类 | 归属 | 分发 | 典型 |
|---|---|---|---|
| core 契约 | AndOps | 单源指针 | skill / deploy / test 契约 / openspec / priority / project 路由 |
| business 约定 | 业务项目 | 副本（可改） | code / writing 文风 / article / feishu / notebook / test 栈约定 / docs 文风 |
| 声明值 | 业务项目 | data | `andops.yaml` / `openspec/config.yaml` context / `deploy/project.yaml` / `machines/` / `agents-defaults.yaml` |

- 混合文件物理拆：`AGENTS-test` → core 契约 + `AGENTS-test-conventions`；`AGENTS-docs` → core 结构 + `AGENTS-docs-style`。
- `AGENTS-writing`：语言政策（简体中文）归 core；文风归 business。
- 分发：core 指针；business 从 `cli/templates/norms/business/` 复制，manifest 存哈希；未改 → refresh，已改 → blocked，`--force-norms` 显式覆盖。
- 两套基址：core = AndOps 源仓；business = 目标项目根；skill 指针加 `[core]` / `[business]` 标签。
- 项目根 `AGENTS.md` 变组合根（core 指针 + business 规范 + 声明值），优先级 core > business > default。

备选「全量复制」「纯 overlay」「只走 config」被否：前者 core 漂移，中者 init 仍需模板，后者装不下代码规范正文。

### D7 docs = 6 类模型，原地重写

| 类型 | 受众 | 回答 |
|---|---|---|
| charter | 决策者 | why / scope / maturity |
| architecture | 维护者 / 决策者 | 系统是什么、为什么这样切 |
| technical | 维护者 | 具体怎么做（schema / 契约 / 引擎） |
| guide | 项目方 / 操作者 | 怎么用、怎么接入、怎么扩展 |
| reference | 所有人 | 查表 |
| getting-started | 新接入者 | 最短路径跑起来 |

- 旧 docs 不保留目录；1.x 由 tag `v1.1` 保留。
- `docs/README.md` 文档地图 + 类型 / 受众 / 权威 / 版本。
- `architecture/system-model.md` 是 5 线 / 8 缝 / 6 权限 / mode / contract / carrier 的单一权威；其余文档做投影。
- 文档头保留 `定位 / 读者 / 不覆盖`，加 `类型 / 权威 / 版本`。

### D8 迁移阶段与门

| 阶段 | 交付 | 行为变化 | 门 |
|---|---|---|---|
| P0 架构冻结 | `docs/README.md` + `architecture/system-model.md` + 决策记录 | 无 | 模型评审 |
| P1 契约族 | report / evidence / declaration / norm-ownership / ledger / reclaim | 无 | 契约可引用 |
| P2 mode 声明 | 14 skill 的 `modes` 表 + checker | 无 | 14/14 声明 |
| P3 判定器 | `and-feature-assess` + qualify/admit 改造 | 判定编排 | 判定器单源；流程仍持放行 |
| P4 环境线 | worktree-audit 归一；tidy 拆盘点/处置；discard 消费 | 盘点编排 | 环境 observe/assess 单源 |
| P5 治理线 | `and-workitem-ledger` + 三 flow 接线 | 登记编排 | 待登记清单零丢失 |
| P6 docs + 规范分发 | docs 2.x 全量；CLI business norms | 分发面 | 文档地图 + core/business 分离 |
| P7 release | 占位 | 未来 | 不在本 change |

## Interfaces

### mode 声明（P2）

```yaml
modes:
  - id: provision
    type: flow            # flow | capability
    line: environment.machine
    path: [prepare, execute, assess]
    terminal: baseline_ready
    gate: owner_gate
    contracts: [declaration, safety]
```

`check_skill_contracts.py` 断言：每个 skill 至少一个 mode；`type=flow` 必须有 terminal + gate；`type=capability` 禁止 gate 字段；`mode` 引用的 contract 必须存在。

### 判定器输出（P3）

```json
{
  "findings": [
    {"gate": "docs_triad", "status": "pass|fail|unknown", "source": "...", "reason": "..."}
  ],
  "recommended_disposition": "allow|block|needs_human"
}
```

不含 `allowed`；流程据 disposition + 安全红线计算 `allowed`。

### 报告契约（P1）

envelope / schema / lifecycle / paths / validation 五段；`report.py` 只做 render + validate，不做判断。

### 规范归属（P6）

core 指针；business 副本头 `<!-- andops:business-norm -->`；manifest 存 business 哈希；`blocked` 不覆盖；`--force-norms` 显式放行。

## Risks / Trade-offs

- [一次改动面大] → P0-P7 阶段门；每阶段独立可回滚；先契约后载体。
- [mode schema 过度设计] → 首版只收 `id / type / line / path / terminal / gate / contracts` 六字段；跑一轮再扩。
- [判定器上下文丢失] → 输入全为文件 / ref；不依赖父会话；评估器独立子 agent 可运行。
- [两个判定源] → 判定器**包裹**引擎，不重写机械判断；输出带 source 指针。
- [规范两基址复杂] → skill 指针强制 `[core]` / `[business]` 标签；根 AGENTS.md 定义基址；checker 断言。
- [core/business 拆分影响引用面] → P6 统一改指；`retired-names.yaml` 登记旧名；grep 旧名归零门。
- [docs 重写滞后] → P0 先立 `system-model.md`；docs 地图先于正文；1.x tag 保底。
- [环境盘点归一成 god capability] → worktree-audit 只做 observe/assess，不执行处置；报告分节，不混写。
- [5 线模型被质疑] → A/B/C 作为环境 subline 保留；模型评审门可调整，不影响 P1 契约。

## Migration Plan

1. P0：在 `andops-2x` 分支落 docs 地图 + system-model + 决策记录；不改代码。
2. P1：落契约族与脚本/检查器；不改 skill 行为。
3. P2：14 skill 补 mode 声明 + checker；不改行为。
4. P3：新建 `and-feature-assess`；qualify/admit 改为「评估器 → 流程放行」；先双跑（旧标准 + 评估器）一轮，再切单源。
5. P4：worktree-audit 扩环境盘点；tidy 拆盘点/处置；discard 消费报告；保留 report-only 兼容一轮。
6. P5：新建 `and-workitem-ledger`；admit/tidy/discard 接线；旧「顺手登记」路径删除。
7. P6：docs 全量重写 + 规范拆分 + CLI business norms；旧 docs 删除、旧引用改指。
8. P7：release 占位，另行立项。

回滚：每阶段独立提交，`git revert` 单阶段；docs 1.x 由 tag `v1.1` 可恢复；business 规范副本由 `--force-norms` 重放模板。

## Open Questions

无——2.x 主轴与取舍已按推荐默认收敛；剩余为模式字段与阶段任务细节，不改变架构。
