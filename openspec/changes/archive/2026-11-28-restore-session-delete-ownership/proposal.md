# Proposal

## Why

F-94（`upgrade-session-delete-channel`）把 `delete-session` 的动作面从 discard 扩到 tidy（B 表 `phase=discard / tidy`），但同轮 Non-Goal 又承诺「不改 `and-feature-discard` 定位（受控废弃主入口）」。两处口径当场分叉，落地后暴露三个后果：

1. **入口招牌与事实矛盾**：`and-feature-discard/SKILL.md` 仍自称「受控废弃的**唯一入口**」，而同轮交付让 tidy 具备实删权。
2. **A / B 表失配**：`lifecycle-object-contract.md` 第 59 行 A 表 `session` 行的 `close_disposition` 写「archive；delete（discard，仅经授权）」，第 90 行 B 表 `delete-session` 却写 `discard / tidy` —— 同一契约内两处口径。
3. **不可逆动作缺时间语义**：删除前置只要求「已归档 + 代码工作已入 git」，**没有闲置 / 时间信号**——admit 轮刚归档的活跃会话可合法进入同一轮删除批。myagent 实证：`6151246d` idle=0.03d、21:26 归档，22:0x 批授权实删 15 条（仅因宿主 `session-live` 拒绝才幸免）。受控废弃的两段式语义「归档可恢复 → 删除不可恢复」被压缩进同一轮。

后果集中在**不可恢复性**：`delete_session` 清宿主记录与会话日志，会话内容无 git 副本；授权发生在看管轮尾部流，批清单一次授权易被顺手通过。契约两口径同时误导消费 skill 与 AI 判定。

## What Changes

- **实删权收回 discard**（BREAKING，行为收窄）：B 表 `delete-session` 的 `phase` / `executor` 回到 `discard` / `and-feature-discard`；tidy 不再持有实删授权。
- **tidy 回归三件**：治理标准 §五 把 tidy 的会话义务改为「归档（可恢复）+ 出候选批清单 + 显式交接 discard」，删除执行不在 tidy 侧。
- **删除前置补闲置复核门**：会话入删除批须满足 `idle ≥ idle_days`（与 tidy 回收阈值同源解析），admit 轮刚归档的会话拒收并记原因——堵「归档即删」的洞。
- **口径三处对齐**：A 表 `close_disposition`、B 表动作行、`and-feature-discard/SKILL.md` 的「唯一入口」表述统一为「实删唯一入口 = discard，tidy 只归档与出清单」。
- **保留 F-94 已交付形态**：批量清单 + 一次授权、`dry_run` 预览 + 逐条复验、`blocked-host` 重试与「已复查 N 轮」记法、「代码工作已入 git」前置——只改归属与前置，不改这些机制。
- **安全地板一行同步**：`safety-redlines.md` §三「admit / tidy / discard 任一阶段…」改为 `admit / discard`（tidy 不再经删除通道）。

## Capabilities

本仓 `openspec/` 不设 specs（见 `AGENTS.md` §六.9），本次为规范 + skill 行为面变更，无 spec 级行为声明；`.openspec.yaml` 置 `skip_specs: true`。

## Impact

- `skills/_shared/references/lifecycle-object-contract.md`（§二 A 表 session 行 `close_disposition`、§三 B 表 `delete-session` 行）
- `norms/flow/governance-standards.md`（§五 会话回收：tidy 义务改为归档 + 出清单 + 交接）
- `norms/flow/discard-standards.md`（§四 授权形态 / §九 通道分流：删除前置补闲置复核门）
- `skills/and-feature-discard/SKILL.md`（「唯一入口」与实删授权口径）
- `skills/and-env-tidy/SKILL.md`（义务段：不再执行 delete，产出候选批清单交 discard）
- `skills/_shared/references/safety-redlines.md`（§三 一行：删除通道 owner 收窄）
- 台账承接：F-172

## 上游引用

- 对象 / 动作 / 阶段 owner：`skills/_shared/references/lifecycle-object-contract.md` §二 / §三
- 不可逆动作与终态核查：`skills/_shared/references/safety-redlines.md` §三
- 授权形态与候选清单：`skills/and-feature-discard/references/discard-standards.md` §四 / §九
- 会话闲置判定与通道口径：`norms/flow/governance-standards.md` §五
- 前序交付与本次重裁对象：`openspec/changes/archive/2026-11-21-upgrade-session-delete-channel/design.md` D1 与 Non-Goals
- 台账承接：F-172（其证据列引用 myagent 治理轮 `20261126-215557` 近失实证）

## 触碰路径

```text
skills/_shared/references/lifecycle-object-contract.md
skills/_shared/references/safety-redlines.md
norms/flow/governance-standards.md
norms/flow/discard-standards.md
skills/and-feature-discard/SKILL.md
skills/and-env-tidy/SKILL.md
```
