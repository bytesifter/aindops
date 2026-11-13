# Proposal：guard-update-host-targets

## Why

`and update` 会在已装宿主的项目上**重建已死宿主的面**，这是台账 F-39（声明面分裂）反复复发的直接根因。

实测证据链（2026-11-13，本仓 master）：

```
.dsh/.andops-manifest.json   "targets": ["opencode", "dsh"]     # opencode 已死，但仍被记为已装
cli/src/commands.ts:533      targetIds = manifestTargetsOf(manifest)   # update 缺省遍历全部 targets
                             -> buildUpdatePlan(target=opencode) -> 重建 .opencode/
.opencode/                   21:35:59 被重建（andops.yaml + commands 16 + skills 17 + machines）
                             -> 双声明面 -> declaration_root rc=2 -> 准入 fail-closed
```

`and init` 侧已有对称守卫（`cli/src/commands.ts:344-375` 的 `resolveInitTarget`：分裂拒绝 / 换宿主拒绝 / 无面要求显式 `--target`），**`and update` 侧完全没有**。所以只要 manifest 里残留一个已卸宿主，每次 `update` 都会复活它——这不是偶发，是缺一条不变量。

## What Changes

- **update 目标集收敛为现存声明面**：缺省（无 `--target`）时 `targets = manifest.targets ∩ faces`（faces = 含 `andops.yaml` 的宿主目录）；manifest 中的已卸宿主**不重建**，记 warning「已卸载宿主 X：manifest 仍记，跳过」。
- **显式 `--target X` 且 X 面无声明**：fail-closed 报错（含指引），零写入；[禁止] 自动新建另一宿主的面。
- **双面态**：update 前探测 faces，`faces > 1` 直接 fail-closed，文案与 init 一致（提示删除多余面）。
- **新增 `and update --prune-targets`**：把 manifest.targets 重写为现存面对应集合（幂等），用于收敛历史残留（本仓 `["opencode","dsh"]` → `["dsh"]`）。
- **测试反转**：`cli/test/update-targets.test.mjs` 现有「dsh 装配后叠加 opencode 记两个 target」用例**必须反转为「被拒绝」**——那是本 change 修掉的错误行为。
- 本仓仍 `skip_specs: true`。

## Capabilities

> 本仓 `openspec/` 不设 specs（根 `AGENTS.md` §六.9），本 change 于 `.openspec.yaml` 声明 `skip_specs: true`。

## Impact

| 面 | 触点 | 量 |
|---|---|---|
| CLI 命令层 | `cli/src/commands.ts`：新增 `effectiveUpdateTargets()`（单项目与 `--all` 两条路径共用）；`--prune-targets` 分支 | ~80 行 |
| CLI 产物层 | `cli/src/opencode.ts`：`pruneManifestTargets(targetDir, keep)`（只改 `targets`，不动 `faces` / `agentsMdSha256`） | ~30 行 |
| 参数 | `cli/src/args.ts`：`--prune-targets`（布尔） + help 文本 | ~10 行 |
| 测试 | `cli/test/update-targets.test.mjs`：3 例反转/新增 + 2 例新增（缺失面跳过、prune 幂等） | ~60 行 |
| 文档 | `cli/README.md`：update 语义三句（只更已装面 / 装宿主只走 init / prune） | 3 行 |

**风险**：语义变更会让「用 `update --target` 给项目补装第二个宿主」这条**从未被文档承诺**的用法失效——它本来就必然产出双声明面（不可用态），属纠错而非回退。历史残留需要一次 `--prune-targets` 清理，否则 update 每次都会记 warning（不阻断）。
