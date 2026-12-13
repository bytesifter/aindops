# 架构：数据面（台账 / 证据 / 声明）

> 归属：架构文档「数据」类（`AGENTS-docs.md` §1.2 必备枚举）；类型：架构文档
> 本文只写数据面；对象生命周期见 [`../reference/objects.md`](../reference/objects.md)，系统坐标见 [`system-model.md`](system-model.md)。

## 1. 定位与读者

- **本文**：AINDops 的数据模型、存储形态、写入 / 读取路径与失效面。
- **读者**：skill 作者、台账 / 证据维护者、审计者。
- **不覆盖**：对象生命周期（[`objects.md`](../reference/objects.md)）、五环（[`loops.md`](../reference/loops.md)）、技术栈（[`technology.md`](technology.md)）。

## 2. 无 DB 不等于无数据架构

- 项目零工作负载：**无数据库、无消息中间件、无常驻进程**；数据 = git 工作区文件 + `aind` CLI 装配面（见 [`technology.md`](technology.md) §2、[`deployment.md`](deployment.md) §2）。
- **真相与投影分离**：台账 = append-only 事件流（真相）+ 四本 md 投影（只读）；证据 = 文件制品；声明 = YAML / env。
- 三类数据面按「谁写 / 谁读 / 存哪 / 怎么失效」在 §3–§5 分别登记，§6 给数据流与边界。

## 3. 台账面（事件源 + 投影）

- **存储**：`dev-notes/ledger/events/events-YYYY-MM.jsonl`（append-only，按月分片）。
- **写者**：`aind-workitem-register` / `aind-workitem-grade` / `aind-workitem-close` / `aind-workitem-dispatch`；唯一入口 `skills/_shared/scripts/ledger/ledger.py append`，单写者在 master 侧。
- **读者**：`dispatch-plan` / `query` / `stats` / 派发与治理报告；投影由 `render` 生成。
- **投影**：`dev-notes/issues.md` / `backlog.md` / `milestones.md` / `tasks.md`——只读，checker 以「投影 ≡ render(events)」对拍。
- **生命周期**：事件只追加、不重写；投影可重渲染；历史不删除。
- **失效面**：事件文件损坏 / 并发交错 → CAS + 幂等 + 末行复核红；投影漂移 → `precommit` 红，修事件侧而不是改投影。

## 4. 证据面（文件制品）

- **存储**：`dev-notes/governance/<YYYYMMDD-HHMMSS>/evidence/`（`summary.json`、`runs/`、原始日志）与迭代 `test-reports/`；raw 原始件按 [`raw-evidence-contract.md`](../../skills/_shared/references/raw-evidence-contract.md) 外置。
- **写者**：`aind-feature-qualify`（分层测试）、`aind-feature-admit`（集成验证）、治理 skill（报告）。
- **读者**：`aind-feature-assess`、admit / 审计 / 报告。
- **生命周期**：产出即冻结（历史报告不回改）；`runs` 体积超线时按外置 / 归档处置，[禁止] 历史重写瘦身。
- **失效面**：缺 `summary.json` / 原始件 → 结论不可复算；外置后 manifest 未记账 → 寻址断。

## 5. 声明面（项目事实）

- **存储**：`<声明面根>/aindops.yaml`、`machines/`、`exec-env.local.env`（不入库）、`openspec/changes/*/.openspec.yaml`、CLI manifest / `installs.json`。
- **写者**：`aind-env-fix` / `aind-env-warm` / 机器域 skill / `aind` CLI / openspec propose。
- **读者**：`aind-env-diagnose` / qualify / admit / dispatch 取数。
- **生命周期**：可变；项目声明优先于 `norms/agents-defaults.yaml` 兜底；漂移由 `check` / diagnose 检出。
- **失效面**：声明缺失 → 就绪红；声明与本机实况不符 → 诊断红；`exec-env.local.env` 不入库 → 换机须重声明。

## 6. 数据流、边界与失效顺序

```text
台账事件流 ──render──> 四本投影 ──dispatch-plan / query──> 派发 / 关闭
测试执行 ──qualify / admit──> evidence/summary.json + runs ──> assess / 集成报告
声明面 aindops.yaml / machines ──check / diagnose──> 就绪 / 部署
```

- **枚举归属**：本文的「数据」是**架构文档视图**，不是第六类生命周期对象；数据载体归现有四类——台账（治理）、证据（交付）、声明 / manifest（分发）、文档（知识）。对象生命周期权威 = [`lifecycle-object-contract.md`](../../norms/core/lifecycle-object-contract.md)。
- **不变量**：台账单写者、只走 `append`；[禁止] 手改投影；事件流 / 历史证据不重写；数据不依赖 DB / broker。
- **失效顺序**：投影可从事件重建；证据不可由投影重建；声明可由项目重声明。

**最后更新**：2026-11-30
**版本**：1.3.0
**相关文件**：[system-model.md](system-model.md)（系统模型）、[../reference/objects.md](../reference/objects.md)（对象登记）、[../reference/contracts/evidence.md](../reference/contracts/evidence.md)（证据契约）、[../../skills/_shared/references/raw-evidence-contract.md](../../skills/_shared/references/raw-evidence-contract.md)（raw 外置）
