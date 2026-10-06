# Design

## Context

见 `proposal.md` - Why（动机不复述）。需对齐的既有事实（已核对）：

- 各运维 skill 的 spec 是**采用声明 + 指针**（requirement 文本明确"不复述行为正文"），门禁判据正文在 skill 的 `references/` 与 `skills/_shared/` 引擎里。
- 现行硬拦有两处：`and-verify` 前置门禁（读 `worktree_merge_check.py` 的 `task_completeness`，"未全勾 → 停"）与 `and-integrate` 归档门控（读 `inventory.changes[].status`，"in-progress → 禁归档"）。
- `openspec` 不区分任务阶段：`utils/task-progress.js` 全量解析 checkbox；`core/archive.js` 的未完成检查是**软**的（`-y` 时警告后继续）。故硬拦全来自我们。
- 治理判定 `worktree_classify.py` 现为"双信号模型"（git 管代码、闲置管会话），但 **change in-progress 是一元硬门控**：已合并+干净的分支只要 change 为 in-progress 就 `keep`，永不回收。
- 仓库历史：多个 archive change 带未勾的"归档后确认"任务归档成功（`-y` 越过了 openspec 的软检查）。

## Goals / Non-Goals

**Goals:**
- 消除门禁僵局：未完成任务不再机械硬停，改为**列出 + 人判**。
- 消除回收僵局：已合并分支在 change 名义未完成时，凭"会话闲置"信号仍可 `recycle`。
- 不引入机制性负担：不改 `tasks` 格式、不动 openspec、不区分任务阶段。

**Non-Goals:**
- 不改分支模型（不引入 dev）。
- 不做 skill 改名。
- 不改判定引擎的既有信号定义（git / 会话），只调"组合方式"。

## Decisions

### D1: 门禁从"硬拦"改"列出 + 人判"（方式甲）

工具/引擎**保持如实报数**（`worktree_merge_check` 输出 `task_completeness`，但"未完成"不再直接置 `allowed=false`）；**是否阻断由 SKILL 层判定**：`and-verify` 前置门禁与 `and-integrate` 归档门控在"有未完成任务"时 → 列出清单 + 请人判（apply 没做完=停 / archive 阶段=放行），并**将人判结论留痕**（写入验证报告 / 治理报告对应区）。

理由：职责更清（引擎管"事实"、SKILL 管"决策"）；"人判"要求有记录，避免静默放行。
Alternatives：方式乙把判据直接塞进引擎（未完成不算 blocked）——把"决策"混进"事实"，否。

### D2: 归档组任务 = `openspec archive` 通过即达成

不要求归档组任务被逐个勾选；`and-integrate` 执行 `openspec archive <change> -y`（本就如此），**归档成功即视为归档组任务达成**，在报告注明。

理由：openspec 对未完成任务只警告（`-y` 继续）；归档组任务（如"归档后确认主 spec 已合并"）的结论本就由归档动作产生，无需人工再勾。

### D3: 治理处置复合化——会话信号并入 change 门控

`worktree_classify` 对"**已合并 master + 工作区干净 + change in-progress**"增加会话维度：

```
会话活跃      → keep（可能仍在做，保留沙箱与分支）
会话闲置(>session_idle_days) / 无会话 → recycle（删沙箱+会话，保留分支）
```

理由：git 已表明代码在 master（无未合并工作），会话闲置表明无在飞活动；两信号共同支持"回收沙箱"，同时**保留分支**以防续做（保守）。
Alternatives：`cleanup` 连分支一起删——对"名义未完成"的 change 不必破坏分支，否。

### D4: 不动 tasks / openspec / 分支 / 任务阶段

不引入任务阶段标记，不要求 openspec 区分阶段；"哪条算 archive 阶段"由**人判**（D1）。分支模型沿用 feature→master。

理由：openspec 无任务阶段概念，机制化区分需自造标记且与 openspec 计数口径冲突；人判是最轻且与仓库"出口由人拍板"一致的做法。

### D5: 本 change 声明 `skip_specs`

各运维 skill 的 spec 是采用声明 + 指针，不复述行为正文；本 change 只改 `references/`、共享引擎与契约，无 spec 级行为变更。`.openspec.yaml` 置 `skip_specs: true`（与 `fix-integrate-closeout-order` 等先例一致）。

## Risks / Trade-offs

- [人判退化为静默放行] → 强制"人判结论留痕"（写入报告），评审以"报告是否有放行/停止理由"为检查点。
- [回收掉"其实还在做"的沙箱] → 复合判定要求**同时**满足"已合并+干净"与"会话闲置"，且只 `recycle`（保留分支），破坏面最小。
- [入库口径与 openspec 状态不一致] → 明确：本判定是**我们的处置口径**，openspec 状态仅作输入之一；不改 openspec，不追求二者等同。
- [镜像漂移] → 以 `skills/` 为源同步 `.opencode/skills/`。

## Migration Plan

1. `worktree_merge_check.py`：完成度只报数（去 `task_completeness>0` 直接 blocked）。
2. `worktree_classify.py`：加"已合并+干净+in-progress+会话闲置 → recycle"复合格；`classify-contract.md` 同步。
3. `and-verify` / `and-integrate` 的 `SKILL.md` + `references/`：门禁改"列 + 人判"，归档组任务达成口径。
4. `docs/ops-skills-manual.md` 停止纪律措辞（如涉及）。
5. 同步 `.opencode/skills/` 镜像。

Rollback：还原上述文件；无数据迁移。
