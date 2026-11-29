# Design

## Context

- `norms/core/AGENTS-docs.md` §1.2 的架构文档枚举把「数据」列为**必备**（数据模型、存储、数据流转），但 `docs/architecture/` 现有 5 篇（system-model / compatibility / deployment / technology / README）无数据类。
- `docs/reference/objects.md` 五类对象（知识 / 交付 / 环境 / 治理 / 分发）无「数据」；对象生命周期的唯一权威 `norms/core/lifecycle-object-contract.md` 也是五类。
- `docs/architecture/technology.md` §2 明确「无运行时服务：无数据库、无消息中间件、无常驻进程」；数据实际形态是 git 文件（台账事件流 / 投影 / 证据 / 声明）。
- 审计余项 ①（windows-nginx 手册）已迁 `dev-notes/host/windows-frontdoor/frontdoor-nginx.md`；②（docs/technical 平铺）已有五个 topic 子层。

## Goals / Non-Goals

**Goals:**

- 补齐架构枚举的「数据」类文档，闭合 F-41 第 ③ 项。
- 给出「数据」的枚举归属：是文档视图，不是第六类对象。
- ①/② 以证据记录消解，不再做空。

**Non-Goals:**

- 不新增对象类、不改 `lifecycle-object-contract.md`、不改 A/B/C 三表。
- 不改 `dev-notes/host/windows-frontdoor/` 的落点（host 命名问题归 F-155，另条）。
- 不写数据库 / 中间件设计（项目确实没有）。

## Decisions

**D1 · 「数据」= 架构文档视图，不是第六类对象。**

- 对象类的判据是「有独立 owner / 门 / 状态链 / 终态处置」（A/B/C 三表）；数据载体没有独立生命周期——台账归治理、证据归交付、声明/manifest 归分发、文档归知识。
- 备选「新增数据对象类」：否决——会与八类对象的 owner 表重复，且要改生命周期契约、checker、报告投影，代价远大于收益；审计要的是**文档类型**，不是对象类。
- 落地：`docs/reference/objects.md` 加一条注记（数据载体归现有四类对象），五类表不动。

**D2 · `data-model.md` 写三数据面，不写实现细节。**

- 台账面：`dev-notes/ledger/events/` 事件流 = 真相；`issues.md` / `backlog.md` / `milestones.md` / `tasks.md` = `render` 只读投影；写入唯一入口 `ledger.py append`。
- 证据面：`dev-notes/governance/evidence/` 与迭代 `test-reports/`（summary / raw / 报告）；只追加、不重写历史。
- 声明面：`andops.yaml` / `machines/` / `openspec/changes/*/.openspec.yaml` / manifest；项目侧声明面根。
- 每面写「写者 / 读者 / 存储形态 / 失效面」，不复制 `objects.md` 的生命周期表。

**D3 · 落点 `docs/architecture/data-model.md`，不落 `docs/technical/`。**

- §1.2 把架构文档与 technical（技术选型 / 检查器）分开；数据模型与流转属架构视图。
- README 阅读顺序插在 system-model 之后（先看模型，再看数据面），目录树同步。

**D4 · ①/② 只记录，不改文。**

- ① `Test-Path docs/user-guide/windows-nginx-frontdoor.md` = False，`docs/` 递归 grep 0 命中；文件在 `dev-notes/host/windows-frontdoor/frontdoor-nginx.md`。
- ② `docs/technical/` 五个子目录 + `docs/README.md:97-101` 按子层引用。
- 证据写入 proposal / tasks 的验证行，不新增文档。

## Risks / Trade-offs

- **data-model.md 与 system-model §5 / objects.md 重复**：边界写清——system-model 管坐标系，objects 管生命周期，data-model.md 只管数据面「谁写 / 谁读 / 存哪 / 怎么失效」；重复判据由 and-norm-audit 边界维度复核。
- **「无数据库」被误读为「无数据模型」**：data-model.md 首段显式说明「无 DB ≠ 无数据架构；真相在 git 事件流」。
- **枚举归属注记被当成新规则**：注记只解释归属，不新增对象类；[禁止] 在 objects.md 内复述生命周期契约正文。

## Migration Plan

- 纯文档新增 + 三处小改；`check_docs.py` 校验 6 类文档行 / 元数据 / 相对链接；`check_norms.py` 回归。
- 回滚：删 data-model.md + revert 三处引用；无数据迁移。
