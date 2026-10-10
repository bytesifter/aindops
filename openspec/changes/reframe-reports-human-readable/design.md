# Design

## Context

三份报告模板是各自报告结构的**唯一权威**：

- `skills/_shared/templates/governance-report.md`（`and-tidy` 治理报告；`and-discard` 复用其"为基础"）。
- `skills/_shared/templates/integration-report.md`（`and-admit` 集成收口报告）。
- `skills/_shared/templates/test-report.md`（`and-qualify` 分层测试报告）。

报告同时承担两种角色：

1. **人读产物**（复盘者按它判断环境状态、需要处理什么）。
2. **skill 交接接口**：
   - `test-report` 的 `失败：<数字>` 与「未执行」标记被 `_shared/worktree_merge_check.py` 解析（G3 门禁）。
   - `governance-report` 被 `and-discard` 用作候选来源：`discard-standards.md` §二 认**标题「worktree 环境治理报告」+「环境看管规范版本」行**定位文件，§三 `[必须] 从报告「保留 / 待合并 / 异常」等节中取未合并对象`。

现存结构问题（观测）：治理报告实测最长行 **495 字符**（10 个会话 id 挤在一格）；主表行键为 `change/对象`、会话仅以「活跃/闲置」一 bit 呈现；长绝对路径与不可读 `ses_…` id 在主表反复出现。可行矩阵见 `proposal.md - Why`。

## Goals / Non-Goals

**Goals:**

- 报告主表**收窄可扫**：结论先行 + 短把手 + 会话为锚。
- 人在总览能直接**看到会话**，并把 worktree/branch 映射回自己开的对话。
- **不解构**报告的交接能力：机器字段与候选接口保持可用。

**Non-Goals:**

- 不改 `worktree_merge_check.py` 的解析逻辑（`失败：` / `未执行`）。
- 不改 header markers 之外的 `and-discard` 报告定位方式（标题/版本行保留）。
- 不处理历史报告（既有报告不回填）。
- 不改动报告落点/文件名/分两次写（总览先落、结果补落）等既有约定。

## Decisions

### D1：报告 = 人读层 + 契约层（双面结构）

报告分区：**人读层**（可自由重排）+ **契约层**（稳定小节/字段）。理由：满足"方便看"的同时不契约漂移。备选"只做缩路径"（不动结构）被否——它救不了"锚点不是人 / 会话不可见"。

### D2：总览行键 = 会话

总览一行一会话，列为 `worktree | branch | changes | 状态 | 处置`。理由：会话是人的抓手；实测非 master worktree 与会话已近 1:1（每个迭代 worktree 恰 1 会话），master 的 N:1 在会话为锚下自然表示为**多行共享 `worktree=master`**。备选"锚=worktree"被否——它正是"会话不可见"的成因。

### D3：短把手 + 图例

worktree/目录用短把手（`M` = master，`W1/W2…` = 迭代 worktree），完整路径只在**图例**出现一次；会话展示为 `ses_… 「title」`。理由：消 495 字符行。备选 `basename` 单用被否（重名/歧义）。

### D4：契约稳定化——冻结字段 + discard 改读稳定小节

- 冻结：`test-report` 的 `失败：<数字>`、`未执行`/`未跑`/`not executed` 标记；`governance-report` 标题与「环境看管规范版本」行。
- 新增**稳定小节**（在模板中固化）：治理报告 `## 候选对象（未合并）` 汇总所有未合并 master 的对象（worktree/branch/session，含类型、change、原因）。`and-discard` §三 的候选来源由"读 保留/待合并/异常 散文节"改为"读该稳定小节"。理由：让接口不依赖展示层，人读层以后可自由改。

### D5：三份模板差异处理

- `governance-report`：改动最大（双面 + 会话锚 + 残区 + 稳定候选小节）。
- `integration-report`：无机器消费者，按同一风格重构（要点 + 窄表）。
- `test-report`：本身已简洁可读，**保持结构**，仅对齐头部风格；机器字段一字不动。

## Risks / Trade-offs

- [人工按旧列名阅读的习惯被打断] → 属预期 BREAKING；在模板"填写规则"注明新列语义。
- [不再有固定的「保留/待合并/异常」节，discard 依赖漂移] → 以 D4 的稳定小节替代，并同步 `discard-standards.md` §二/§三/§六；`tasks` 显式列出该同步项。
- [master 会话多，会话锚导致行膨胀] → 允许 master 会话折叠为一行摘要（`master 会话 ×N`）并在明细展开。
- [短把手需自洽] → 图例随**每份报告**自带（快照自洽），不复用跨报告编号。
- [模板是唯一权威，改模板牵动 3 份 references] → `tasks` 列全量受影响文件，收尾核 `and update` 副本一致。

## Migration Plan

无数据/接口迁移，纯文本改动：

1. 改三份模板 → 同步三份 references 的结构指针与候选口径。
2. 收尾经 `and update` 刷新 `.opencode/skills/**` 副本，跑 `check_skill_copy_sync`。
3. 回滚策略：git revert 本 change 提交即可（无运行时副作用）。
4. 历史报告不处理（用户已定）。

## Open Questions

- 短把手编号方案（`W#` / `M`）是否可接受，或改用其它稳定短名。
- master 会话在总览默认折叠还是默认展开（明细始终可查）。
- 稳定小节 `## 候选对象（未合并）` 是否要并入"异常/卡死"对象（discard 目前只取未合并）。
