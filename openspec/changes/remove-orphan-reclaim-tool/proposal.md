# Proposal

## Why

`scripts/opencode-orphan-reclaim/` 是 `fix-worktree-orphan-residue` 迭代物化的**一次性补救工具**（README 自述：「一次性运维手段，上游修复后即废弃」），2026-10-17 完成唯一一次运行（清 30 条孤儿记录积压）后其使命已终结：

- **能力已全部融合 skill 链路**：判据（`skills/_shared/worktree_classify.py` + `and-env-tidy` 治理标准 §四「孤儿记录对账」）、终态机制（`safety-redlines.md` §三「删除终态四项核查」三态处置 + `inventory-contract.md` 契约）、预防（本地工作树删除一律走 OpenCode API）均已落地为 skill 侧权威规则；
- **skill 链路经实战验证自收敛**：2026-10-17 ~ 10-25 六轮治理中，`and-env-tidy` 空壳清理稳定收敛（10-23 单轮清理 16 个空壳、服务在线无停服务窗口；占用空壳走「下轮重试 → 会话回收后解锁」循环），工具独有的「停服务窗口」机制实证需求为零；
- **rot 已现**：`PROJECT_DEFAULT` 前缀式 projectID 与 `inventory-contract.md`「[禁止] 路径前缀」冲突；README「必须停服务才能 rmdir」断言与后续实证矛盾；
- **架构审计已将其列为演化债**：`dev-notes/analysis/ai-native-practice/README.md` 演化债表第 5 行将其标记为 harness 深耦合风险（opencode 大改 / 停更 = 迁移工程）。

引用面核查全绿（全仓 grep 27 处命中已全部归类）：`skills/` 零引用、`openspec/specs/` 零声明、无在飞 change 冲突、无 `plan.json` 残留。

## What Changes

- **删除** `scripts/opencode-orphan-reclaim/` 整目录（`reclaim.py` / `README.md` / `report-template.md`，3 个文件）
- **删除** `.gitignore` 中该工具的配套忽略规则（第 31-32 行：注释 + `/plan.json` pattern；全仓无其他 `plan.json` 产物）
- **更新** `dev-notes/analysis/ai-native-practice/README.md` 演化债表第 5 行：摘除「orphan-reclaim 脚本」项及其路径引用（该行捆三项 harness 深耦合，另两项——CLI spec 写死 command 文件、.opencode 挂载——仍在，**不整行删**）
- **明确不动**（证据快照不改写）：`dev-notes/governance/` 全部历史报告（含 `20261017-172339-opencode-orphan-reclaim.md`）、`dev-notes/test-reports/fix-worktree-orphan-residue/`

## Capabilities

### New Capabilities

（无——本变更为纯工具清理 + 文档行更新，不引入新能力）

### Modified Capabilities

（无——孤儿记录对账能力由 `and-env-tidy`（`governance-standards.md` §四）与共享 `worktree_classify.py` 承载，本变更不触碰任何 skill 行为；`.openspec.yaml` 已声明 `skip_specs: true`）

## Impact

- **删除对象**：`scripts/opencode-orphan-reclaim/`（3 个文件，全部 git 跟踪；本体永久保留于 git 历史，可 `git log --follow` 回溯）
- **修改对象**：`.gitignore`（-2 行）、`dev-notes/analysis/ai-native-practice/README.md`（1 行内摘除）
- **无代码 / 接口 / 依赖影响**：无任何 skill、spec、CLI 代码引用被删工具
- **行为侧不受影响**：孤儿记录对账仍由 `and-env-tidy` 治理链路承载（本变更不修改 `skills/` 下任何文件）
