# Proposal

## Why

目标机执行测试时，入口的默认证据根是**被测分支的工作树**（`evidence_root()` 对迭代分支返回迭代目录下的 `test-reports/`），而收证只把一部分证据随 master 入库、目标机那棵工作树的分支尖端停在旧位置——从 HEAD 视角，这些文件永远是未跟踪状态，`git worktree remove` 因此被拒（F-38 的表现面）。实测目标机已合并的分支工作树全部带未跟踪测试证据：多数内容可由 git 还原，少数不在任何 ref 可达对象内，载体只能作为「已合并载体残留」每轮重复审计。

本 change 只堵**产生**这一半：让证据从一开始就不落在工作树里。回收那一半（存量工作树 / 分支 / 派生残留）由 `closeout-reclaim-channel` 承接，两者无交集。

同一病根还牵出三个缺口：qualify 侧没有「目标机原始执行留档回传入库」义务（F-50）、e2e 演练的入口契约步继承调用方 `EV_ROOT` / `EV_LATEST` 使集成验证必 fail（F-46）、tidy 的「声明落点之外的游离物」停在只读清单无法收敛（F-54）。

## What Changes

- **证据落点（规范层）**：`norms/AGENTS-test.md` §3.2 增规则——目标机运行期证据 [必须] 落一次性域 `~/.andops/tmp/<project>/`（判据指针 `./norms/AGENTS-deploy.md` §五），[禁止] 直接落迭代分支工作树；交付经**收证回传**入迭代证据根。
- **收证回传义务（F-50）**：`and-feature-qualify` 与 `and-feature-admit` 的 `collect` 之后 [必须] 把 `runs/` 原始件（留档闭集见 `norms/AGENTS-test.md` §3.2）回传入迭代 `dev-notes/feature/<迭代>/test-reports/runs/`，[禁止] 只留目标机一份。落点声明只认 `EV_ROOT` / `EV_LATEST` 双段显式形态（实现指针 `deploy/deploy.sh` 的 `evidence_root()`，标准指针 `skills/and-feature-admit/references/integration-standards.md` §九）。
- **单源约束**：`skills/_shared/references/evidence-contract.md` §四 与 `docs/architecture/contracts/evidence.md` §4 只补指针行，[禁止] 复述落点规则正文（`./AGENTS.md` §六.7）。
- **EV_ROOT 泄漏（F-46）**：入口 e2e 演练的入口契约步 [必须] 清除 `EV_ROOT` / `EV_LATEST` 后再执行，使契约步在干净环境下判定；其余演练步仍用本轮证据面。
- **落点外游离物（F-54）**：`and-env-tidy` 报告把「声明落点之外的游离物」从只读清单升级为**物主清理动作 + 验收**——按 owner（入口 / 人 / 未归类）给动作、验收判据与下轮复核列；tidy 仍 [禁止] 自行删除（安全地板不变）。
- **预防判据（机械可验）**：一轮取证完成后，目标机该分支工作树 `git status --porcelain -uall` [必须] 为空；非空即证据仍在工作树，[禁止] 以「已回传入库」替代该判据。判据正文入 §3.2，qualify 自检入 `skills/and-feature-qualify/references/verify-standards.md` §六。
- **非目标**：不实现回收通道（存量工作树与分支的回收归 `closeout-reclaim-channel`）；不改安全红线；不改入口默认证据根派生（只改 e2e 演练的契约步环境）；不发明会话 / 制品 / 集群的自动删除策略；不做存量证据的迁移或回填。

## Capabilities

### New Capabilities

无。本次只改规范正文、skill 标准与入口演练步，行为权威在 `norms/AGENTS-test.md` §3.2 与 `skills/` 内部标准；按 `./AGENTS.md` §六.9 本仓不设 specs，`.openspec.yaml` 置 `skip_specs: true`。

### Modified Capabilities

无。

## Impact

- **规范**：`norms/AGENTS-test.md` §3.2（落点 + 回传 + 预防判据）。
- **共享契约**：`skills/_shared/references/evidence-contract.md` §四（指针行）。
- **skill 标准**：`skills/and-feature-qualify/references/verify-standards.md` §六（回传义务 + 自检）；`skills/and-feature-admit/references/integration-standards.md` §九（回传闭集与验收）；`skills/and-env-tidy/references/governance-standards.md` §四（游离物动作化）。
- **模板**：`skills/_shared/templates/governance-report.md`（游离物小节升级为物主清理 · 验收）。
- **入口**：`deploy/deploy.sh`（e2e 契约步环境隔离）、`deploy/tests/entry-contract.test.sh`（回归断言）。
- **文档投影**：`docs/architecture/contracts/evidence.md` §4。
- **镜像与测试**：`skills/` → `.dsh/skills` 副本同步；`skills/_shared/tests/` 既有守卫与入口契约套件全绿。
- **风险**：规则先行的过渡窗——规范改了而历史调用仍可能写工作树；用「工作树干净」判据兜底，存量残留继续由 tidy 列清单。
