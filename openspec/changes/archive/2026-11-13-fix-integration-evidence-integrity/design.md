# Design：fix-integration-evidence-integrity

## Context

指纹机制：单一权威 = `worktree_merge_check.code_fingerprint`（`git ls-tree -r HEAD` 剔除路径段后 sha256；入口 `fingerprint()` 经 Python 委托，[禁止] 另行实现）。既有排除判据（checker `:289-297` 注释）：证据自身入库不得使证据失效；治理报告留在树内会使 master 侧证据自指过期；**三件套是被验证对象的一部分，证据指纹必须覆盖含计划的树**。证据落点：master 模式 `evidence_root()` 每次调用现造 `governance/<调用时刻>/evidence`；入口支持 `EV_ROOT` / `EV_LATEST` 环境变量覆盖（`deploy.sh:357`、`:433`）。动机与失守实测见 proposal.md Why。

## Goals / Non-Goals

**Goals:**

- 「一次 admit 一个目录」：一轮 T2 的全部层证据落同一档案袋目录（admit 轮次自身 `governance/<ts>/evidence/`）
- 「证据与最终树同指纹」：admit 轮内的交付内容变更（docs / articles）不再使 T2 证据指纹过期
- 指纹单一权威不破：入口继续委托 checker，排除面只在一处扩

**Non-Goals:**

- 不改指纹算法本体（ls-tree + sha256 结构不变，只扩排除段）
- 不动既有治理档案袋历史证据（历史快照语义，不回改）
- 不改 T2 的三层执行编排与 `ttlSecondsAfterFinished` 等回收语义（F-33 / F-30 各自的范围）
- 不为「独立取证轮」的 fallback 行为改判（直接调入口做一次性验证仍按调用时刻现造目录，合理）

## Decisions

- **D1 排除面扩 `docs` + `articles`，段匹配不变**：判据 = 被验证对象（G3 判定面与测试消费的面）之外的内容产物排除——docs（架构 / 规划 / 手册）与 articles（文章）无任何机器消费者；与 `archive` 段「同类目录复活即退出指纹树」的防御语义一致。备选「只扩 docs」被否：articles 与 docs 同类，只差一次实测触发，一并扩避免同一失效类二次立项。备选「连 `openspec/changes/`（活跃 change 过程产物）与 `dev-notes/issues.md` / `backlog.md` 台账一并扩」被否：无实测失败，且台账登记时点在 T1（证据计算前），未观察到破环；留待出现即扩（注释记入考虑清单）。
- **D2 一轮 T2 一个目录 = admit 显式 `EV_ROOT` 钉住**：入口无「admit 轮次」概念，推导不出稳定目录（备选「入口推导」被否）；「复用最新 governance 目录」有歧义危险（并发轮次 / 报告目录 ≠ 证据目录），被否。admit 是轮次唯一持有者（报告目录名 = 轮次时间戳），由它在 T2 逐层调用中传同一 `EV_ROOT`（机制已存在，纯契约收紧）；入口 master fallback 保留并注释「独立取证轮」语义。
- **D3 排除面扩的失效面即修复目的**：改动 docs / articles 不再使证据过期不是漏洞——G3 判定面与全部测试不消费这些面，其变更本就不改变被验证对象。反向风险（docs 错误被证据遮蔽）不成立：证据指纹的意义是「证据测的是哪棵代码树」，docs 不是代码树的一部分（与治理报告同理）。

## Risks / Trade-offs

- [排除面扩大 → 指纹区分度下降，两棵「代码相同但文档不同」的树共享指纹] → 语义上正确（同代码树 = 同证据有效面）；三件套仍留树内，验证承诺面不缩。
- [T2 显式 `EV_ROOT` 依赖 skill 契约自觉，无机械门禁] → 与同类编排义务（分层执行顺序等）同一执行模式：AI 编排义务 + 收口报告留痕；入口 fallback 行为不变，误用无额外损害（最多目录分裂如旧状）。
- [既有单测断言排除面常量清单可能挂] → 随 2.1 更新断言（排除面清单本就是被测契约）。

## Migration Plan

checker 单测先红 → 排除面扩转绿 → 契约测试确认 `EV_ROOT` 钉目录语义（缺失则补）→ skill 契约与规范同步 → 全量守卫。回滚：单 merge revert。
