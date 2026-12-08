# Proposal

## Why

本 change 承接台账 D-47。目标机 home 根在 `rename-aindops-surface`（2026-12-01 合并）后进入双根并存：旧根 `~/.andops`（12-02 实测 1.5G，12-05 处置 9 棵旧树后 987M，repos 3 仓 + 基准 worktree + tmp 一次性域）与 `~/.aindops`（19M，repos/andops.git + worktrees/andops/feature）同时存在。入口默认 `ANDOPS_HOME:-/root/.andops` 把迭代树建在旧根，skill 与规范按 `~/.aindops` 取数，盘点引擎又按旧根 + namespace 派生——部署、盘点、回收三链各自为政，回收候选面被物理根劈成两半。

证据：2026-12-01 admit 实测旧根 bare `master` 落后 3 天、基准工作树有 6506 条 staged 删除，分支回收被 `baseline-stale:unrefreshed` 假拒（`dev-notes/governance/20261201-145127/report.md:141`、`:150`）；2026-12-02 tidy 实测双根 1.5G + 19M（`dev-notes/governance/20261202-190900/report.md:307`）；2026-12-05 处置 9 棵旧树后旧根仍 987M，8 条已合并 ref 仍被陈旧基线堵住（`dev-notes/governance/20261205-130910/report.md:261`、`:81`）。同批 `fix-target-face-probe-path`（F-187，P0）只能按双根假设设计点位探测；根不先裁决，点位修复会在错误前提下返工。

## What Changes

- **目标根裁决**：`~/.aindops` 为唯一目标根。旧根 `~/.andops` 在存量收敛后改为指向新根的一次性兼容别名（symlink），保留一个部署周期；[禁止] 长期保留双物理根。
- **入口默认值**：`deploy/deploy.sh` 的临时根解析改为 `AINDOPS_HOME` 优先、旧名 `ANDOPS_HOME` 兼容读一个周期（stderr 告警一次）、默认 `${HOME:-/root}/.aindops`；一次性域与执行树快照的目录段由字面 `andops` 对齐到项目 `NAMESPACE`；机器缺省键改用 `norms/agents-defaults.yaml:275` 已有的 `aindops_home`。
- **存量迁移面**：旧根 3 个 bare 仓按「同项目祖先关系择新、另一侧归档」并仓并保留 tags；在用 worktrees 迁移后 `git worktree repair`；脏的 `worktrees/andops/master` 基准树不原样搬运，先备份再在新根按 `origin/master` 重建；tmp 一次性域不迁移，先归档证据再按年龄门清理；`installs.json` / `evidence` / `backup` 等用户级文件合并且不覆盖。
- **引擎根字面量**：`skills/_shared/worktree_inventory.py` 的目标机根由旧根改为 `~/.aindops`（分支 / worktree 面与 stash 面两处）；仓名派生与 ssh 面板失败显式化仍归 F-187，本 change [禁止] 复制其探测方案。
- **规范落点**：`norms/flow/AGENTS-deploy.md` §五 增目标根默认值、旧名兼容期与迁移判据；目标机目录契约仍以该节为唯一权威。
- **与同批 change 的先后**：先定根（本 change）→ 后修点位（`fix-target-face-probe-path`）。两者同一部署周期落地时，F-187 的根解析消费本 change 的单一根，旧根探底只在兼容窗口内有效；本 change 只交付根布局与默认值，不承载 F-187 的仓名 / rc 方案细节。
- **兼容与 BREAKING 边界**：本 change 生效时旧根与旧变量仍可读，不构成 BREAKING；窗口结束后的移除（另起 change）才是 BREAKING。

## Capabilities

无 spec 变更（skip_specs: true）。本仓 `openspec/` 只作变更工作台，不设 specs（`AGENTS.md` §六.9）。行为落点：`deploy/deploy.sh` 的根解析与一次性域路径、`skills/_shared/worktree_inventory.py` 的目标机根字面量、`norms/flow/AGENTS-deploy.md` §五 的目标机目录约定；`source` 枚举与空集语义继续由 `skills/_shared/references/inventory-contract.md` 承载，不在本 change 新建或修改 spec。

## Impact

- 代码：`deploy/deploy.sh`、`deploy/tests/entry-contract.test.sh`（新名基座 + 旧名兼容用例）、`skills/_shared/worktree_inventory.py` 及其 `.dsh/skills/_shared/worktree_inventory.py` 镜像。
- 规范：`norms/flow/AGENTS-deploy.md` §五。
- 目标机状态：`~/.andops` 的 3 仓、在用 worktrees、`installs.json` / `evidence` / `backup` 迁入 `~/.aindops`；旧根改 symlink 别名；tmp 一次性域归档后清理。该迁移是一次性运维动作，须机主闸门，不是代码产物。
- 下游：`aind-env-tidy` / `aind-worktree-audit` / `aind-feature-admit` / `aind-feature-discard` 的候选面由两根合一；F-187 修复后目标机三面可观测。
- 不做：F-187 的仓名派生与 ssh 面板失败显式化；机器域脚本（`aind-machine-*` / floor guards）的 `ANDOPS_HOME` 旧名迁移（兼容窗口内由旧根别名与旧名读取覆盖，另批收敛）；myagent / mynewapi 各仓 `deploy.sh` 的版本发布（其目标机数据随根迁移，入口由旧根别名兼容）。
