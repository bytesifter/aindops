# Design

## Context

门禁 `check_lifecycle_object_list.py` 解析契约 A / B 表后校验所有迭代目录的 `lifecycle.json`：

- 常量闭集（:21-32）：`OWNERS = {repo, host, machine}`；`BLOCKED_REASONS = {blocked-host, blocked-env, blocked-human, blocked-policy}`；`STATES` 14 项。
- 校验点：`object_type ∈ A`；`last_action` / `next_action ∈ B`（可空）；`lifetime` / `owner` 与 A 行一致；`state ∈ 闭集`；`required` 动作不得 `skipped`；`skipped(waived)` 带 reason + authority；`blocked` 须有原因。
- 实测红项 24 处分三类（见 proposal 表）：占位符 21、owner 矛盾 2、闭集缺项 1。

约束：

- 存量实例是**历史证据数据**，台账 F-159 明令「[禁止] 本迭代改历史证据数据的红线由该 change 在 master 侧统一裁决修复路径」——即数据改写须由本 change 显式授权，不得由各迭代顺手修。
- 仓内惯例：冻结**报告**（markdown）不回改；`lifecycle.json` 是机器数据而非报告，二者处置口径不同，本次须成文区分。
- 契约文件同时被同批 change `restore-session-delete-ownership` 修改（§二 / §三 / §六），本 change 只动 §四——同批同树，按行区间避让。
- `blocked-shell` 在 `skills/` 与 `norms/` 全文 0 命中（2026-11-27 检索），说明它从未被写进契约，只在实例与治理报告里使用。

## Goals / Non-Goals

**Goals:**

- 让 C 表门禁在 master 上转绿，且红项不再因「历史」而被无限期豁免。
- 把 `blocked-shell` 从「实例臆造值」升格为契约闭集项（若它确实是稳定状态）。
- 成文区分「机器数据可表征归一」与「冻结报告不回改」。

**Non-Goals:**

- 不改任何 `state` 语义、不改 A 表对象的 `owner` / `lifetime` 声明（`feature-branch` 仍是 `repo`）。
- 不改 `check_lifecycle_object_list.py` 的**判据强度**（不引入「历史实例豁免清单」「按日期跳过」这类宽免）。
- 不改历史报告与治理报告正文（只读引用）。
- 不改其它迭代目录下的 `lifecycle.json`（本次红项只涉两个文件）。

## Decisions

### D1 修复路径取「归一 + 扩项」，不取「历史豁免」

**选择**：21 处占位符与 2 处 owner 做表征归一；1 处 `blocked-shell` 通过契约扩项转合法。门禁保持严格（无豁免白名单）。

**备选**：

- (a) **历史豁免口径**（按目录日期或 `run_id` 白名单跳过）——否决：留永久洞，新实例写错也会被「历史」二字盖住；且每轮报告仍要解释"为什么这个目录被豁免"。
- (b) **门禁宽容读法**（`"-"` 视为 `null`、未知 owner 记 note 而非 error）——否决：宽容读法同时放行真缺陷（把 `owner: machine` 当 note 即等于让 A 表声明失效）。
- (c) **只扩项不改数据**——否决：`next_action: "-"` 与 owner 矛盾与闭集无关，扩项解决不了。

**理由**：三类成因性质不同，应分治；表征归一信息无损，扩项补的是真实缺项，两者都不削弱判据。

### D2 `blocked-shell` 升格为闭集项，而非映射到 `blocked-env`

**选择**：`BLOCKED_REASONS` 增 `blocked-shell`，语义「载体被进程占用、可退避重试」。

**备选**：

- (a) 存量改写为 `blocked-env` —— 否决：丢失「可退避重试」与「环境不可用」的区别；`blocked-env` 的消费判据（是否需换机 / 修环境）与 `blocked-shell`（等进程释放或退避重试）完全不同，混同会让 AI 采取错误下一步。
- (b) 改写为 `blocked-host` —— 否决：语义更远（host 指宿主通道缺失）。

**理由**：该状态在本仓反复出现（F-182 空壳目录被进程占用），属稳定状态而非一次性笔误；契约缺项应由契约补齐。

### D3 归一范围限定「表征层」，且逐类留痕

**选择**：

- `next_action: "-"` → `null`：仅改占位符，不动 `last_action` / `state` / `evidence`。
- `owner: "machine"` → `"repo"`（仅 `feature-branch` 类型）：以 A 表为权威，属纠正而非改写语义。
- `blocked: "blocked-shell"`：**不改**（D2 后即合法）。
- 每处归一在 change 的 design 或 tasks 验证行留痕（文件 + 对象 id + 原值 → 新值），不写进实例文件的注释（JSON 无注释位）。

**理由**：可复核、可回滚（`git revert`），且不触碰证据语义字段。

### D4 写入口径成文，防再犯

**选择**：`lifecycle-object-contract.md` §四 增两条编写纪律——① 无下一步动作 [必须] 写 `null`，[禁止] 占位符（`-` / `N/A` / 空串）；② `owner` / `lifetime` [必须] 与 A 表同值，[禁止] 按「看起来像谁的就写谁」。

**备选**：把纪律写进 `and-feature-qualify` 的 references —— 否决：C 表是契约产物，编写纪律应随契约（产物规则归属 = 作者集，C 表跨 qualify / admit / tidy 多能力产出，规则应收契约侧）。

### D5 与同批 change 的文件避让

**选择**：本 change 只改 `lifecycle-object-contract.md` §四（C 表）与常量文件；`restore-session-delete-ownership` 改 §二 / §三 / §六。两者同树顺序执行，按小节避让，不产生冲突。

## Risks / Trade-offs

- [扩项后 `blocked-shell` 被滥用为「万能原因」] → 契约给该值写下精确语义与判据（进程占用 / 可退避），并在 D4 纪律中要求原因与实际阻塞对象一致；门禁无法机械判定语义，靠审计轮抽检。
- [归一被理解为「允许改历史证据」] → 本次在 design D3 与 tasks 验证行留痕每处改动；后续 change [禁止] 以「反正可以归一」为由改 `evidence` / `state` / `last_action` 语义字段（写进 D4 纪律的反例）。
- [门禁扩项与旧测试断言冲突] → 先跑用例（6.1 红 → 6.2 绿），存量实例在扩项后应仅剩 0 处红；若仍有红，逐条记因不隐藏。
- [台账 F-159 证据过期未更新] → 关闭时按本次实测更正证据列（21 + 2 + 1 的分布与文件）。

## Migration Plan

- 数据迁移：两个 `lifecycle.json` 表征归一（23 处字段值改写；`blocked-shell` 保留）。
- 部署顺序：契约扩项 + 门禁常量 → 数据归一 → 跑门禁转绿。**顺序必须如此**，否则先改数据会在旧门禁下仍红。
- 回滚：`git revert` 本 change 合并提交；数据与常量在同一提交内，回滚一致。
- 验收：`check_lifecycle_object_list.py .` rc=0（master 与树内各跑一次）；单测 `test_check_lifecycle_object_list.py` 全绿。

## Open Questions

（无——三类成因的处置与归一范围均已在 D1–D5 定档。）
