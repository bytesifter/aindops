# Design：guard-update-host-targets

## Context

现状事实（已核验，见 proposal 证据列）：

- `cli/src/commands.ts:344-375` 已有 `resolveInitTarget`：分裂拒绝、换宿主拒绝、无面要求显式 `--target`——**init 侧的不变量已经成立**；
- 同一文件的 update 路径（`:528-545`）只做 `manifestTargetsOf()` 展开，没有面存在性校验；
- `cli/src/opencode.ts:665+` 的 `buildUpdatePlan` 会按 target 写 commands / skills / declaration / machines / manifest，**写前不检查该宿主面是否存在**；
- 本仓 manifest 实测 `targets: ["opencode","dsh"]`，而 opencode 宿主已死（仅 `.dsh` 有 `andops.yaml`）。

## Goals / Non-Goals

**Goals**：把 init 已有的不变量对称补到 update；让"死 target 复活"不可能发生；给历史残留一条显式收敛路径。

**Non-Goals**：不做宿主切换能力（`and switch`）；不改 manifest schema；不自动删除任何已卸宿主留下的目录（清理是人的动作）。

## Decisions

### D1 update 目标集 = manifest.targets ∩ 现存声明面

```
faces = { hostDir | hostDir/andops.yaml 存在 }
缺省：targets = manifest.targets ∩ faces
       缺失的 target -> warning「已卸载宿主 X：manifest 仍记，跳过（--prune-targets 可收敛）」
显式 --target X：要求 X ∈ faces，否则 fail-closed（零写入）
```

**否决** "按 faces 全量重建"（无 `--target` 时不管 manifest）：那会让 update 变成"给每个存在的面都重装"，与"manifest 记录交付目标"语义冲突。

### D2 显式 target 缺失 → 报错，不自动 init

报错文案复用 init 的口径：

```
目标未安装 {target} 面：update [禁止] 安装新宿主。
如需安装：先移除现有 {faces[0]}/ 声明面，再 and init --target {target}
```

**否决** "自动降级为 init"：已装另一面时必然双面 → 直接复现 F-39。

### D3 双面态在 update 前置 fail-closed

与 `resolveInitTarget` 同文案（「声明面分裂：… 并存——当前项目已进入不可用态，请先删除多余的一份」），在**任何写入前**抛错。

### D4 `--prune-targets`：把 manifest.targets 收敛为现存面

```
keep = { HOST_DIR_TO_TARGET[h] | h ∈ faces }     # 或仅保留本 faces 含的 target
pruneManifestTargets(targetDir, keep):
  - 只重写 targets 字段；faces / agentsMdSha256 / cliVersion 原样保留
  - 与现状相同 -> 不写（幂等，返回 changed=false）
  - keep 为空（无任何声明面）-> 拒绝：无面可保留时不允许 prune
```

**否决** "update 时静默自愈 targets"：静默改 manifest 会丢失"该宿主曾装过"的事实，宿主切换/迁移判断会失去依据。warning + 显式 prune 才是可解释的。

### D5 单项目与 `--all` 共用同一判定

`and update`（单项目）与 `and update --all`（批量）都经 `effectiveUpdateTargets(targetDir, args)`；[禁止] 两处各写一份（这是本仓已出现过"两条路径口径不一"的教训，见 F-09）。

## Risks / Trade-offs

- [语义变更影响既有用法] → 「update --target 补装宿主」从未文档承诺且必然产出不可用态；本 change 把它纠正为报错，属纠错。
- [历史残留每次 update 都记 warning] → 这是有意噪声，提示收敛；`--prune-targets` 一次解决。
- [`--prune-targets` 误删仍在用的 target] → `keep` 由**现存声明面**推导，声明面在 ⟺ target 在；不存在误删在用宿主的可能。

## Migration Plan

1. 先落 CLI 守卫（本 change）并跑 `npm test`；
2. 在 master 上执行一次 `and update --prune-targets` → targets 收敛为 `["dsh"]`；
3. 删除 master 现场那份未跟踪的 `.opencode/`（一次性、需人工确认）；
4. 之后 `and update` 不再复活死宿主，F-39 不再复发。

## Open Questions

- `--prune-targets` 是否需要同时清理该宿主留下的残留目录（如 `.opencode/skills`）？本 change 不做（删除属不可逆动作，交 `and-env-tidy` / 人工）。
