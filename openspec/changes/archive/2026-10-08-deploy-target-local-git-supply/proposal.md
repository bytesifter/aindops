# Proposal

> 本 change 的迭代层权威需求见 `dev-notes/requirements/deploy-target-local-git-supply/README.md`（本 proposal 引用而不复述）。

## Why

现行 `norms/AGENTS-deploy.md` 绑在一个已被推翻的部署模型上：它要求「入口 `provision` 自举目标机工作树、入口从执行机经 ssh 驱动目标机、消费方只传 `--env --seed`、禁止消费方碰目标机 git」。而实际期望的流程是：**skill 用 `git worktree` 在目标机（如 101）检出迭代分支 → 进入该 worktree 的 `deploy/` → 由该分支自带的入口做分支部署**（入口在目标机本地执行）。

两者冲突导致规范里 `provision`、`git 级接口`、入口自举、`入口从执行机驱动`、`禁止预置快照`、`--help` 识别机制、`禁止声明式入口字段` 等大量内容是旧模型的**机制**与**防御性禁令**，价值密度低且与目标形态矛盾；三件套的部署/回收口径也随之失效。本 change 把规范和三件套重新绑到新模型，并给规范瘦身。

## What Changes

- **规范改绑 + 瘦身**：`norms/AGENTS-deploy.md` 由「入口自举 + git 级接口」改写为「**git 归 skill、runtime 归入口**」的约定；入口在目标机本地（迭代分支 worktree 内）执行。
  - 删除：`provision` 动词、git 级接口（只传 `--env --seed`）、入口自举、入口从执行机驱动、禁止目标机预置快照、`--help` 识别动词机制、禁止声明式入口字段、清单读面（skill 可 `git worktree list`）。
  - 保留/改写：范围（仅开发/测试机）、入口固定路径 `deploy/deploy.sh`、就绪读面 `check --json`（含凭据缺失 reason）、`ns` 与镜像 tag 由 `seed` 派生、镜像身份绑 rev、目标机目录约定、目标机基线（人两件）、就绪三态、清理归属、先推后拉不变量。
- **seed 语义收敛**：`seed` = 分支名（原样传）；`ns = <前缀>-<seed>` 与镜像 tag 由入口合成（skill 不拼）；**迭代分支 worktree 的建/删归 skill**，其路径为 seed 纯函数，升级为 skill↔入口**共享契约**（入口不读路径，用自身 `pwd`）。
- **三件套部署/回收段重写**：
  - `and-qualify`（`verify-standards` §三/§五）：推送分支 → skill 直驱目标机 git（确保 base clone → `git worktree add <迭代分支>`）→ `cd <worktree>/deploy` → 驱动入口动词（build/up/check/smoke）。
  - `and-admit`（`integration-standards` §四/§九）：合并后 skill 拆目标机 worktree + 入口 `recycle`（回收 ns + 镜像 tag）；集成验证同一供给模型。
  - `and-tidy`（`governance-standards` §四）：审计/兜底目标机 worktree（`git worktree list` 求差）+ 入口 `recycle`。
- **连带面同步**：`AGENTS.md` §二 对该文件的描述、`norms/AGENTS-glossary.md` 部署术语三条、`docs/ops-skills-manual.md` §五、`docs/process-vision.md` 部署段、`skills/_shared/references/safety-redlines.md` §二。
- **同源漂移顺带修**（仅限本次必改行）：`_shared/templates/governance-report.md`「环境回收（派生 ns）」节的 `clean` 旧口径、只列 ns（应三对象）；三件套中 `recycle --seed` 漏 `--env` 等。
- **参照实现说明**：`dev-notes/requirements/<本迭代>/README.md` 记录 myagent 参照实现要求（外仓，本 change 不实现）。
- **BREAKING**：规范 `1.0 → 2.0`；入口 `deploy/deploy.sh` 运行位置由「执行机 ssh 驱动」改为「目标机本地、迭代分支 worktree 内」；`provision` 退场；skill 取得目标机 git 写权。

## Capabilities

### New Capabilities

无。

### Modified Capabilities

无 spec delta（`.openspec.yaml` 置 `skip_specs: true`）。依据本仓约定：规范内容变更走 `skip_specs`；skill 行为变更只维护在技能内部文件，`openspec/specs` 保留采用声明与指针（与 `define-deploy-standard` 先例一致）。

## Impact

- **本仓（andops）**：
  - 规范：`norms/AGENTS-deploy.md`（重写）、`norms/AGENTS-glossary.md`、`AGENTS.md`（§二描述）。
  - skill 行为：`skills/and-qualify/references/verify-standards.md`、`skills/and-admit/references/integration-standards.md`、`skills/and-tidy/references/governance-standards.md`、`skills/_shared/references/safety-redlines.md`、`skills/_shared/templates/governance-report.md`。
  - 文档/需求：`docs/ops-skills-manual.md`、`docs/process-vision.md`、`dev-notes/requirements/<本迭代>/README.md`。
  - 副本：`.opencode/skills/**`（`and update` 同步）。
- **外仓（myagent）**：按新模型实现（入口本地执行 + seed 派生路径 + rev tag + 回收拆分），本 change 只写参照实现说明，不实现。
- **运行时影响**：三件套的供给/回收由「驱动入口 `provision`/`recycle`」改为「skill 直驱目标机 git + 入口 runtime 动词」。
