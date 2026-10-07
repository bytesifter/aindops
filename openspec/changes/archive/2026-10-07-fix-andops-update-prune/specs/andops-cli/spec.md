# Spec Delta

## MODIFIED Requirements

### Requirement: and update 幂等更新

CLI SHALL 提供 `and update` 命令，将目标项目 `.opencode/` 与 AndOps 仓库当前状态**同步**：刷新 AGENTS.md 指针（经确认）、重新生成 command 文件、刷新 skills 副本，并**清理目标侧已退役项**——在 `and-*/` 与 `_shared/` 两个管理子树内**递归**比对：删除目标侧存在而源清单不存在的**文件与目录**（含 `_shared/` 内部被源删除的单文件），并清除清空后的空目录；生成物 `__pycache__`/`*.pyc` 不纳入拷贝与比对。清理动作 SHALL 遵守写操作确认门禁（无 `--yes` 时先列出将删项请求确认）。update SHALL NOT 删除或修改管理子树（`and-*/`、`_shared/`）之外的目标文件（用户自建项、openspec-*/opsx-* 等其他生态产物一律保留），**声明面白名单与部署清单除外**：声明面缺失则 backfill、存在则仅校验不覆盖项目值（见「声明面键校验」），部署清单由 AndOps 拥有并更新（见「部署清单记录」）。目标目录与 AndOps 仓库根相同时按"源仓库跳过 AGENTS.md"处理，command/skills 照常刷新与清理。

#### Scenario: 更新到最新

- **WHEN** AndOps 仓库的 AGENTS.md 或 skill command 模板或 skill 内容发生变更后执行 `and update`
- **THEN** CLI SHALL 刷新目标项目 AGENTS.md（经确认）、覆盖 command 文件、覆盖 skills 副本，并报告变更项

#### Scenario: 在源仓库内执行 update

- **WHEN** 用户在 AndOps 源仓库根目录内执行 `and update` 且目标即当前目录
- **THEN** CLI SHALL 跳过 AGENTS.md 刷新，照常刷新源仓库 `.opencode/` 中的 command 与 skills 副本

#### Scenario: 清理已退役 skill

- **WHEN** 目标项目 `.opencode/commands/` 存在 `and-worktree-analyze.md`、`.opencode/skills/` 存在 `and-worktree-analyze/`，且该 skill 已从 AndOps 仓库移除，执行 `and update --yes`
- **THEN** CLI SHALL 删除该 command 文件与该 skill 目录，并报告清理项

#### Scenario: 清理 _shared 内已退役文件

- **WHEN** 目标项目 `.opencode/skills/_shared/` 存在源仓库已删除的文件（如 `references/deploy-contract.md`），执行 `and update --yes`
- **THEN** CLI SHALL 删除该文件并报告清理项，`_shared/` 子树内源侧仍存在的文件 SHALL 保留

#### Scenario: 不触碰命名空间外文件

- **WHEN** 目标项目 `.opencode/` 中存在用户自建 skill（如 `my-tool/`）与 openspec-*/opsx-* 产物，执行 `and update`
- **THEN** CLI SHALL NOT 删除或修改这些命名空间外文件

#### Scenario: 声明面存在时只校验

- **WHEN** 目标项目已存在 `.opencode/andops.yaml` 且执行 `and update`
- **THEN** CLI SHALL 仅校验其契约引用键，SHALL NOT 覆盖项目已填写的值
