# Proposal

## Why

收口与看管三件套（`and-qualify` / `and-admit` / `and-tidy`）只覆盖「把一轮开发做完成、并入主干」这一个方向，没有「废弃一个**已判无价值且未合并**的迭代」的动作；且 `and-tidy` 的清理限定「已合并 master + 干净」，并在红线中 `[禁止]` `git branch -D` / `--force`。后果：破坏性删除**没有受控路径**，只能手工裸操作（`-D` / `--force` / `push --delete`），绕过整套治理——无确认链、无审计、无红线约束。

同时存在第二个死结：已并入 master 的分支，若其上游（`origin/feature/...`）落后或分叉，`git branch -d` 会以「未并入 upstream」**误拒**；红线又禁止 `-D`，于是「该删却删不掉的已合并分支」永久残留（活样本：`feature/deploy-monitoring-init` 已并入 master，`-d` 因领先上游 1 提交被拒）。

两者指向同一缺口：**「迭代退出通道」不完整**——已合并侧缺正确姿势，未合并侧缺整条能力。

## What Changes

- **新增 skill `and-discard`**（环境收敛的「破坏性半边」；master worktree 入口，硬顺序在 `and-tidy` 之后）：
  - 以最近一份 and-tidy 治理报告为**候选清单**（报告是菜单，不是通行证）；
  - 对候选**逐个归纳**「主要内容 + 删除会丢什么 + 是否已被 master 取代」；
  - 由**人**逐项挑选要丢弃的对象；
  - 删除前**逐个复验实时状态**（报告是快照，状态漂移即停）；
  - 受控删除**未合并**对象（本地 worktree / 本地分支 / 远端分支 / 会话 / seed 派生对象）。
  - 破坏性红线：`[禁止]` 自主发现并删除；`[必须]` 逐对象人工授权；`[必须]` 远端删除单独确认；`[禁止]` 触碰已合并对象（归 `and-tidy` / `and-admit`）。
- **修正已合并分支的删除姿势**（`and-tidy` §四 兜底、`and-admit` §四 删本地分支）：对象**已证并入 master** 时，先摘除会引发误拒的上游配置（`git branch --unset-upstream`，无上游则跳过）再 `git branch -d`；全程不 `-D` / 不 `--force`，红线本体不变。
- **`skills/_shared/references/safety-redlines.md`**：为「删已证并入 master 的本地分支」补一句**允许姿势**的正名；并把 `and-discard` 的破坏性红线与三件套并列。
- **`and-tidy` 溢出行为**：未合并对象在报告中列为 discard 候选（只溢出、不自动移除）。
- **迭代层权威需求文档**：新增 `dev-notes/requirements/add-discard-skill/README.md`（proposal 引用而不复述）。
- **连带同步**：`docs/ops-skills-manual.md`（三件套 → 含 discard）、`docs/process-vision.md` §五、`.opencode/skills/**` 与 `.opencode/commands/and-discard.md` 副本、`AGENTS.md` §二（如登记）。

## Capabilities

### New Capabilities

- `and-discard`: 环境收敛的**受控废弃**能力——读 and-tidy 报告为候选，归纳并交人挑选，逐对象复验后删除**未合并**的迭代对象（分支 / 远端 / worktree / 会话 / seed 派生）。采用声明 + 指针，行为正文在 skill 内部 `references/`。

### Modified Capabilities

无。`and-tidy` / `and-admit` 的行为标准变更按本仓约定只维护在 skill 内部 `references/`，不产生 spec delta；本 change 仅新增 `and-discard` 的采用声明。

## Impact

- **skill**：新增 `skills/and-discard/`（`SKILL.md` + `references/`）；修改 `skills/and-tidy/references/governance-standards.md`、`skills/and-admit/references/integration-standards.md`、`skills/_shared/references/safety-redlines.md`。
- **openspec**：新增 `openspec/specs/and-discard/spec.md`（采用声明与指针）。
- **opencode 副本**：`.opencode/skills/**`、`.opencode/commands/and-discard.md`（经 `and update` 同步）。
- **文档**：`docs/ops-skills-manual.md`、`docs/process-vision.md` §五。
- **需求层**：`dev-notes/requirements/add-discard-skill/README.md`。
- **无代码变更**：`skills/_shared/*.py` 判定逻辑不变（`and-discard` 复用现有 inventory / 报告产出，不新增引擎逻辑）。
- **外仓（myagent）**：`and-discard` 与红线改动经副本同步落到消费方，本 change 不实现外仓侧。
