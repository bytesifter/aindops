# 迭代需求：add-reclaim-reference-and-evidence

> 本迭代为部署域规范补上 `recycle` / `prune` 的**判据与证据**：回收结论 [必须] 出自事后可观测事实（谁还在引用、是否真删），[禁止] 以「请求已发出」「退出 0」作为回收完成。缺口证据与四条硬事实见 `openspec/changes/add-reclaim-reference-and-evidence/proposal.md`。
> 本文件是**迭代层需求文档（权威）**（`norms/AGENTS-docs.md` §1.8）；openspec change `add-reclaim-reference-and-evidence` 引用本文档。
> 最后更新：2026-11-05

## 一、需求清单

| # | 需求 | 优先级 | 判据摘要 |
|---|------|--------|----------|
| R-1 | 回收候选的目标来源为**运行态引用** | 高 | 从被回收 `ns` 的运行态读取，且在删 `ns` 前完成；[禁止] 由 HEAD / 派生规则反推 |
| R-2 | 判定与报告单位为 **digest** | 高 | 候选 digest 被快照中任一引用（排除目标自身）共享 → [禁止] 删除；[禁止] 以「tag 无引用」为依据 |
| R-3 | 引用快照可失败、失败即全停 | 高 | 快照覆盖全部会发起拉取的负载声明，排除目标自身；取不到 → 一个对象都不删并报失败 |
| R-4 | 结论四态 + 失败非零退出 | 中 | 已回收 / 已不存在 / 仍被引用 / 删除失败；前三态不判失败 |
| R-5 | `prune` 保留集是 veto set 且含构建期清单 | 高 | 候选由调用方显式指认；保留集 ⊇ 引用快照 ∪ 镜像清单全集（构建 base + 运行期）∪ 显式保留 |
| R-6 | 判据边界显式化 | 中 | 以**本机集群**为界；跨机共享 registry 登记为已命名缺口，[禁止] 声称「无引用」 |

## 二、判据摘要（可判定性自检）

规则可被以下四条反例验证「拒绝得了」：

1. 快照含目标自身 → `recycle` 永不删 tag（规范要求快照排除目标自身）
2. 以 tag 为判定单位 → 误删共享 digest 下另一有引用 tag 的镜像（规范要求 digest 为单位）
3. 仅以运行态引用作保留集 → 删掉 `FROM` 引用的 base 镜像（规范要求并上镜像清单全集）
4. 快照失败静默降级 → 误删（规范要求全停）

## 三、下游承接项

> 本 change 只改 andops 规范（`norms/AGENTS-deploy.md`），不改任何入口实现。以下三处属下游实现范围，供各自 change 承接。

| 对象项目 | 要改什么 | BREAKING | 归属 |
|----------|----------|----------|------|
| `myagent` | `deploy/deploy.sh`：`recycle` 补引用快照（排除目标自身）+ digest 判据 + 四态报告与退出码；`prune` 保留集并上镜像清单全集、候选显式指认 | 是 | `myagent` 仓自建 change |
| `mynewapi` | 同上（入口同型） | 是 | `mynewapi` 仓自建 change |
| `andops`（本仓） | `deploy/deploy.sh` 的 `verb_recycle`（现无快照、无四态、带 `|| true`）；同步 `deploy/tests/entry-contract.test.sh` 的幂等断言——新规范下「删除失败」须非零退出，旧断言会反向卡住修复 | 是 | 本仓入口修复 change（另立） |

## 四、非目标

- 不新增确认闸门、不新增声明面字段（`2026-11-03-add-owner-gate-for-environment-destructive-ops` 的防闸门疲劳裁定）
- 不做镜像身份重构（不改 §四「镜像 tag 绑定 rev」）
- 不改派生式（不加 owner 分量；跨用户同分支碰撞仍为已命名缺口）
- 不规定 registry 查询方式、快照采集方式、报告输出格式（机制自由，§二）
- buildkit 构建缓存（构建引擎本地层缓存）归机器域，不属 `prune`；registry 内的构建基础镜像仍属应用制品，受保留集约束
- 不在本 change 内改任何 `deploy/deploy.sh` 与 skill 正文

## 五、引用关系

- 本文档为迭代层权威需求（`norms/AGENTS-docs.md` §1.8）。
- openspec change `add-reclaim-reference-and-evidence` 的 `proposal.md` / `design.md` / `tasks.md` 引用本文档。
- 技术方案:`dev-notes/proposals/add-reclaim-reference-and-evidence/README.md`(决策摘要,沉淀 change design);测试计划:`dev-notes/test-plans/add-reclaim-reference-and-evidence/README.md`(层表态与场景矩阵)。
- 部署接口权威：`norms/AGENTS-deploy.md`（§三 入口契约、新增 §3.2 判据、§四 分支与身份、§八 清理归属）。
- 同族既有口径（不复述、不冲突）：`skills/_shared/references/safety-redlines.md` §三「删除终态四项核查」（skill 侧删除）。
