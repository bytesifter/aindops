# Design

## 上下文与约束

- 对象模型（`lifecycle-object-contract.md` A 表）：`target-worktree`（path 身份）、`feature-branch`（branch 身份）、`remote-ref`（ref 身份）为三个独立 `object_type`，各自 `consumed_by = merge`、`close_disposition = reclaim`。
- 现有执行序列把三者当**三个候选**处理：树先删、ref 下轮才进候选（治理报告 `20261118-224536` / `20261121-193500` 实测两轮才收敛）。
- 安全地板 §三 判据①「内容可由 git 还原」针对**内容**；ref 的删除不涉及内容丢失（尖端 SHA 留痕即还原线索），但授权形态仍受 §四约束。

## 决策

### D1 授权单元 = 树 + 其 ref（一次授权、一次执行）

把「工作树」与「其 checkout 的分支 ref」定义成**同一回收对象**的两个载体面（carrier face），而不是两个对象：

- 候选清单按**回收单元**立目，单元内成员 = 树（local / target）+ 该树 checkout 的 branch ref（本地 `refs/heads` / 目标机 bare `refs/heads`）+ 其远端 ref（若同轮回收）。
- 一次授权覆盖单元内全部成员；执行时逐成员记四态，任一失败不连坐其余成员（各自 `reclaimed` / `retained(原因)` / `failed`）。
- ref 舞台顺序：先删工作树（释放 checkout），再删 ref（此时 `-d` / `-D` 的「被 checkout」前置才成立）。

理由：与 A 表三对象类型不冲突——对象类型仍是三类，但**授权与候选**以单元为单位，C 表一行单元、成员列逐项投影。

### D2 候选面必须含「将失去承载的 ref」

治理报告候选节 [必须] 在单元行内列出该单元的全部 ref 成员（含 `orphan-after-removal` 标记），即使当轮尚未变成孤儿。判据来源：盘点引擎 `target_branches` 的 `worktree_attached` + 卷影工作树集合（前者已有）。这样「删完树才发现 ref」的缺口在**候选阶段**闭合。

### D3 与基线判据的边界

`fix-target-reclaim-baseline` 拥有「`-d` 假拒如何归因、基线如何对齐」；本 change 只规定：单元内 ref 删除遇 `not fully merged` 时，按彼处判据归因后处置，本 change 不复述判据正文（§六.7）。

### D4 不动的部分

- 安全地板 §三 判据①（内容可还原）不变；§四「未合并对象甲档逐对象授权」不变。
- 未合并单元的 ref 回收仍需逐对象显式授权（`-D` 例外路径），本 change 只把「已合并单元」的授权从两次降为一次。

## 风险与缓解

| 风险 | 缓解 |
|---|---|
| 一次授权扩大删除面误删未合并 ref | 单元成员逐条列名 + 尖端 SHA + 合并判定入候选清单；未合并成员仍需单独显式授权 |
| 与 F-141 判据漂移 | D3 边界 + 单一权威指针 |
| C 表一行多成员破坏「一行一对象」 | 单元行 + `members[]` 投影，`object_type` 逐成员列；不改 A 表 |

## 上游引用

- `docs/charter.md` §七；`docs/architecture/lines/environment.md`
- `docs/reference/contracts/reclaim.md`
- `skills/_shared/references/lifecycle-object-contract.md` §二 A 表 / §三 B 表 `reclaim`
- `skills/_shared/references/safety-redlines.md` §三 / §四
