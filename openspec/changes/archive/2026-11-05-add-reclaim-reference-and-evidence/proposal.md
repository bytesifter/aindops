# Proposal

## Why

`norms/AGENTS-deploy.md` 的 `recycle` / `prune` 只有「做什么」，没有「凭什么算做成」：`recycle` 一行半（§三）、`prune` 一句「清理抓手」（§三）。于是回收结论只能出自**请求已发出**——命令退出 0 即记成功，无法回答两个必须回答的问题：**还有谁在引用这个镜像**、**它是不是真的没了**。

这个缺口在 2026-11-03 的 myagent 会话取证中被具体化，且暴露出四个会直接导致误删或假绿的硬事实：

- **删除单位是 digest，不是 tag**：registry 只能按 manifest digest 删，删一个 digest 会连带删掉所有指向它的 tag。因此「这个 tag 没有引用 → 可删」是不完整判据——同 digest 下另一个有引用的 tag 会被一起删掉。
- **镜像 tag 是项目级共享命名空间**：镜像路径为 `<REGISTRY>/<项目命名空间>/...`，不同分支的 tag 共处同一命名空间；「本分支无引用」不等于「无引用」。
- **引用集含构建期消费者**：registry 内躺着 golang / node / python / nginx 等 base 镜像，它们是 `build` 的 `FROM`，不在任何集群工作负载里。仅以运行态引用作保留集，会删掉 base 镜像，下一次 `build` 直接断在第一步。
- **`prune` 的保留集不可作回收清单**：「registry 全集 − 保留集」式 GC 会把「已 build 未 up」的镜像一并判成孤儿。

体系内也确认为**不对称**而非设计取舍：skill 侧删除动作已有「删除终态四项核查」（`skills/_shared/references/safety-redlines.md` §三），runtime 侧删除一条终态要求都没有。

现状可直接观测：本仓 `deploy/deploy.sh` 的 `verb_recycle` 删完 `ns` 即 `return 0`，带 `|| true`，无快照、无报告——规范不补，这个实现完全合规。

## What Changes

仅修改 `norms/AGENTS-deploy.md` 一个文件：

- **新增 §3.2「回收与清理的判据（recycle / prune）」**：把两条动词的结论来源写成可测规则——
  - 结论 [必须] 出自事后可观测事实，[禁止] 以「请求已发出」「退出 0」作为回收结论
  - 删除判定与报告单位 [必须] 为 **digest**（tag 不是单位）
  - `recycle` 四步：目标取自被回收 `ns` 的**运行态引用**（删 ns 前读）→ 取**本机集群引用快照**（覆盖全部会拉取镜像的负载声明，排除目标自身；取不到 → 全停）→ 按 digest 判据删除 → **四态报告**（已回收 / 已不存在 / 仍被引用 / 删除失败），失败项非零退出
  - `prune` 三条：候选由调用方显式指认（保留集是 **veto set**，[禁止] 全集减法 GC）→ 保留集 ⊇ 引用快照 ∪ 镜像清单全集（构建 base + 运行期，与 `check` / `warm` 同源）∪ 调用方显式保留 → 证据与四态同 `recycle`
  - 边界：引用判据以**本机集群**为界，跨机共享 registry 时前提不成立，登记为已命名缺口
  - 非目标：占用画像不得作引用判据；buildkit / 构建缓存归机器域；查询机制与输出格式不在约束内
- **§三 两处指针**：`recycle` 与 `prune` 条目各加判据指针；`prune` 条目划出「缓存」（机器域）
- **§四 新增一条**：引用快照的边界与「跨机共享 registry」已命名缺口
- **§八 一句**：回收 / 清理结论 [必须] 事后可观测，[禁止] 以「已驱动入口」作为回收完成证据
- **元数据**：版本 3.9 → **4.0**、最后更新日期

**BREAKING**：对下游入口实现是新增的强制约束（现状实现普遍不满足，含本仓自身）。

## Capabilities

### New Capabilities

（无——本 change 为规范文档变更，无 spec 级行为变更；规范内容变更 [必须] 走 `skip_specs`，依据 `norms/AGENTS-openspec.md` §一、`AGENTS.md` §六.9）

### Modified Capabilities

（无——同上；`.openspec.yaml` 置 `skip_specs: true`）

## Impact

- **改动面**：仅 `norms/AGENTS-deploy.md`（含元数据）。无代码、无 skill 正文改动。
- **§二 分工表不动**：现有「跨域只读 + 机器域 [禁止] 选择性删除应用镜像」已足以表达归属；再加表会形成第二权威，并与 `2026-11-03-add-owner-gate-for-environment-destructive-ops` 的「防闸门疲劳」裁定冲突。
- **§四「镜像身份绑定 rev」不动**：tag 由 rev 派生是刻意设计；本次只在既有派生之下补「删之前看谁在用」，不做 content-addressed 身份重构。
- **派生式不动**：不加 owner 分量（那是三对象命名变更 + 存量迁移，独立 change）。
- **下游承接项**（`norms/AGENTS-docs.md` §三「契约 / 破坏性变更影响下游项目」行）：`myagent`、`mynewapi`、`andops` 三处 `deploy/deploy.sh` 均需按新判据改造，记录于 `dev-notes/requirements/add-reclaim-reference-and-evidence/README.md`。
- **本仓入口修复不在本 change**：`deploy/deploy.sh` 与 `deploy/tests/entry-contract.test.sh` 的改造另立 change（沿 `2026-10-24-add-derivation-migration-duty` 先例：规范 change 只改规范）。
- **skill 侧**：`and-env-tidy` 的回收 / 对账口径与本节同向，无需改动；不做技能正文复述。
- **检查器**：`skills/_shared/tests/check_norms.py` 与 `check_skill_contracts.py` 现行检查项预期不受影响，任务中全量重跑验证。
