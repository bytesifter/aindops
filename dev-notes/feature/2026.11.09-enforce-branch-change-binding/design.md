# 迭代技术方案：enforce-branch-change-binding

- 分支：feature/enforce-branch-change-binding
- 批次：2026.11.09

## 背景与约束

- 绑定立法在位（`norms/AGENTS-openspec.md` §六「幂等键与绑定判定」：change 名 ↔ worktree 名 ↔ `feature/<change>` 分支名），但共享引擎 `worktree_merge_check.py` 从不断言关联 change 基数——1:1 假设「写了没人查」，堆叠分支一路走到 AI 层才可能被拦（实证：`feature/add-runner-go-image` 3 轮拦截 + 12 文件补课 + 指纹作废链）。
- 关联 change 口径的**单一权威**在 `skills/_shared/worktree_branch_changes.py`（命名 ∪ 三点 diff ∪ 工作树未提交 / 未跟踪），与 `worktree_inventory.py` 的 `branch_touched_changes` 分工有意不同，[禁止] 引入第三口径。
- 引擎纯标准库；judge 级既有测试全跑在非 git tmp_path 上——绑定块在非 git 目录必须安全退化（基数 0 ok），否则全量回归爆。
- 方向 A 已裁决（机械执行既有 1:1 绑定），B（堆叠合法化 + per-change 引擎机制化）否决——232 个归档 change 中堆叠仅 1 例，孤例不建机制。

## 决策摘要

| 序号 | 决策 | 理由 | 备选与否决原因 |
|------|------|------|----------------|
| D1 | 口径复用 `worktree_branch_changes`（只取名字集并集，不跑其三态结论） | 与 qualify 前置门禁同语义（「这个 worktree 现在携带什么」）；单一权威不复制 | 引擎自算命名 + diff——重复实现、口径漂移风险，否决 |
| D2 | fail-closed、无豁免通道；基数 0 放行 | 绑定属 git 结构面，与 `docs_triad` 纯文档豁免（三件套与测试义务）不同层，豁免不覆盖；基数 0 是既有合法形态 | 显式声明豁免逃生舱——为孤例建通道，逃生舱会成为下一次 12 文件补课的入口，否决 |
| D3 | 判定落点 `judge()` 内新增判定块，JSON 加 `branch_binding` 字段，reasons 透出顶层；无 CLI 新参数 | 复用 `docs_triad` 成熟模式（reasons 并入顶层、字段剔重）；口径从 `dirpath` 自算无需 `--change` 参与 | 独立 CLI 子命令——多一个入口面、双 skill 调用复杂化，否决 |
| D4 | 三点 diff 无 master 侧污染由测试用例固定 | `base...HEAD` 只含分支侧提交，merge-base 随同步主干前移——这是基数判定正确性前提，防口径重构时静默破坏 | 不固定（依赖隐式行为）——回归无守卫，否决 |
| D5 | S3 声称核对归 AI 门禁层（`integration-standards.md` §八检查项），不入引擎 | 声称 ↔ 树是自然语言语义面，引擎无法机械穷尽；更正走 T2 追加「更正」行（复用既有语义零新机制） | 引擎内置声称检查器——穷举「承载 / 落地」类词汇脆弱且误报，否决 |
| D6 | 义务向前生效，不设过渡期；apply 首步实测两个在途分支绑定基数 | 先例 `institute-iteration-doc-triad`；预检结果两分支基数均 1，无违规（留痕本迭代 README） | 过渡期放行堆叠——等于给违规留生存窗口，否决 |

## 关键取舍

- fail-closed 向前生效使在途分支的既有证据随引擎树指纹变化过期（契约预期，merge master 后重验证一轮）——接受，不另设机制。
- 批量交付场景下 A 的串行准入代价显著（一次只准一个 change）——接受；若堆叠成为常态再重新裁决 B，决策留痕在 change proposal。
- 非 git 目录退化基数 0（而非 fail）——取舍点：judge 级既有测试环境兼容性优先；真实 worktree 必为 git 仓库，退化面仅测试触达。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无 | 否 | 无 |
