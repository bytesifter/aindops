# Proposal：align-recycle-entry-contract

## Why

上游 change `add-reclaim-reference-and-evidence` 已把 `norms/AGENTS-deploy.md` §3.2 的回收判据改严（引用快照排除自身、digest 为判定单位、四态报告、删除失败非零退出），并在其 `proposal.md` :53 与 `tasks.md` 附注两处明文承诺「本仓入口修复另立 change」。现状可直接观测：本仓 `deploy/deploy.sh:546-561` 的 `verb_recycle` 删完 `ns` 即 `return 0`，带 `|| true`，无引用快照、无 digest 判据、无四态报告——旧实现合规于旧规范，但规范已收紧，「命令退出 0」从此不再是回收完成的证据（§3.2 :122 明文禁止）。同时 `deploy/tests/entry-contract.test.sh` 的幂等断言在「吞错也算成功」的旧语境下写成，新规范下「删除失败须非零退出」，旧断言会反向卡住修复。本 change 消除这个规范-实现窗口。

## What Changes

- **`deploy/deploy.sh` 的 `verb_recycle` 按 §3.2 四步重写**：①目标来源 = 运行态且在删除 `ns` 前读取；②引用快照（覆盖所有发起拉取的工作负载声明、排除被回收 `ns` 自身、取不到即全停）；③digest 判据（候选被快照任一引用共享则不删）；④四态报告（已回收 / 已不存在 / 仍被引用 / 删除失败）+ 退出码聚合（存在「删除失败」→ 非零，去 `|| true`）。
- **`deploy/tests/entry-contract.test.sh` 断言同步**：保留幂等重入 rc=0（新规范下「已不存在」态合法）；新增四态报告产出断言、「删除失败 → 非零退出」故障注入用例、快照缺失 → 全停用例；清除前置 `|| true` 依赖。
- **`deploy/README.md` :27 的 recycle 行为承诺行同步**（四态语义与退出码口径）。
- **三方案文档自带**：按 institute-iteration-doc-triad 新契约落 `dev-notes/` 三目录（requirements 已有上游承接表可引，本 change 补齐 proposals 与 test-plans）。
- 无接口变更（动词集、参数面不变），行为收紧标记为 **BREAKING**（承接表既定口径）：`recycle` 在删除失败时不再吞错退出。

## Capabilities

### New Capabilities

（无——本仓按宪法 §六.9 不设能力 spec，本 change 声明 `skip_specs: true`。）

### Modified Capabilities

（无——判据权威在 norms/AGENTS-deploy.md §3.2，已由上游 change 落定，本 change 是实现承接，无 spec 级行为变化。）

## Impact

- `deploy/deploy.sh`（`verb_recycle` 函数重写，其余动词不动）
- `deploy/tests/entry-contract.test.sh`（断言同步 + 新用例）
- `deploy/README.md`（recycle 承诺行）
- `dev-notes/proposals/align-recycle-entry-contract/`、`dev-notes/test-plans/align-recycle-entry-contract/`（新契约三样补齐）
- **不含**：`myagent` / `mynewapi` 两仓的同型入口改造（承接表前两行，各仓自建 change）；`prune` 三条（本仓入口无 `prune` 动词，空镜像清单场景不适用）；新确认闸门与声明面字段（上游 change 非目标延续）
- **依赖顺序**：排在 `align-skill-norm-pointer`、`institute-iteration-doc-triad` 之后实施——本 change 从立项起按新文档契约自备三样，不欠账；判据权威（§3.2）已在本分支落定，无规范依赖缺口
