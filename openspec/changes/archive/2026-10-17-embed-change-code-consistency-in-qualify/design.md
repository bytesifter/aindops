# Design

## Context

动机见 `proposal.md` — Why。以下是塑造本方案、且不能从提案推出的现状与约束：

- **准出闭环的既有步骤序列**（`skills/and-qualify/references/verify-standards.md` §三）：固化 → 同步主干 → 冲突解决 → 推送 → 检出+部署 → 测试 → 报告 → 提交并推送。序列中「同步主干」先于一切验证，理由是让**验证对象 = 最终要合并的内容**。
- **前置门禁已产出核对所需的入参**：`skills/_shared/worktree_branch_changes.py` 输出分支携带的 changes（命名匹配 ∪ 相对 master 的 diff 派生）。
- **上游判据已存在但无闭环位置**：openspec 1.14.0 自带 skill `/opsx-verify`（部署到 `.opencode/skills/`，非本项目资产）。它是 **advisory**（"Verification is advisory."）、只读、按需触发，且明确声明归档保有自身检查。其判据形态：对 REMOVED 需求**反向**查残留实现、对 RENAMED 查行为是否被偷改，并在建议里给出 `<file>:<lines>`。
- **档位机制**：`and-qualify` 已有入参 `profile`（`delivery` / `smoke`），定义为「验收档」，且既定边界是 `smoke` **只放宽证据强度、[禁止] 放宽安全红线**。
- **判定分层依据**：`skills/_shared/references/base-definition.md` §二 列四项不变量并要求配确定性校验；`norms/AGENTS-skill.md` §四 要求每条 `[必须]` / `[禁止]` 能回答守护哪条不变量 / 安全红线，答不出即为**手段**、必须降级。

## Goals / Non-Goals

**Goals:**

- 让「REMOVED 需求残留实现」这类**当前全仓无主**的判据，在准出环节可被拦下。
- 复用上游已有判据，不 fork、不改写 `/opsx-verify`。
- 与既有档位机制同轴（不新增入参），与既有停下语义同型（不引入新处置）。

**Non-Goals:**

- 不在准入侧（`and-admit`）设第二道核对，也不让其消费本报告。
- 不给 openspec-verify 阶段挂 AndOps 钩子（走**嵌入**而非**钩子**模型）。
- 不修订任何 `norms/` 正文。
- 不新增共享脚本。
- 不解决 RENAMED 行为漂移的漏检（默认不停，见 D3）。

## Decisions

### D1 位置：冲突解决之后、部署之前

核对对象必须是**最终要合并的内容**，而代码的定型点是「同步主干 + 冲突解决」完成之时；在其之前核对，结论会随合并立刻失效。放在部署之后则白付部署成本。

- 备选：挂在**前置门禁旁** —— 否决，此时尚未 merge master，看到的是过期代码。
- 备选：并入**第 7 步「报告」** —— 否决，核对将晚于部署，且报告需跨步骤传递。

### D2 入参来源：前置门禁已判定的 change 列表

`/opsx-verify` 自身的第 1 步是**交互式**选择 change（歧义时提示用户），与 `and-qualify` 的「AI 自主执行」定位冲突。必须由宿主逐个喂入，且入参直接复用前置门禁的判定结果，避免与门禁口径分叉。

- 备选：让核对自行 `openspec list` 选取 —— 否决，引入交互且产生第二套「携带哪些 change」的口径。

### D3 判定按**证据强度**分档，而非按 CRITICAL 分级

上游 CRITICAL 混着两类：一类**引用了具体 `<file>:<lines>`**（人打开该位置即可判真假，对应 REMOVED 残留）；一类**无任何位置**，只是「关键词未命中」（可能仅命名不同或实现拆到别处，无从复核）。全量 CRITICAL 停下会把不可复核的推测变成每次都要人做的二次调查。

- 判据：**报告中该 finding 是否引用了 `<file>:<lines>`**。
- 备选：**全量 CRITICAL 停下** —— 否决，假阳率高且无法复核。
- 备选：**只记账、不停** —— 否决，失去唯一无主判据块的意义。

### D4 档位复用既有 `profile`，不新增入参

`profile` 的定义本就是「证据强度档」，而核对严格度**同轴**（纯只读，与安全红线无关）。新增第二个入参会让参数空间相乘、职责重叠。

| `profile` | 核对行为 |
|-----------|---------|
| `delivery` | 照 D3 判定：带位置的 CRITICAL 停下 |
| `smoke` | 照跑核对，全部 finding 记账继续 |

`smoke` **仍执行核对**（不停下），依据是档位边界：`smoke` 只能放宽证据强度，[禁止] 跳过步骤。「不跑」只由三态中的**「不适用」**承载，其唯一站得住的理由是「无关联 change」。

- 备选：新增 `verify=strict|loose` 入参 —— 否决，与 `profile` 同轴却并列，违反「一轴一档」。

### D5 停下语义与既有停下条件同型

`and-qualify` §七 的既有停下均为「停 + 报告 + 交人消解」（如语义冲突：停下、给建议、[禁止] 自动决定解法）。核对停下沿用同型，不引入「AI 自动修」的新处置。

### D6 核对报告不进 `and-admit` G3 门禁

G3 是「测试计划承诺 → 测试报告兑现」，按**层**对齐；核对报告是第四类产物、不是层。机制上 G3 只读 `{layer}-report.md`，本就读不到它；仍**显式声明**不消费，以免后人误接入。

### D7 不新增共享脚本

判定发生在**同一次会话内**（报告刚产出即读即判），且判据是「报告中是否存在引用 `<file>:<lines>` 的 CRITICAL」，AI 直接读取即可。

- 备选：仿 G3 写确定性解析器 —— 否决，当前无消费者（`and-admit` 不消费），属过度设计。
- **缺口记录**：`base-definition.md` §二.4 要求不变量配确定性校验。本核对**不被声明为不变量**，按 `AGENTS-skill.md` §四 的三分法属**流程**（顺序关乎正确），故不适用该条；其停下的可复核性由 D3 的「带位置」判据保证。

### D8 不修订 `norms/AGENTS-test.md` §一 的归口句

§一 把「声明与实际的一致性」归口为「外部审计（只读、按需）与 §4.2 归档一致性检查」。本核对是**只读、必经**——该族本就含必经成员（§4.2 于归档前阻止归档），故不构成冲突，只是族内新增成员未登记。

- 备选：同 change 修订 §一，把准出核对登记为该族第三个成员 —— 否决。修订规范正文属「规范内容变更」，按 `norms/AGENTS-openspec.md` §一 [必须] 走 `skip_specs`，会使整个 change 失去 `and-qualify` 的合同级 delta（该 delta 是本轮的核心产出之一），代价大于收益。登记缺口作为债记录在案（见 Risks）。

### D9 apply 顺序依赖在飞 change

在飞的 `feature/fix-qualify-completeness-gate-determinacy` 改动**同一批文件**（`verify-standards.md`、`SKILL.md`），并把 `worktree_branch_changes.py` 的输出改为三态（complete / incomplete / undecidable）。

本 change 只消费其中的「**change 名列表**」部分，**不受三态改造影响**；但 apply 顺序上建议其先并入 master，以避同文件冲突（两组改动落在不同小节，最坏情况是机械合并）。

## Risks / Trade-offs

- [核对判据为启发式，偶发假阳] → 只让带 `<file>:<lines>` 的 CRITICAL 停下；人打开位置即可判真假，假阳代价降为一次短复核。
- [RENAMED 行为漂移无位置证据，默认不停 → 可能漏检] → 该类只记账、留痕；若后续观测到漏检代价高，再评估纳入（需先解决「无位置」的可复核问题）。
- [上游 `/opsx-verify` 输出为自由 markdown，无稳定判定字段] → 判定锚定「是否引用 `<file>:<lines>`」这一结构性特征，不写死上游措辞；同时在本 change 内约束**核对报告**的体例，使其结论可读、可留痕。
- [上游 openspec 升级会重铺 `.opencode/skills/openspec-*`] → 本 change 不拥有该 skill、只调用，不依赖其版本内字段的具体写法。
- [§一 归口句未登记，形成规范债] → 显式记录；待单独的规范 change 处理，不夹带进本次。
- [`smoke` 档下核对结论无人承接] → 该档下核对仅留痕；因报告随分支推送，准入侧与人事后仍可查。

## Migration Plan

- 单 worktree 内落地，无部署、无数据迁移。
- apply 顺序：建议 `fix-qualify-completeness-gate-determinacy` 先并入 master；若并行推进，则在本 change 准出时于 `verify-standards.md` / `SKILL.md` 上做机械合并。
- 核对报告文件名与结论字段形态在 `references/verify-standards.md` 落地时确定（属体例细节，不影响 spec 与任务分解）。
- 回滚：纯 skill 正文变更，revert 对应提交即可。

## Open Questions

- 经一段真实使用后，是否需要把停下的范围从「REMOVED 残留」扩到 RENAMED 行为漂移？—— 可后置判断，不影响本次的 spec、方案与任务分解。
