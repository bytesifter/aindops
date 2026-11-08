# 迭代需求：align-recycle-entry-contract

> 本迭代是上游迭代 `add-reclaim-reference-and-evidence` 承接表（§三）的 **andops 本仓行**落地：`deploy/deploy.sh` 的 `verb_recycle` 按 `norms/AGENTS-deploy.md` §3.2 四步判据重写，契约测试断言同步。判据正文唯一权威为 `norms/AGENTS-deploy.md` §3.2，本文件 [禁止] 复制判据正文（`norms/AGENTS-docs.md` §1.8 迭代三方案齐备与对齐）。
> 上游需求（R1-R6）与四条反例自检见 `dev-notes/requirements/add-reclaim-reference-and-evidence/README.md`（指针，不复制）。
> 本文件是**迭代层需求文档（权威）**（`norms/AGENTS-docs.md` §1.8）；openspec change `align-recycle-entry-contract` 引用本文档。
> 最后更新：2026-11-05

## 一、需求清单

| # | 需求 | 优先级 | 判据摘要 |
|---|------|--------|----------|
| R-1 | `verb_recycle` 机制骨架按 §3.2 四步在位 | 高 | 运行态取目标（删 `ns` 前读）→ 本机集群引用快照（覆盖全部会发起拉取的负载声明、排除目标 `ns`、取不到即全停）→ digest 判据（候选 ∩ 快照）→ 四态报告；逐条判据 [必须] 依 `norms/AGENTS-deploy.md` §3.2 四步（指针判定，本文件不复制） |
| R-2 | 幂等重入语义保持 | 中 | 「已不存在」态 rc=0，重入安全；上游承接是行为收紧，不改变入口幂等承诺（`norms/AGENTS-deploy.md` §三 recycle） |
| R-3 | 退出码聚合（规范非零底线内的可诊断分档） | 中 | 删除失败 → rc=1；快照采集失败全停 → rc=2（与删除失败区分，便于诊断）；其余（含仍被引用 / 空候选）→ rc=0。规范只要求非零（§3.2 四步第 4 步），分档属实现自由度 |
| R-4 | 契约测试离线确定 + 断言同步 | 高 | 假 `kubectl` 桩场景矩阵（五场景）离线可跑；清除测试内 `recycle` 调用的 `|| true` 前置；「删除失败非零」新断言替换旧「恒 rc=0」断言（旧断言在新规范下反向卡住修复） |
| R-5 | 机器读面 `--json` | 中 | 四态报告 JSON 分支，与入口既有 AM_JSON 约定同构（`check` 动词形态），含逐项状态与聚合退出码 |
| R-6 | 入口契约文档同步 | 低 | `deploy/README.md` 的 recycle 承诺行改四态口径，与实现行为逐条一致 |

## 二、上游承接对应

> 上游承接表全表：`dev-notes/requirements/add-reclaim-reference-and-evidence/README.md` §三（三行：myagent / mynewapi / andops）；本文件只对应 **andops 行**，其余两行由各仓自建 change 承接（不属本迭代范围）。

| 上游行 | 本迭代承接 | BREAKING |
|--------|-----------|----------|
| `andops`（本仓）：`deploy/deploy.sh` 的 `verb_recycle`（现无快照、无四态、带 `\|\| true`）；同步 `deploy/tests/entry-contract.test.sh` 的幂等断言——新规范下「删除失败」须非零退出，旧断言会反向卡住修复 | R-1-R-6 全部 | 是 |

## 三、非目标

- 不改其他动词（build / up / check / test / smoke）；不改动词集与参数面。
- 不做 `prune`（本仓入口无该动词；若未来加，判据直接引用 §3.2 prune 三条，另议）。
- 不动 myagent / mynewapi 两仓（各仓自建 change，本仓实现即其范本）。
- 不规定 registry API 细节超出本仓所需（§3.2 明文查询方式不在约束内）；不做跨机共享 registry 场景（§3.2 已命名缺口）。

## 四、引用关系

- 判据唯一权威：`norms/AGENTS-deploy.md` §3.2（四步 / digest 单位 / 快照全停 / 本机集群边界）。
- 上游需求与反例自检：`dev-notes/requirements/add-reclaim-reference-and-evidence/README.md`（R1-R6 + §二）。
- 技术方案：`dev-notes/proposals/align-recycle-entry-contract/README.md`；测试方案：`dev-notes/test-plans/align-recycle-entry-contract/README.md`。
- 同族既有口径（不复述、不冲突）：`skills/_shared/references/safety-redlines.md` §三「删除终态四项核查」（skill 侧删除，非入口动词）。
