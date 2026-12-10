# Design

## Context

内容面路由的**唯一权威**在 `norms/core/closeout-orchestration.md` §三；`skills/_shared/references/closeout-orchestration.md` 是它的生成快照（首行 `andops:snapshot` 标记，由 `skills/_shared/sync_core_snapshot.py` 重生成，[禁止] 手改）。当前 §三 闭集五项（`code` / `article` / `norm` / `design` / `mixed`），其中 `code` 面明写「按 `gate-rubric.md` 记『不适用（无 audit 面）』」，`gate-rubric.md:48` 又记「`code` 面口径由后续 change 承载」——体系已有「后续补判据」的先例写法，但从未落到实现层。

两个审计能力已存在且可用：`aind-implementation-audit`（对照代码与设计声明的自洽性）、`aind-upstream-audit`（change 上下游引用完整性），二者的触发条件与内容面语义直接对应。

## Goals / Non-Goals

**Goals：**

- 把 `implementation` / `upstream` 两面**接进** §三 路由闭集，各绑定既有 skill。
- 把「不纳入」从**沉默缺项**变成**留痕判据**（排除理由 + 复议触发点）。
- 三处闭集声明（§三 路由表、`AGENTS-docs.md` §1.8 迭代页脚取值、`gate-rubric.md` 无审计面口径）保持同词，不产生第三份清单。

**Non-Goals：**

- 不新建、不改写两个审计 skill 的内部判据（它们是既有能力，本 change 只做接线）。
- 不引入「每次迭代必跑 N 个审计」的固定编排（`AGENTS.md` §六 拒绝固定条数判据）。

## Decisions

### D1 纳入两面，而不是记明「有意排除」

- **理由**：两 skill 已存在，缺的是路由声明而非能力；若判「有意排除」，需给出「实现面 / 上游面永不需要审计」的理由，而 F-42 已证明实现面跑偏会在准出侧被误判豁免——无法支撑排除论证。
- **替代**：记明排除（否决：无判据支撑，且与 F-42 教训相反）。

### D2 改源 + 重生成快照，不手改快照

- **理由**：`AGENTS.md` §二 规定契约快照在 skill 侧为生成面、[禁止] 手改；手改会导致下次 `sync_core_snapshot.py` 静默覆盖。
- **操作**：改 `norms/core/closeout-orchestration.md` → 跑 `sync_core_snapshot.py` → 对拍 SHA 一致。

### D3 三处闭集同词，以 §三 为唯一权威

- `AGENTS-docs.md` §1.8 与 `gate-rubric.md` 只**指针引用** §三，不各自维护取值列表；若现有文本已列值，改为「取值见 §三」的指针形态。
- **理由**：`AGENTS.md` §六.7 主题单一权威，避免「加一个面要改三处文本」的扩散成本。

### D4 「排除留痕」义务的措辞

- §三 增一句：任一内容面若评审后决定不纳入，[必须] 在该节写明排除理由与复议触发点（可判定句式，不设条数）。
- **理由**：把「没有就是不需要」这个隐含假设显式化，使后续审计可复核。

## Risks / Trade-offs

- **审计成本上升**：纳入两面后，命中它们的迭代收口会多跑一个审计。缓解：只在迭代页脚 `**内容面**` 声明命中时才调用，不改变 `mixed` 的按面调用语义。
- **闭集扩展的消费方遗漏**：若有消费方在代码里硬编码五面闭集（如准出 / 准入 SKILL 或引擎），需 grep 核对。缓解：实施步骤含「全仓 grep 五面字面量」的勘察项。
- **快照漂移**：若忘记重生成，源与快照分叉。缓解：验收项含快照对拍。
