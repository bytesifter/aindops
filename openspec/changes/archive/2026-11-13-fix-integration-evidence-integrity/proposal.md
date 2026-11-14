# Proposal：fix-integration-evidence-integrity

## Why

master 集成验证证据不闭合（台账 F-27，P0，68 [4,4,1,4,4]），两个实测失守点：

1. **证据根按入口调用时刻现造时间戳目录**（`deploy/deploy.sh` `evidence_root` master 分支 `:330`）：一轮 T2 逐层调用入口即分出多个目录——实测 `20261111-172951`（unit）与 `.../173225`（systest）两目录，「一次 admit 一个目录」不成立，复核需人工拼装。
2. **指纹排除面不含 docs**（`skills/_shared/worktree_merge_check.py:298`）：admit 收口提交改动 `docs/roadmap.md` 后，T2 证据指纹 vs 最终 HEAD 失配（实测 `b9469192…` vs `33ef725c…`），「证据与最终树同指纹」不成立。

## What Changes

- **指纹排除面扩 `docs` / `articles`**：规划层文档与文章产物是交付内容、非被验证对象（G3 判定面不读它们），与既有排除项（治理报告 `governance`、归档 `archive`）同性质；按路径段匹配语义不变。三件套（requirements / design / test-plan）仍留树内——「证据指纹必须覆盖含计划的树」判据不变（checker 注释既有决定）。
- **一轮 T2 钉住单一档案袋目录**：`and-feature-admit` 集成验证程序（T2）[必须] 全部层验证经**同一显式 `EV_ROOT`**（= 本轮 admit 档案袋 `evidence/` 目录，报告同名时间戳）驱动；[禁止] 逐层各自解析证据根。入口 `EV_ROOT` 覆盖已存在（`deploy.sh:357`），零新机制；master 模式 fallback（按调用时刻现造目录）保留为「独立取证轮」语义并补注释。
- **规范同步**：`norms/AGENTS-test.md` §3.2 master 证据语义句补「一轮 admit 一个档案袋目录」判据。

## Capabilities

（本仓 `openspec/` 不承载 specs，`AGENTS.md` §六.9；`.openspec.yaml` 已声明 `skip_specs: true`。）

### New Capabilities

（无）

### Modified Capabilities

（无）

## Impact

- `skills/_shared/worktree_merge_check.py`：`FINGERPRINT_EXCLUDES` 扩 + 注释；单测补「docs-only 变更指纹不变 / 代码变更指纹变 / 三件套仍覆盖」用例。
- `skills/and-feature-admit/references/integration-standards.md`：T2 程序增显式 `EV_ROOT` 义务；§八证据落点句对齐。
- `norms/AGENTS-test.md` §3.2：master 证据语义句补一轮一目录判据。
- `deploy/deploy.sh`：master fallback 注释补「独立取证轮」语义（行为不变）。
- **失效面即修复目的**：改动 `docs/` / `articles/` 不再使既有证据指纹过期（F-27 失配场景消失）；寻址仍按指纹相等，既有治理档案袋证据为历史快照不回改。
- 台账：F-27 随本 change 准入由 master 侧登记关闭。
