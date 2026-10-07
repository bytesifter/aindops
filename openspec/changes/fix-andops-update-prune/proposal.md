# Proposal

## Why

`and update` 号称把目标项目 `.opencode/` 与 AndOps 仓库同步，但其反向清理（`pruneStale`）只比较**顶层目录名**：目标侧 `and-*/` 目录不在源清单才删，`_shared/` 仅当源完全缺失才删。于是"源里删掉 `_shared/` 内部一个文件"这件事**传不到副本**。

本轮 `define-deploy-standard` 把 `skills/_shared/references/deploy-contract.md` 上提为 `norms/AGENTS-deploy.md` 并从源删除，副本（如 myagent）却留下了这份 73 行的孤儿文件；而 `cli/templates/andops.yaml.template` 仍有一句"契约见 …deploy-contract.md"，使每个项目的声明面都带一个**悬空指针**。两者叠加，等于在规范体系最忌讳的多权威问题上又添一处——而这条清理路径的盲区，正是 change 的验收判据（只扫 `skills/` 两副本）覆盖不到的地方。

## What Changes

- **`pruneStale` 递归化（核心）**：在 `and-*/` 与 `_shared/` 这两个 CLI 全权拥有的**管理子树**内做递归比对，目标侧存在而源侧不存在的**文件与目录**一并清理（含 `_shared/` 内部被源删除的单文件），并清除清空后的空目录。管理子树之外的命名空间（`openspec-*` / `opsx-*` / 用户自建）一律不碰。
- **生成物排除**：`copyDir` 与递归清理均跳过 `__pycache__` / `*.pyc`，避免"副本跑过测试就多出 pyc"被反复当成残留。
- **模板去悬空指针**：`cli/templates/andops.yaml.template` 删除指向已删文件的注释行。
- **源仓声明面同改**：源仓 `.opencode/andops.yaml` 同一句注释删除。
- **重编入库**：`npm run build` 重新生成 `cli/dist/*`（运行时加载的是 dist）。

**BREAKING**：无。清理对存量项目**仅更彻底**（此前漏删的会在下一次 `and update` 被清），且不触碰命名空间外内容。

## Capabilities

### New Capabilities

（无。）

### Modified Capabilities

- `andops-cli`：「and update 幂等更新」的清理语义由"顶层目录粒度"改为"管理子树内递归"，并补一个 `_shared/` 内部文件级清理的场景。

## Impact

- **代码**：`cli/src/opencode.ts`（`pruneStale` / `copyDir`）
- **模板/声明面**：`cli/templates/andops.yaml.template`、`.opencode/andops.yaml`
- **构建产物**：`cli/dist/*`（重编）
- **跨仓**：消费仓（如 myagent）需重跑 `and update` 拾取修复，由 `myagent/cleanup-deploy-contract-residue` 承接。
