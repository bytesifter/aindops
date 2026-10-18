# Proposal

## Why

`and-qualify` 的准出闭环回答的是「**程序跑起来，行为符合预期吗**」——分层测试 + `and-admit` 侧 G3 的「测试计划承诺 → 测试报告兑现」。它不回答另一个问题：「**change 声明的需求，有没有对应的实施物**」。

这个空洞在**删除 / 改名需求**上最尖锐：change 声明某需求 REMOVED 后，代码里的旧行为是否真的消失，全仓没有任何 skill 检查。这是**唯二**没有别的手段覆盖的判据块（另一块 RENAMED 行为漂移同样无主）：

- `and-openspec-upstream-audit` 查的是 change **vs 上游设计**，且发生在 **propose** 时；
- `and-implementation-audit` 明确把「openspec change 的 diff 落地」划为边界之外；
- 准出侧的完整性前置门禁只判 **tasks 勾选**，不判需求与代码的对应。

后果：REMOVED 需求的残留实现会一路合并进 master 并归档，事后无痕、无据可查。

为何现在：openspec 自带 `/opsx-verify` 已经具备这套判据（对 REMOVED 需求反向查残留、对 RENAMED 查行为是否偷改，并给出 `<file>:<lines>` 证据），但它的形态是 **advisory + 只读 + 按需**——没人主动跑就没有结论，跑出的结论也没有任何环节消费。**判据已存在，缺的是闭环位置。**

## What Changes

- **准出闭环新增一步「change↔代码一致性核对」**：位置固定在**同步主干 + 冲突解决之后、部署之前**。选此处是因为它才满足「核对对象 = 最终要合并的内容」（同步主干前代码尚未定型，核对结论会随合并立刻失效），且尚未付出部署成本。
- **入参由已有的前置门禁喂入**：核对对象 = 前置门禁已判定的「分支携带的 changes」列表；由宿主逐个喂给核对过程，**不允许**在核对内部交互式选择 change。
- **判定按证据强度分档**（不做全量 CRITICAL 拦截）：
  - **停**（目标塌）：CRITICAL 且报告**引用了具体 `<file>:<lines>`** —— 人打开该位置即可判真假。对应 REMOVED 需求残留实现。
  - **记账继续**：其余 finding，包括无位置的「需求未找到」这类启发式结论（关键词未命中可能只是命名不同或实现拆到别处，无位置即无法复核）。
  - **不适用**：change 列表为空 —— 记「未执行」并继续，**不是**阻塞。
- **档位差异**（沿用既有 `profile`，不新增入参）：`delivery` = 上述判定；`smoke` = 照跑但不停的档位差，全部 finding 记账继续。
- **产物**：一份核对报告，落 `dev-notes/test-reports/<feature>/`，随准出产物提交推送；**显式声明不作为 `and-admit` 合并门禁 G3 的输入**（G3 只认三层报告）。
- **停止语义**：与其他停下条件同型 —— 停 + 报告 + 不推分支 + 交人消解；消解后重跑整个准出。

**非目标（Non-goals）**：

- 不改 `and-admit`：准入侧不消费本报告，也不新增第二道核对。
- 不改 `norms/`：不给 openspec-verify 阶段挂钩子（本 change 走**嵌入**而非**钩子**模型）；`norms/AGENTS-test.md` §一「声明与实际的一致性归外部审计（只读、按需）与 §4.2 归档一致性检查」的归口句**不修订**——该族本就含必经成员（§4.2），本 change 只是让准出核对成为该族的又一成员，不构成冲突。此边界为**显式决策**，见 design.md。
- 不新增共享脚本：判定发生在核对自己的同一次会话内，报告即读即判。
- 不改写 `/opsx-verify` 自身行为（不 fork 上游 skill）。

## Capabilities

### New Capabilities

- 无。

### Modified Capabilities

- `and-qualify`: 新增 requirement「change↔代码一致性核对」——准出闭环在同步主干与冲突解决之后 SHALL 执行一次 change 声明与代码的一致性核对，按 CRITICAL 的证据强度判定「停 / 记账继续」；核对报告 SHALL 作为准出产物随分支提交，且 SHALL NOT 作为 `and-admit` 合并门禁的输入。

## Impact

- `skills/and-qualify/SKILL.md`：义务列表新增一条条件性义务；停止纪律新增一条停下条件。
- `skills/and-qualify/references/verify-standards.md`：§三 闭环步骤插入核对步；§六 报告体例新增第四份报告；档位表新增一行。
- `openspec/specs/and-qualify/spec.md`：合同级 delta（行为正文细则仍留在 skill 内部，不产生 delta）。
- 无代码 / API / 依赖 / 数据模型变更；不改共享脚本。
- **依赖在飞 change**：`feature/fix-qualify-completeness-gate-determinacy`（已改 `worktree_branch_changes.py` 至三态输出）与本 change 触及同一批文件（`verify-standards.md`、`SKILL.md`）。本 change 只消费其中的「change 名列表」部分，**不受三态改造影响**，但 **apply 顺序上建议其先落地**以避免同文件冲突。详见 design.md。
