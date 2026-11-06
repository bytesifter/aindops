# Proposal

## Why

今晨 `and-feature-admit` 收口（报告 `dev-notes/governance/20261106-082837.md`，master 侧产出）将 `feature/add-runner-go-image` 列入「未合并」：本分支堆叠携带四个 change，机械门禁按**分支键**（`add-runner-go-image`）跑一次全过，但 AI 层语义复核按 **change 键**（`norms/AGENTS-test.md` §3.1「测试计划按 change 分目录……[禁止] 跨 change 混放」）审出堆叠基座带入的 3 个 change——`add-capability-unit-selection`（下称①）、`align-runner-image-ownership`（下称③）、`unify-base-image-naming`（下称④）——在各自名义下**三方案与测试计划全缺**，经用户裁决拦截。

根因是**门禁键缝**：单 change 分支上分支键与 change 键恰好重合，堆叠分支上两套口径分裂——分支键下「一次门禁」已过，change 键下三个 change「从未以自己的名义过任何门」。拦截拦住的不是未验证的代码（分支树四层测试全绿、证据指纹与分支 tip 一致），而是缺失的 per-change 问责簿记。要让本分支可准入，必须让①③④以自己名义满足同一套判据，使拦截的事实基础消失。

## What Changes

- 新增 **9 个 per-change 簿记文件**：为①③④各补一套三方案——`dev-notes/{requirements,proposals,test-plans}/<change名>/README.md`，使分支键与 change 键**共存**（分支门禁照旧，change 键判据亦满足）。
- 内容为**迭代三方案的 scope 提取视图**：从母本 `dev-notes/{requirements,proposals,test-plans}/add-runner-go-image/` 按各 change 范围提取（①←R-1/D1，③←R-3/D4+D5，④←R-4/D6）；迭代叙事仍是权威，per-change 文件不引入母本之外的新需求或新决策。
- 测试计划表态（机器读 `test-stances` 段）：
  - ①：unit=needed、systest=needed、e2e=not_needed（带非空理由：只改机器域供给选择表达面，无 ns 消费面）；
  - ③④：文档 / 规范型变更，走 `norms/AGENTS-test.md` §3.1 等价捷径，三层 not_needed（各带非空理由）。
- 全部文件满足 `worktree_merge_check.py` `docs_triad` 机械判据（非空壳、R-<n> 锚互引、proposals 正文含 change 名）。
- **范围扩展（admit 第三轮拦截后追加，2026-11-06）**：第三轮 admit（报告 `dev-notes/governance/20261106-114132.md`）按 change 键将 **⑤ 自身**亦列入未合并——⑤ 三方案三缺 + 无测试计划表态段，计划缺失视同全层 needed、沉默从严。per-change 键门禁对簿记 change 自身同样生效（递归），故追加 3 个文件：`dev-notes/{requirements,proposals,test-plans}/complete-stacked-change-triads/README.md`，使 ⑤ 以自己名义满足同一判据。体例为**独立迭代视图**（⑤ 无堆叠母本，上游指针指向本 change 的 proposal / design 全文；与 master 侧 `audit-qualify-admit-materials` 为①补簿记的体例同款）；表态三层 not_needed 各带非空理由（纯文档簿记，运行时行为零增量）。簿记合计 **12 个文件**。

**范围排除（另案，本 change 不做）**：

- master 锚解析缺陷修复（`skills/and-feature-qualify/SKILL.md:51` 一行双引用致检查器配对歧义，master unit 2 例红）——qualify 域缺陷，另立案；
- 堆叠模型立法（分支允许多 change / 门禁按迭代键还是 change 键 / per-change 问责如何保留）——norms 另案慢议；
- ① 分支（`feature/add-capability-unit-selection`）ref 与工作树删除——归 admit / tidy 闭环；
- merge master 与重验证——归 qualify / admit 闭环（见 Impact）。

## Capabilities

### New Capabilities

（无。`skip_specs: true`：本仓 `openspec/` 为变更工作台、不设 specs，见根 `AGENTS.md` §六.9；本 change 只补迭代簿记文档，不改任何能力行为面。）

### Modified Capabilities

（无。同上。）

## Impact

- **新增文件**：12 个簿记 README（`dev-notes/` 三目录 × 4 change：初版 9 个覆盖①③④，追加 3 个覆盖⑤ 自身，见 What Changes「范围扩展」）——纯增量，不改动既有迭代三方案母本，不改代码 / norms / skills / deploy。
- **门禁影响**：补课后 `worktree_merge_check.py` 按①③④⑤ change 名逐键 `docs_triad` 全 ok、四份表态段可被 `extract_declared_stances` 解析，admit 拦截的事实基础（三方案 + 计划全缺，含⑤ 自身）消失。
- **指纹后果（接受）**：补课文件改变树指纹 → 既有 qualify 证据（指纹 `c5293a1`）作废。重验证由 `and-feature-qualify` 闭环承担，与 master 同步、master 锚缺陷修复同批，**一轮**完成（顺序：master 锚修复 → 本 change 簿记 → merge master → 目标机重验证 → admit 重评）；本 change 不含重验证本身。进度备注：锚修复已落地（master `24fcb81`，本分支已随 merge `4f913fa` 带入）；目标机待 115 载体定案（omen `192.168.31.115` / 56 网段 VM 二选一，另案裁决）。
- **G3 义务**：①表态 unit / systest needed，其证据由分支级重跑证据覆盖（指纹匹配分支 tip）；③④ not_needed 豁免后 G3 对该两 change 无证据要求（其余判据照旧）。
