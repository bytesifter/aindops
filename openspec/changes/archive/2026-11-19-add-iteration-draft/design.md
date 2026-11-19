# Design

## Context

见 `proposal.md` - Why。设计侧三个事实：

1. 三件套模板已存在（`skills/_shared/templates/dev-notes/requirements.md` / `design.md` / `test-plan.md`），且 `docs_triad` 门禁只认骨架 fence 的二级标题集合与 `test-stances` 表态段。
2. 迭代目录与页脚声明制已定（`norms/AGENTS-docs.md` §1.8）：`dev-notes/feature/<YYYY.MM.DD>-<feat_dir>/`，页脚含批次 / change 清单 / 内容面 / 分支。
3. `and-feature-qualify` 已有三件套门禁，但**没有生产者**；D-13 建议「能力化起草 + 准出前置钩子」，推荐 C。

## Goals / Non-Goals

**Goals：**

- 从 change 工件与 diff 派生三件套**草案**，结构与模板逐节对齐；
- 分层表态留给人：起草只写 `stance` 槽位说明，不替人填 `needed` / `not_needed`；
- 草案落点就是迭代目录，写完即可被 `docs_triad` 读取。

**Non-Goals：**

- 不修改 `and-feature-qualify` 的义务（不挂钩子，避免跨 skill 依赖）；
- 不覆盖已存在的三件套（存在即报 diff，不静默重写）；
- 不生成测试证据、不评分、不登记台账。

## Decisions

### D1 能力，不是流程

| mode | 类型 | 线 | 路径 | 终态 | 门 | 契约 |
|---|---|---|---|---|---|---|
| `draft` | 能力 | 知识 | observe→assess→prepare | — | — | report |

理由：产物是「草案 + 报告」，没有终态与放行门；人的确认是 mode 内部的唯一停点，不是 gate。

### D2 草案不覆盖

迭代目录已有三件套时：读取现有内容 → 产出「建议增补 / 冲突」报告，[禁止] 覆盖写入；只有文件缺失时才创建。

### D3 不挂钩子（本轮）

`and-feature-qualify` 的既有三件套门禁不动；本 change 只在 README 的「说明」段推荐「先跑 draft 再准出」。理由：跨 skill 义务改动会扩大 blast radius，且 D-13 的 C 方案分两步落地。

### D4 命名与位置

- skill 名 `and-iteration-draft`（对象 `iteration` + 动作 `draft`）；
- 分析与草案落点：`dev-notes/feature/<迭代>/`（三件套）+ `dev-notes/analysis/<日期>-iteration-draft/report.md`（派生依据与冲突报告）。

## Risks / Trade-offs

- **草案与 change 工件漂移**：以 change 的 proposal/design/tasks 为唯一底稿，草案只做「翻译」不做「再创作」；冲突写进报告。
- **代人选表态**：明文 [禁止] 预填 `stance`，只列「需要人确认的三行」。
- **选错迭代**：起稿前必须解析出唯一迭代目录；解析失败即停，不猜。
