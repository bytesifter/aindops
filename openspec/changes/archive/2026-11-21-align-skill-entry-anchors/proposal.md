# Proposal

## Why

迭代落地 skill 的执行入口**无单一权威、无分域法**：`skills/_shared/references/safety-redlines.md` §一（`:7-11`）只列 4 个 skill（`and-feature-qualify` / `and-feature-admit` / `and-env-tidy` / `and-feature-discard`），而实测按 master worktree 锚定的有 **10 个**，其余 7 个只在各自 `SKILL.md` 散文里重复同一规则——权威表不含它们的入口判定。两个 skill 的入口指针**悬空**：`skills/and-env-inspect/SKILL.md:52`、`skills/and-feature-inspect/SKILL.md:48` 均写「执行入口按 `../_shared/references/closeout-orchestration.md` §一 执行」，而该表不含自身。执行强度**三分裂**：仅 `and-feature-admit` 引 `worktree_gate.py`（`:17` / `:85`，G1 唯一机械面）；`and-worktree-audit` 明言不依赖 gate 脚本、靠人工 Step 0（`:97` / `:103`）；其余 7 个既无脚本也无 Step 0。host 域 6 个 skill（`and-localenv-clean` / `and-localenv-migrate` / `and-machine-observe` / `and-machine-provision` / `and-machine-repair` / `and-machine-retire`）连分支口径都未写——破坏性动作可在 feature 或游离 checkout 上用未评审脚本执行，报告不留执行指纹。后果是「是否在正确入口跑过」不可复核。（问题台账 F-107，60 [3,4,3,2,2] / P1，已派发，承接 2026.11.20-skill-input-hardening）

## What Changes

- `safety-redlines.md` §一 由「4 行清单」扩为**执行入口权威表**：列 skill / 锚点域 / 入口判定 / 机械面 / 执行指纹要求，覆盖全部 28 个 `and-*` skill；
- 落**锚点三分法**（闭集）：`governance`（master worktree 固定，10 个）/ `object`（当前项目或当前会话 worktree / 任意只读树，12 个）/ `host`（本机或仅 andops 仓库的机器域，6 个）——分域依据是「入口事实」而非 skill 类型；
- **执行强度补最低线**：每个 skill [必须] 达「入口可指认 + 报告留执行指纹」；governance 域 [必须] 有机械面（G1 `worktree_gate.py` 或等价断言）或显式降级记法；现状「仅散文禁止」与「既无脚本也无 Step 0」两档 [禁止] 保留；
- **执行指纹**落报告 envelope：`skills/_shared/references/report-contract.md` §三 增 `entry_fingerprint`（branch / worktree 路径 / 宿主 profile / 会话标识或 `N/A（宿主不支持会话映射）`）；
- 修 2 处悬空指针（`and-env-inspect` / `and-feature-inspect`）改指新权威表，并删各 `SKILL.md` 中与权威表重复的散文入口规则，改指针（[禁止] 复述）；
- host 域 6 个补分支 / 入口口径与指纹义务；`host 域默认值` 的 A / B 二选在 design 裁决（本 proposal 不拍死）；
- 权威表由守卫断言完整性（`skills/_shared/tests/` 就近新增或并入 `check_skill_contracts.py`）：28 个 skill 全部命中、悬空指针为零、域归属与表一致。

不新增 spec：本仓不设 specs（根 `AGENTS.md` §六.9），本 change 已声明 `skip_specs: true`。

## Capabilities

### New Capabilities

（无——本 change 已声明 `skip_specs: true`（`.openspec.yaml`）：本仓不承载 specs（根 `AGENTS.md` §六.9），交付面为共享权威表 / 报告契约 / 各 `SKILL.md` 指针，无 spec 级行为变化，本小节留空。）

### Modified Capabilities

（无——同上；入口规则与分域法落 `skills/_shared/references/safety-redlines.md` 随包权威 + 报告契约，不建 spec delta。）

## Impact

- `skills/_shared/references/safety-redlines.md` §一：4 行 → 28 行权威表（含锚点域 / 入口判定 / 机械面 / 指纹列）；
- `skills/_shared/references/report-contract.md` §三：Envelope 增 `entry_fingerprint` 字段与取值口径；
- 28 个 `and-*` `SKILL.md`：入口章去重复散文、改指权威表；host 域 6 份补分支 / 入口口径与指纹义务；`and-worktree-audit` 的 Step 0 与「不依赖 gate」表述对齐最低线；`and-feature-admit` 的 G1 引用改指权威表机械面列；
- 2 处悬空指针：`skills/and-env-inspect/SKILL.md:52`、`skills/and-feature-inspect/SKILL.md:48`；
- 新增守卫断言：`skills/_shared/tests/check_skill_contracts.py` 增入口锚点完整性项（28 命中 / 悬空为零 / 域闭集），或就近新建独立守卫；
- 副本：`skills/_shared/local_copy_sync.py` 同步；每份行为正文变更提升 frontmatter `version`；
- 上游：`dev-notes/issues.md` F-107 行（状态推进归 master 侧台账单写者，不在本 change 任务内）；上游缺层——无独立技术方案文档，上游 = 台账行（F-107）+ `safety-redlines.md` 现行 §一 + `gate-contract.md` 的 G1 规则；
- 查重边界：F-102 同族不同对象（F-102 = 单会话双入口的**会话归属**前置；本条 = **入口锚点权威完整性与执行强度分布**）；F-14 / F-104 对象不同，不并入。
