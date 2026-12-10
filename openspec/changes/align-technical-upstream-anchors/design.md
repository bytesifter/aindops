# Design

## Context

`docs/technical/*/README.md` 的「决策摘要」以一行「上游锚」引用 `docs/architecture/system-model.md` 的节；锚点是细化链（愿景 → 架构 → 技术方案 → change）的定位依据。两处锚句在 2026-11 命名收敛后未同步：§7 标题从 `carrier` 改为「承载形态」，且 §3 新增「[禁止] 把引擎 / 声明面 / 规范 / 契约称作载体」；`norm-ownership` 引用的 §10 与四层演化无关。

## Goals / Non-Goals

**Goals:**

- 两处上游锚指到现行节标题与真正承载该结论的文档。
- 锚句不再复述与上层禁令相冲的旧说法（`carrier`）。
- `check_docs.py` 0 finding；BOM 0。

**Non-Goals:**

- 不改 `system-model.md` / `compatibility.md` 正文（它们已是权威）。
- 不重写两篇技术方案的决策摘要或论证链。
- 不做全仓上游锚巡检（其它文档下一轮按需）。

## Decisions

### D1 shared-engine 锚 §7 现行标题 + 机制部分表述

`system-model.md` §3 把三部分拆分定义为「skill / 机制 / 判据」，并明定「载体」是 §2 的正式术语（skill / entry / CLI），引擎属于「机制部分」。锚句改为「§7「mode / contract / 承载形态」（引擎属「机制部分」的承载形态，[禁止] 称其为「载体」）」——既指对标题，又不把旧 term 带回来。

### D2 norm-ownership 四层演化改指 compatibility §7

`system-model.md` §10 讲 1.2 对象线 → 1.3 活动环，不是规范层演化；`compatibility.md` §7「版本策略」明确记「规范层模型 3.x 迁移（BREAKING）：层名 core / flow / team / project，business 与默认值层退役」。锚句拆成两个指针：§2 保留（规范归属 = 坐标系一维），四层演化改 `compatibility.md` §7。

### D3 页脚按内容变更日刷

两文件今日有内容改动，`最后更新` 刷 2026-12-10；版本语义是产品版本，保持 1.3.0（`AGENTS-docs.md` §1.4）。

## Risks / Trade-offs

- **锚句仍是散文**：`check_docs.py` 只能校验链接可达，不能校验「节标题是否对得上」；本 change 以人工核对为准，后续可由 `aind-design-audit` 再校。
- **§10 指针彻底移除**：`system-model.md` §10 与 1.2 的关系仍是架构上下文，但不再是四层演化的依据；若后续有人从 norm-ownership 找 1.2 版本线，会走 compatibility §7——语义更准。
