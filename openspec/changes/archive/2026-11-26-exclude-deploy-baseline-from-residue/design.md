# Design

## Context

- 引擎判据：`norms/core/classify-contract.md` 判定顺序第 1 条「执行入口（is_master）→ 干净 `keep`；脏 → `solidify`」，即**处置侧已经排除** master。
- 报告侧：`norms/flow/governance-standards.md`「审计（只读）」条按「分支已合并 master + 工作区干净 + change 非 in-progress（或孤儿已合并）」筛对象，**没有写执行入口排除**；`skills/_shared/templates/governance-report.md` 的残区表只有「对象 / 尖端 SHA / 归属 / 处置」四列，读者无法据此判断某行是否本就该被排除。
- 历史证据：`dev-notes/governance/20261118-093255/report.md` 的「已合并载体残留（无主）」含 `/root/.andops/worktrees/andops/master`。

## Goals / Non-Goals

**Goals:**

- 报告任何候选/残留小节都不出现执行入口（部署基准 `master`）。
- 排除规则在规范与模板两处都写死，读者与下一轮执行者无需再「二次纠正」。

**Non-Goals:**

- 不改动 `worktree_classify.py` 的处置判据（已有 `is_master → keep`）。
- 不改 `and-feature-discard` 的候选读取流程（六个稳定小节名称与列语义不动）。
- 不回改历史治理报告（冻结件只留索引指针）。

## Decisions

### D1 判据落流程层标准，不落 skill references

`norms/flow/governance-standards.md` 是环境看管标准的唯一权威（`AGENTS.md` §2.3），skill 侧只有指针文件。改权威处，skill 指针自动跟随；若改 skill 侧会违反「[禁止] 复述正文」与 §六.7。

### D2 排除写成「不成行」，不是「保留并标注」

`and-feature-discard` 以六个稳定小节为候选来源，按名取候选、不读散文。若把 master 留在表里并标「保留」，它仍会进候选面并被逐对象授权流程处理一次。只有**不成行**才能让候选面干净；排除原因写进模板脚注（读者面），不进交接面。

### D3 模板脚注做第二道保险

报告是 AI 产出的，判据句可能被下一轮误读。模板残区表的脚注是渲染层固定结构，写在那里能跨轮生效，且不改变列语义。

## Risks / Trade-offs

- [Risk] 若某轮报告绕过标准、直接从盘点 JSON 取 worktree 列表渲染，仍可能列出 master → Mitigation：验收用报告小节 grep `is_master` / `/worktrees/andops/master` 零命中；下轮 tidy 实跑复核一次。
- [Risk] 有人把「执行入口」误解为「当前会话所在的工作树」（feature 树也算入口）→ Mitigation：判据只认 `is_master=true`（即 checkout 在 master 的那棵），feature 树照常进残留审计。

## Migration Plan

纯文档改动，无数据迁移、无回滚需求。历史报告不回溯修改。
