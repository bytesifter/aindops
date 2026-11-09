# Design：enforce-branch-change-binding

## Context

共享引擎 `skills/_shared/worktree_merge_check.py` 是 qualify 与 admit 两侧门禁的唯一机械判定面（`docs_triad` / G3 / 表态解析均在其中）；关联 change 的既有口径在 `skills/_shared/worktree_branch_changes.py`（命名 ∪ 三点 diff ∪ 工作树未提交 / 未跟踪，模块头立法与 `worktree_inventory.py` 的 `branch_touched_changes` 分工有意不同）。1:1 绑定立法在位（`norms/AGENTS-openspec.md` §六「幂等键与绑定判定」），引擎从未断言基数。动机与事件链见 proposal.md Why，不在此重述。

## Goals / Non-Goals

**Goals:**

- 绑定基数成为机械 fail-closed 判据，qualify 与 admit 同刻生效（拦截左移到准出）。
- 「未合并（原因）」获得可复现的 `branch_binding` 原因类别，替代 AI 语义层的事后人工对账。
- 收口报告「声称 ↔ 树」失真获得写入时点核对义务与更正通道（S3）。

**Non-Goals:**

- 堆叠合法化 / per-change 门禁机制化（B 方案，已否决）。
- 基数 0 的问责（纯文档 / 无 change 迭代是既有合法形态，不在本 change 扩权）。
- `worktree_inventory.py` 口径、冻结契约、语义判定时间差（均维持现状）。

## Decisions

### D1 口径选型：复用 `worktree_branch_changes`，不引入新口径

绑定断言要回答的是「**这个 worktree 现在**驮几个 change」，与 `and-feature-qualify` 前置门禁消费的口径同语义；`worktree_inventory` 的 `branch_touched_changes`（「分支**碰过**什么」）含历史污染面，语义不符。两口径分工已在模块头立法，本设计不新增第三口径。

备选被否：让引擎自算命名匹配 + diff（绕开该模块）——重复实现、口径漂移风险，违背单一权威。

### D2 fail-closed、无豁免通道；基数 0 放行

绑定违规属 **git 结构面**，`docs_triad` 的纯文档豁免对象是三件套与测试义务，两者不同层——豁免 [禁止] 覆盖绑定判定。基数 0 放行（既有合法形态）。备选被否：给堆叠分支设「显式声明豁免」逃生舱——为孤例建通道，且逃生舱会成为下一次 12 文件补课的入口。

### D3 判定落点：`judge()` 内新增判定块，JSON 加 `branch_binding` 字段，reasons 透出顶层

复用 `docs_triad` 的成熟模式（判定块 reasons 并入顶层 `reasons[]`，JSON 字段剔重只留状态）。CLI 不加参数：口径从 `dirpath` 自算，无需 `--change` 参与（与既有约定一致——`--change` 只附带任务完整性报数，不参与证据寻址与三件套判定，本判定同理不参与）。

### D4 三点 diff 的 master 同步无污染，测试固定该行为

`base...HEAD` 三点 diff 只含分支侧提交：qualify「合入 master（同步主干）」产生的 merge 提交使 merge-base 前移，master 侧新 change 目录不进 diff。该行为是基数判定正确性的前提，用测试用例固定（分支合入 master 后关联集仍 = 自身），防后续口径重构时静默破坏。

### D5 S3 声称核对归 AI 门禁层，不入引擎

审计的结构性观察成立：机械可判定面健在，失真集中在「叙述性声称 ↔ 树现状」。声称核对是自然语言语义面，引擎无法穷尽（机械守卫只保结构与指针一致性，先例：`allow-verification-mutations` 不新增检查器的裁量）。落点为 `integration-standards.md` §八 AI 检查项：写入时点对树核对（`git cat-file -e <commit>` / 路径存在性 / `git log` 核对）；冻结文件属**历史快照**，[禁止] 回改，更正走 T2 追加「更正」行——复用 §六「T2 只允许填空与追加」既有语义，零新机制。

### D6 义务向前生效 + 在途预检先行

不设过渡期（先例：`institute-iteration-doc-triad`）。apply 首步以新判定块实测两个在途分支（`feature/converge-dev-notes-strata`、`feature/define-audience-faces-converge-templates`）的绑定基数：基数 1 → 无感；基数 > 1 → 拆分后再走准出，不为其建豁免。

## Risks / Trade-offs

- [批量交付场景下 A 的串行准入代价显著] → 本 change 不预建逃生舱；若堆叠成为常态再立项 B（重新裁决），决策留痕在 proposal Why。
- [`worktree_branch_changes` 口径演进改变基数语义] → D4 测试锁定关键行为；口径单一权威在该模块，引擎只消费不复制。
- [S3 声称核对不完备（AI 语义面无法机械穷尽）] → 与审计 S3 原方案一致：语义面交 `and-norm-audit` 类报告核对清单兜底；机械面守卫照旧回归。
- [引擎改动使在途分支证据指纹过期] → 契约预期（`norms/AGENTS-test.md` §3.2 冻结契约），merge master 后重验证一轮，不另设机制。

## Migration Plan

无数据 / 接口迁移：fail-closed 向前生效；回滚 = revert 引擎判定块与两 skill [门禁] 条目（单提交面，可整体 revert）。

## Open Questions

（无——方向 A 已由用户裁决；其余决策见 D1-D6。）
