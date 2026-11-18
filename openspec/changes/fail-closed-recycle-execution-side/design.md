# Design

## Context

`verb_recycle`（`deploy/deploy.sh:1551-1733`）现有三处裸 `kubectl` 触达点，在无 kubectl 上下文侧（本机 Windows / 集群不可达）全部静默失败并落入错误分支：

| 触达点 | 位置 | 现行为（kubectl 失败时） |
|--------|------|--------------------------|
| F-36 运行中 pod 防护 | `:1567` | `get pods` 输出空 → 视为「无 Running」静默放行 |
| 运行态目标读取（§3.2 之 1） | `:1579` | `get ns` 失败 → `ns_images` 空、快照免采，无 hard_stop |
| ns 删除复核 | `:1685-1695` | `get ns` 失败 → `absent\|幂等重入命中`，rc=0 |

规范侧无需立法：`norms/AGENTS-deploy.md` §3.2 段一已规定「目标事实不可得 → rc=2 全停（零删除、ns 不删）」，deploy/README.md recycle 契约句同源。缺陷是实现把「判据不可得」误判为「对象不存在」。

可复用先例：`job_poll`（`:790-796`）已用 `grep -qi 'not found'` 区分 NotFound 与连接类失败（§3.3 分类语义）；四态账的 `retained` 态已承载「保守不删（附因）」（F-21 / F-36 判据不可得先例 `:1642`、`:1650`）。

## Goals / Non-Goals

**Goals:**

- recycle 的 ns 判据在「执行侧不可得」时 fail-closed：`retained` 附因 + rc=2 全停，不记 absent；
- 三触达点口径统一（单一分类器），连接类失败不再被解释为对象事实；
- 真「ns 不存在」（NotFound）幂等重入语义保持不变（rc=0）。

**Non-Goals:**

- 不扩四态闭集（不加第五态）、不改 `--json` 输出结构（复用 `RECYCLE_STOP` reason 面）；
- 不改 norms 正文、不改 prune / warm 等其他动词；
- 不处理 kubectl 可用但权限不足的差异（归入 unreachable 同路径，附因如实转述 kubectl stderr 摘要）；
- 不做 F-87（ref 孤儿闭环）、F-61（僵尸 pod 健康度判据）——台账独立行。

## Decisions

**D1 分类器唯一实现：新底座函数 `ns_state()`（present / absent / unreachable）。**
判定序：`command -v kubectl` 缺失 → unreachable；`kubectl get ns <ns>` rc=0 → present；rc≠0 且 stderr 命中 `not found`（与 `job_poll:793` 同款）→ absent；其余 → unreachable。
备选否决：三触达点各自内联判断——口径漂移正是 F-82 的根因形态，必须单点收敛。

**D2 verb 开头探针短路：unreachable → `retained` + rc=2 全停。**
`verb_recycle` 起始调用一次分类器；unreachable 时 items 记 `retained|ns <ns>|判据不可得（执行侧无 kubectl / 集群不可达；回收须在目标机执行）`，复用 hard_stop / `RECYCLE_STOP` 面输出 reason，rc=2（对齐 §3.2 段一既有全停语义），零删除、不清一次性域、直接返回。
备选否决：记 `absent`（即 F-82 缺陷本体）；记 `failed`（删除失败语义不符——未发起删除）；新增第五态（四态账是 README / 治理报告 / tidy / discard 的共同消费契约，扩面牵连下游，`retained` 附因已可承载）。

**D3 三触达点统一消费分类器：**
- F-36 防护：连接类失败 → 不再静默通过，按 unreachable hard_stop；NotFound → ns 已消失，跳过防护走后续幂等路径；
- 运行态目标读取：present 才读 pods；absent → 维持现行空候选路径；unreachable → hard_stop；
- 删除复核：present → 删除并复核（复核调用再分类，unreachable → `failed|ns|删除后复核不可得`，rc=1——[禁止] 以「请求已发出」冒充回收完成，§3.2）；absent → 幂等。

**D4 报告与退出码复用现有聚合**：`n_ref`（retained）计数、`rc_agg=2`（hard_stop）、文本行 sed 词汇、`--json` summary + reason 字段全部不动结构。

**D5 测试策略（离线确定性，桩模式驱动）：**
假 kubectl 桩（`entry-contract.test.sh` STUB）增两个环境变量模式：`unreachable`（get / delete ns rc=1 + stderr connection refused）与 `ns-notfound`（get ns rc=1 + stderr not found）。新场景：
- (5-j) unreachable → rc=2、零删除（kubectl 日志无 delete ns、curl 日志无 DELETE 请求）、文本含「判据不可得」、`--json` summary `retained=1` + reason 含执行侧指名；
- (5-k) ns-notfound → rc=0、`absent` 幂等（回归保护：修复不得破坏真幂等重入）。
二进制缺失分支与 unreachable 共用同一分类器与短路路径（探针 `command -v` 一行承载，无独立行为面），不单独构造「无 kubectl 宿主」测试环境。

## Risks / Trade-offs

- [stderr 文案依赖（`not found` 子串）随 kubectl 版本漂移] → 与 `job_poll` 同款先例已在线运行；分类器单点集中，漂移时单处修正；误分类方向是 fail-closed（该删不删、保守保留），不是误删。
- [集群瞬时抖动被判 unreachable → 全停 rc=2] → 全停是保守方向且幂等可重入；报告附因指名侧别，消费方可复跑或移步目标机执行。
- [F-36 防护转 fail-closed 后抖动会阻断回收] → 宁可保留不误删（F-36 历史事故即误删共享 runner 镜像）；阻断附因可读。

## Migration Plan

纯入口内行为修正，无数据迁移、无派生规则变更（不触发 `AGENTS-deploy.md` §四 存量迁移条款）；回滚 = revert 单提交。

## Open Questions

（无。）
