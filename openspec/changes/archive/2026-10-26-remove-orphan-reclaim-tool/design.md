# Design

## Context

`scripts/opencode-orphan-reclaim/` 是已终结的一次性补救工具（动机见 proposal.md Why）。当前状态：能力已融合 `and-env-tidy` 链路（`governance-standards.md` §四 + `safety-redlines.md` §三 + `worktree_classify.py`），引用面全绿（`skills/` 与 `openspec/specs/` 零引用，全仓 grep 27 处命中已全部归类），无在飞 change 冲突。上游关系：该工具由已归档 change `fix-worktree-orphan-residue` 产出，删除依据之一是 `dev-notes/analysis/ai-native-practice/README.md` 演化债表第 5 行的审计结论。

## Goals / Non-Goals

**Goals:**

- 移除工具本体及其配套引用（gitignore 规则、演化债表条目），消除一项 harness 深耦合演化债
- 保留完整证据链：该工具的历史运行报告与验证结论原样留存

**Non-Goals:**

- 不修改任何 skill 行为（`skills/` 下零改动；孤儿记录对账能力不受影响）
- 不改写任何历史证据（治理报告 / 测试报告中的历史提及一律保留）
- 不把「停服务窗口」机制反向吸收进治理标准（见 Decisions 3）

## Decisions

1. **直接删除，而非「退役标注保留」或迁移归档**
   - 备选 A（README 头部加「已退役」注记保留）：保留一个零需求、持续 rot 的一次性工具，违背「一次性产物用后即清」的收敛方向；
   - 备选 B（迁移到 dev-notes 归档）：git 历史已是永久归档（`git log --follow` 可完整回溯 3 个文件任意版本），物理迁移不增加信息量、只增加检索噪音。
   - 选择直接删除：证据链（历史报告）与本体（git 历史）双留存，盘上零残留。

2. **证据快照不改写**
   - `dev-notes/governance/*.md`（约 13 个报告提及该工具）与 `dev-notes/test-reports/fix-worktree-orphan-residue/` 是当时治理 / 验证结论的快照；改写证据破坏留痕原则。演化债表（`ai-native-practice/README.md`）是**活文档**，逐行摘除脚本项（该行捆三项 harness 深耦合，另两项仍在，不整行删）。

3. **「停服务窗口」知识不反哺治理标准，随工具一并退场**
   - 备选：把停服务 → rmdir → 起服务写进 `governance-standards.md` 作锁死空壳的最后手段。放弃：六轮治理实证零需求（占用空壳均经「下轮重试 → 会话回收后解锁」收敛），为一个未复现场景扩大 skill 破坏面（停服务波及所有会话）不值；且 `inventory-contract.md` 已记载 loaded location 持句柄契约，机制知识未丢失。

## Risks / Trade-offs

- [「目录被锁」精确语义未完全搞清（服务 loaded location 句柄 vs 会话进程占用），删除后失去强制解锁的应急工具] → 既有实证：占用空壳从未出现循环无法收敛的案例；若未来真出现，从 git 历史恢复本工具是单命令操作（`git checkout <rev> -- scripts/opencode-orphan-reclaim/`）。
- [误删证据文件] → tasks 中显式列出「不动清单」，收口前 `git status` 核对改动面仅含本变更声明的 3 处。

## Migration Plan

单 worktree 内完成，无部署 / 数据迁移。回滚策略：整 change 为一组原子文件操作，`git revert` 对应提交即可完整恢复。
