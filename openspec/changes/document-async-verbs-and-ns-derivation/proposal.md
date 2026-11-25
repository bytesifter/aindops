# Proposal

## Why

观测事实：

- 异步族三件顺序（提交 → 等待 → 收证，见 `./skills/_shared/references/closeout-orchestration.md` §二）在 master 集成验证（T2）的隔离树内第 2 环不可用。T2 树按 `./skills/and-feature-admit/references/integration-standards.md` §8.1 恒为 detached，checkout 于 `origin/master`。
- `--branch` 缺省在分发层按**当前树**填充：`deploy/deploy.sh:1906` 取 `git branch --show-current`，为空时 `:1907` 退化为 `detached-$(git rev-parse --short HEAD)`。detached 树因此派生 `<namespace>-detached-<短SHA>`，与提交侧显式 `--branch master` 派生的 `<namespace>-master` 不一致（本仓 `namespace: andops`，见 `deploy/project.yaml:14`）。
- 现场报错只说「核对 --branch 与提交分支一致」：`deploy/deploy.sh:1558`（`wait` 的 NotFound 首轮）与 `:1209`（`test --collect` 的 NotFound）。调用方须自行推断「detached 树上缺省不成立、必须显式传 --branch」，该知识既不来自报错，也不来自帮助面。
- 帮助面陈旧：`deploy/deploy.sh:24-35` 的 `usage()` 只列 build / up / check / test / smoke / recycle / prune 七个动词，`wait` 完全缺席；`test` 行（`:30`）只列 `--layer`，未列 `--async` / `--collect` / `--job`——尽管分发层已支持（`:1900`、`:1915`）。
- 项目文档只差一格：提交 `ef9cb066` 已把 `wait` / `test --async` / `test --collect` 三行写入 `deploy/README.md:26-28`，但该文件只有「流水线顺序与 ns 自举」（`:34-38`），没有 `--branch` 缺省与 detached 后果的口径，也没有可执行处置。
- 规范一面已完整：`./norms/AGENTS-deploy.md` §三 `:88` 写明「`--branch` 缺省当前分支」，§四 `:184-192` 写明派生是造态政策；缺的是项目落点与入口帮助面，不是契约本身。
- 台账 F-99 的证据文案把 detached 派生的尾段记作 `<fp8>`，与实现不符：`:1907` 用的是 HEAD 的**短 SHA**；`fp8` 是被测树指纹前 8 位（`deploy/deploy.sh:376-384` 经 `skills/_shared/worktree_merge_check.py` 的 `code_fingerprint` 单源计算）。文档若照抄台账措辞会误导。

后果：每轮 admit 的 T2 五层调用须靠试错补齐参数，三件顺序契约在 T2 场景被弱化（台账 `dev-notes/issues.md` F-99 行记录）。本批迭代（`dev-notes/feature/2026.11.24-entry-contract-convergence/README.md`）已把入口契约面列为本批收敛对象，本条承担其中的文档与帮助面缺口。

## What Changes

提议方案：

- `deploy/README.md` 增补「ns 派生与 `--branch` 缺省」口径：派生公式与归一规则（指 `deploy/deploy.sh:254-263`）、缺省与 detached 退化（指 `:1906-1907`）、T2 场景后果（`andops-detached-<短SHA>` 与 `andops-master` 不一致）、可执行处置（`wait --job <句柄> --branch master`、`test --collect --job <句柄> --branch master`）。[必须] 只写后果与处置，不复述 `./norms/AGENTS-deploy.md` §四 的规则正文。
- `deploy/deploy.sh` 的 `usage()` 补齐动词面：新增 `wait` 行；`test` 行补异步提交与收证形态。措辞对齐已存在的分发分支（`:1900`、`:1909-1918`），[禁止] 改分词、参数解析、退出码与任何行为。
- 入口提示（**2026-11-24 裁决：采纳**）：在 detached 树的 NotFound 现场，把 `wait`（`:1558`）与 `test --collect`（`:1209`）报错里的括号处置**就地改写**——命中 `^detached-[0-9a-f]{7,}$` 时点明「当前树为 detached：HEAD `<短SHA>`，ns 由缺省派生，与提交侧不同——请显式传 `--branch <提交分支>`」；未命中时原文案不动。把试错成本从「先读 README」降到「读报错」。
- 撤销台账的两处过时假设：README 动词表**已含** `wait` / `test --collect` 两行（`ef9cb066` 落地），不再需要补；该表缺的 `prune` 行归 F-89 的 `sync-deploy-port-verbs`。本条只补「派生口径」与「帮助面」。
- [禁止] 改 ns 派生规则本身：`deploy/deploy.sh:254-263`（`ns_derive`）与 `:1906-1907`（缺省填充）保持原样，也不得按树形态特判分支。

## Capabilities

无。本 change 无 spec 级行为变更（文档面 + 帮助文案 + 可选错误提示），依 `openspec/changes/document-async-verbs-and-ns-derivation/.openspec.yaml` 的 `skip_specs: true`（本仓不设 specs，`./AGENTS.md` §六.9）。不新建 capabilities，不写 delta。

### New Capabilities

无。

### Modified Capabilities

无。

## Impact

- `deploy/deploy.sh`：`usage()` 文案（`:24-35`）；若采纳入口提示，新增一个纯函数与两处 `die` 文案（`:1209`、`:1558`）。
- `deploy/README.md`：新增或扩展一节（`:34-38` 附近）。
- `deploy/tests/entry-contract.test.sh`：新增 usage 断言与 detached 提示场景（(10) 组）。
- 不变：ns 派生、动词行为、退出码、`stdout` / `stderr` 纪律（进度与提示只进 `stderr`，`./norms/AGENTS-deploy.md` §3.1）、契约测试既有场景。
- [禁止] 触及：`docs/architecture/system-model.md:131-133` 的 deploy port 稳定契约表与 `deploy/README.md:22-30` 动词表的 `prune` 行（两者均归 F-89）；`./norms/AGENTS-deploy.md` 正文；`./skills/` 两处编排标准；`dev-notes/`。

## 不覆盖

- **deploy port 稳定契约表**（`docs/architecture/system-model.md:131-133`，现写 `build / up / check / smoke / recycle`）：落后于实况的追平归 F-89 的 change `sync-deploy-port-verbs`（同批，`openspec/changes/sync-deploy-port-verbs/`）。本条不改该表，避免与同批 change 撞车。
- **规范正文**（`./norms/AGENTS-deploy.md` §三 / §四）：通用规则已完备；本条只在项目落点补 T2 场景说明，不改规范。
- **两处 skill 编排标准**（`./skills/_shared/references/closeout-orchestration.md` §二、`./skills/and-feature-admit/references/integration-standards.md` §8.1）：若要在 skill 侧写「detached 树必须显式 `--branch master`」，属跨域交接，另立或登记，不在本条。
- **README 动词表缺 `prune` 行**（观测事实：`deploy/README.md:22-30` 无 prune 行，而 `deploy/deploy.sh:33` 与 `:1917` 有该动词）：明确划给 F-89 的 `sync-deploy-port-verbs`（同批追平，与该契约表一并处理）；本条不改，避免同一张动词表被两个 change 各改一次。
- **ns 派生规则、镜像 tag、外部入口 host**：不动。
