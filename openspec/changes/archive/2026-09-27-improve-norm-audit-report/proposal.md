## Why

`audit-norms` 的报告当前只输出一份扁平的 finding 列表（每条 `文件:行 / 事实 / 依据 / 类型`），实测后用户反馈：**看不出来哪些通过、哪些没通过，也不分轻重**。根因在 `norm-audit` 的报告契约：

- 只要求「按维度分组列出问题」，**没有判定态**——没有 PASS/FAIL 总览，无法一眼扫读。
- 没有**报告准入**——确证违规、语义存疑、通用项信息混在同一份清单里，信噪比低。
- `norm-audit` 是四个审计 skill 中**唯一没有判定态词表**的（`openspec-upstream-audit` 有 通过/缺失/偏差，`implementation-audit` 有 自洽/空头设计/无依据/跑偏），横向不一致。

## What Changes

- **报告结构升级**：`audit-norms` 报告由「扁平清单」改为「一行结论 + 八维度判定板 + 三分区（确证问题 / 待人工确认 / 信息·通用项）」。
- **引入判定态词表**：维度结论枚举为 `通过 / 不通过 / 待确认 / 未验证 / 不适用`，由各维度确定性结果与语义 finding 汇总（rollup）得到。
- **引入证据强度标注**：每条 finding 标 `确定性 / 语义·明确 / 语义·存疑 / 未验证`，其中「语义·存疑」独立成区并须附存疑理由。
- **报告准入（防噪）**：确证区只收「能引到一条直接覆盖该情形的规范条款」的项；通用项独立成区并显式标「非不合规」；每个维度 MUST 出一行状态（即便「通过」）。
- **边界声明**：判定态（合规状态）与证据强度（证据属性）SHALL 显式声明为**非严重度/优先级分级**，维持 `norm-audit` 既有禁令。
- **非目标（Non-Goals）**：不引入危害分级（规范模态轴/工具自有透镜留后续）；不改其他审计 skill 的报告；不改 `AGENTS-*.md` 规范文本。

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

- `norm-audit`: 报告需求由「逐维度问题清单」扩展为「判定板 + 判定态 + 证据强度 + 三分区报告准入」；维持只读、依规范正文、不发明严重度分级的既有约束。

## Impact

- 修改：`skills/audit-norms/SKILL.md`（八维度表与工作流 Step 3 报告口径）
- 修改：`skills/audit-norms/references/audit-dimensions.md`（「报告口径」重写为判定板 + 三分区 + 词表）
- 修改主 spec（delta）：`openspec/specs/norm-audit/spec.md`
- 不改规范文本（`AGENTS-*.md`），不改其他审计 skill，不改 `.githooks/check-spec-consistency.sh`
