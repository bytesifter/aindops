# Design

## Context

见 `proposal.md - Why`。当前约束：

- `AGENTS-skill.md` §「skill 类型」是 skill 级三分类；`mode-schema.md` 与 2.x 系统模型是 mode 级两分类。两者直接矛盾。
- 17 个 SKILL.md 都有 mode 表；`machine-manage` 3 flow + 2 cap，`env-ready` 3 cap，`ledger` 3 cap。
- `check_skill_contracts.py` 的 `mode_issues()` 只校验 `type` / `terminal` / `gate` / `path 非空`；`line` / `path` 取值 / `contracts` 未校验。
- W6 的 `harvest` 是单 mode 能力；其 design 把五轮写成义务，读起来像流程。
- 本仓 `openspec/` 不设 specs，本 change `.openspec.yaml` 已声明 `skip_specs: true`。

## Goals / Non-Goals

**Goals:**

- 给“载体 / 包 / mode / 类型”一个唯一分层，消除 skill 级与 mode 级两套分类。
- 明确 flow 与 capability 的判据；capability 允许内部方法；不新增第三类。
- 删除 skill 级类型表，改 skill 归类为 mode-matrix 投影。
- 收紧 checker：line / path / contracts / 禁 skill 级类型标签。
- 同步 docs 与 17 个 skill 的 description（只改冲突项）。

**Non-Goals:**

- 不新增 `procedure` 类型；不重分类 5 审计 / harvest。
- 不实施 D-06“所有 skill 单 mode 化”；不拆 machine-manage。
- 不改 W6 的实现；W6 的五轮方法调整用 update-change。
- 不改 skill 行为 / 脚本。

## Decisions

### D1 三层：载体 / 包 / mode 类型

**选择**：

```text
Carrier（载体）
  ├─ skill 包（Agent Skills 文件夹 + SKILL.md）
  ├─ entry（deploy.sh 动词）
  └─ CLI（and）
Mode（模式）= 类型的最小单位
  ├─ flow（流程）
  └─ capability（能力）
```

- **skill** 是包 / 载体，不是类型；一个 skill 可包多个 mode。
- **mode** 是类型单位；`flow` / `capability` 的判据在 mode 层。
- **entry / CLI** 是其他载体；[禁止] 再称“入口层 skill 类型”。

**理由**：当前混乱的根因是把载体（skill）和类型（flow/capability）绑在一个词上。拆开后，“W6 是流程还是能力”变成“W6 的 mode 是 flow 还是 capability”。

### D2 只保留两类型：flow / capability

**选择**：不新增 `procedure`。只读多步分析（harvest / 审计）仍是 **capability**；步骤是 `references/` 里的**方法**，不是流程状态机。

| 类型 | 判据 | 终态 / 门 | 步骤 |
|---|---|---|---|
| flow | 改变对象状态 + 推进顺序 + 停止纪律 | 必须有终态 + 门 | 可有 |
| capability | 输出判断 / 报告 / 受控写自身产物；无状态机 | 无 / 无 | **可有方法**（不算 flow） |

**理由**：两类型已能覆盖；增加 `procedure` 会把 5 个审计 + harvest 重分类，改 mode-matrix / checker / docs，收益不足以抵消复杂度。若未来“只读多步分析”需要独立语义，另立 change。

**备选**：加 `procedure`（否决/暂缓：重分类面大）；把“步骤”当 flow（否决：会逼所有审计成 flow，且缺 gate/终态）。

### D3 flow 的判据不是“步骤多”

**选择**：flow 判据写死为「改变对象状态 + 终态 + 门 + 停止纪律」；capability 写「单格输出 + 无门/终态 + 可带方法」。

**理由**：`admit` 步骤少但是 flow；`norm-audit` 步骤多但是 capability。用“是否串联步骤”判类型会错。

### D4 删除 skill 级类型表

**选择**：`AGENTS-skill.md` §「skill 类型（流程类 / 能力类 / 入口层）」整体替换为「载体与 mode 类型」：
- skill = 包；mode = 类型单位；
- flow / capability 判据；
- entry / CLI 不是类型；
- 「本仓归类」清单改为 **指针**：`docs/reference/mode-matrix.md` 是唯一 skill × mode 投影；[禁止] 在 `AGENTS-skill.md` 维护第二份清单。
- 删除「一个 skill 只承担一种类型，混合者按类型拆分」。

**理由**：skill 级三分类与 2.x 直接冲突；清单双份会漂移（14 / 16 / 17 已撞三次）。改为 mode-matrix 单源。

### D5 description 规则

**选择**：SKILL.md frontmatter `description` 只写「做什么 / 输入 / 输出 / 反触发」；[禁止] 写「流程类 / 能力类 / 入口层」类型标签；如需要说类型，写「本 skill 的 `<mode>` 是 `<flow|capability>`」。

- 本 change **审计 17 个 description**；只改含类型标签 / 与 mode 表矛盾者，不重写全部。
- `check_skill_contracts.py` 增加对 skill 级类型标签的禁用断言（`SKILL.md` / description）。

**理由**：description 是检索面，不是类型声明；类型放 mode 表。

### D6 checker 收紧

**选择**：`mode_issues()` 增加：
- `line` ∈ 5 线（交付 / 环境 / 知识 / 治理 / 分发，可带子域）；
- `path` token ⊆ 6 权限（`observe` / `assess` / `prepare` / `execute` / `gate` / `destroy`），capability 路径不含 `gate`；
- `contracts` ∈ 契约族（`report` / `evidence` / `declaration` / `ledger` / `reclaim` / `safety` / `verification` / `norm-ownership`）或 `—`；
- 禁 skill 级「流程类 / 能力类 / 入口层」标签（SKILL.md 正文 / description）。

**理由**：2.x 声明了这些字段，checker 只查了四分之一；不补会让 mode 表继续“声明不实”。

### D7 docs 同步

**选择**：`docs/technical/mode-system.md` 补「capability 可带方法」；`docs/reference/mode-matrix.md` 作为唯一清单；`docs/architecture/system-model.md` 已是 mode 级，只校验术语。`docs/README` 不改。

### D8 W6 对齐（不实施）

**选择**：W6 `harvest` = capability；五轮 = **推荐方法**，不是硬流程。W7 不改 W6 工件；W6 用 `openspec-update-change` 把 design/tasks 的“义务”改为“推荐方法 + 输出/红线义务”。W7 tasks 记一条 follow-up。

### D9 与 D-06 的边界

**选择**：W7 只解释「mode 数量 ≠ 类型错误」：mode 由权限路径 / 终态 / 门决定；`machine-manage` 5 mode 是对象生命周期，不是分类错误。D-06“所有 skill 单 mode 化”仍是需求，**记录归 W6**（W6 已写证据与去向），W7 只引用边界、不重复登记，不在 W7 实施；W7 可补一句「mode 预算 >3 触发对象复核」作为 advisory，不写成硬规则。

### D10 与 W3 / W4 / W6 的计数协调

**选择**：W7 作为 `AGENTS-skill` / `mode-schema` / description / checker 的**单写者**，建议 **先于 W3/W4/W6 应用**：
- W7 删除 skill 级清单并改指 `mode-matrix`；W3/W4/W6 不再维护 `AGENTS-skill` 计数。
- W3/W4/W6 用 `openspec-update-change` 把「14→16→17」任务改为「校验 mode-matrix」；W6 同时把五轮降为推荐方法。
- 若 W7 最后应用，则 W3/W4/W6 先按旧清单改计数，W7 再删除；同一段被改三次，不推荐。

**理由**：合并同类问题后，`AGENTS-skill` 只有一个写者；顺序应由写者先行。

### D11 同类问题 / 需求并入边界

**选择**：只并入**同一文件 / 同一主题**的项，不做跨线合并：

| 并入 W7 | 不并入 W7 | 去向 |
|---|---|---|
| F-40 Q2（`AGENTS-skill` 死引用） | F-40 Q1（business 层未入根路由） | W4 |
| F-40 Q4（`AGENTS-skill` 章号） | F-40 Q3（priority 矛盾） | F-37 |
| F-40 Q5（14/16/17 计数） | D-01/D-02（生产者） | 另立 |
| mode checker（line/path/contracts） | F-28/F-38/F-46/F-02/F-26/F-33/F-36/F-39 | 环境/入口批 |
| 17 description | D-03/D-04/D-05（release/生产/运维） | 另立 |
| W6 harvest 分类 | W1/W2/W5 | 各自独立 |
| D-06 边界（只解释、不实施） | D-06 实施（单 mode 化） | 另立 change |

**理由**：并入的是“同一份规范 / 同一批描述 / 同一个 checker”的重复编辑；跨线问题强行并入会让 W7 变成 god change。

### D12 F-40 关闭口径

**选择**：F-40 在台账中是**一行一个状态**，不支持按 Q1–Q5 子项部分关闭。因此：
- 本 change 记录 Q2/Q4/Q5 **已修**；
- Q1（business 层未入根路由）归 W4；
- Q3（priority 矛盾）归 F-37；
- F-40 保持「待修」，待 Q1/Q3 也关闭后由 master 侧 `and-workitem-ledger` **整条关闭**。
W7 不写 `issues.md`，只留修复证据；[禁止] 为了关闭 F-40 而伪造 Q1/Q3 已完成。

### D13 description 范围

**选择**：审计 17 个 description；**只改含「流程类 / 能力类 / 入口层」类型标签或与 mode 表矛盾者**，不做全量文案重写。若审计发现超过 5 个需重写，停止并另立文案 change。

**理由**：description 是检索面；全量重写会与 W6/W7 的 description 改动冲突，且收益低。

### D14 W3/W4/W6 的 update-change 授权

**选择**：W7 的 follow-up 包含三件事：
1. W3：`AGENTS-skill` 计数任务作废（改校验 mode-matrix）；
2. W4：Q2/Q4 任务移出（改由 W7 修）；
3. W6：五轮从义务改为推荐方法；计数任务改校验 mode-matrix。
W7 不直接改这三个 change 的 artifacts；由后续 `openspec-update-change` 执行，并在 W7 报告留痕。

## Risks / Trade-offs

- [删除 skill 级清单导致读者找不到归类] → `AGENTS-skill` 保留一句指针 + `docs/reference/mode-matrix.md` 是唯一清单；docs checker 保证链接。
- [checker 收紧误伤现有 skill] → 先跑全仓 17 skill，列出不合规项；对历史例外（占位 release）显式豁免；不静默放宽。
- [description 大改] → 只改含类型标签 / 与 mode 表矛盾者；不动“能力 / 流程”普通用词。
- [W6 五轮仍像流程] → D8 follow-up；W7 只定分类，不改 W6。
- [W3/W4/W6 计数冲突] → W7 先应用；之后 update-change 收敛为「校验 mode-matrix」。
- [F-40 被误整条关闭] → F-40 保持「待修」；只记录 Q2/Q4/Q5 已修，Q1/Q3 未闭。
- [D-06 被误当 W7 实施] → proposal / design 显式“不实施”。

## Migration Plan

1. `AGENTS-skill.md` 删 skill 级类型表，改载体 / mode 段；归类改指针；顺修 Q2/Q4；Q5 随清单删除关闭。
2. `mode-schema.md` 补方法 / flow 判据 / checker 规则。
3. docs 三处同步。
4. 审计 17 个 description，改冲突项。
5. checker 收紧 + 正负样例。
6. W6 update-change（五轮方法）；W3/W4/W6 计数任务 update-change（改校验 mode-matrix）。
7. F-40 Q2/Q4/Q5「已修」证据留痕；F-40 保持「待修」；Q1 交 W4、Q3 交 F-37；全部子项关闭后 master 整条关闭。
8. 回滚：revert 本 change；skill 级类型表恢复；checker 回退。

## Open Questions / 不明确项

| 项 | 不明确 | 本 change 的默认处理 |
|---|---|---|
| D-06 实施 | “所有 skill 单 mode 化”是否要在 W7 做 | 不实施；W7 只解释 mode 数 ≠ 类型错误；D-06 仍为需求候选 |
| W3/W4/W6 更新 | 三个 change 的计数 / Q2/Q4 / 五轮任务是否现在改 | W7 先应用；之后 update-change 收敛，不在 W7 内直接改 |
| F-40 关闭 | 整条 F-40 还是 Q2/Q4/Q5 子项 | F-40 保持「待修」；记录 Q2/Q4/Q5 已修；Q1 归 W4、Q3 归 F-37；全部子项关闭后 master 整条关闭 |
| description 范围 | 17 个全改还是只改冲突 | 只改冲突；超过 5 个需重写则停止，另立文案 change |
| `AGENTS-skill` 清单 | 删除还是保留计数 | 删除，改指 mode-matrix；避免 14/16/17 三份 |
| `procedure` 第三类 | 是否新增 | 暂不；若需要另立 change |
| mode 预算 | >3 是否硬规则 | 只写 advisory（对象复核），不硬阻断；D-06 定级后再定 |
| F-40 Q1 / Q3 | 是否并入 W7 | 不并入；Q1→W4、Q3→F-37 |
