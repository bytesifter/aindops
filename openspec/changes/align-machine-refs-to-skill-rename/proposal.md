# Proposal

## Why

master 的 skill 改名（`and-machine` → `and-machine-manage`，由 `align-skill-naming` 立规则、共改名 8 个 skill）已在**两棵树**（`skills/` 与 `.opencode/skills/`）落地，但**引用没有跟随到位**，留下两处后果：

**其一：测试把自身 skill 名写死。** `and-machine-manage/tests/` 下 **6 个测试、9 处**引用是 `${ROOT}/skills/and-machine-manage/...` 这种"写死自身名"的形态：

```
  image-name-align.test.sh:14/15      ${ROOT}/skills/and-machine-manage/...   <- 这次被 git 搬对了
  invariants.test.sh:16               同
  observe-readonly.test.sh:15/16      同
  provision-dag.test.sh:13/14         同
  prepare-configure-contract.test.sh:17   ${ROOT}/skills/and-machine/...      <- ★旧名，实测红
  registry-ui-surface.test.sh:17          ${ROOT}/skills/and-machine         <- ★旧名，实测红
```

那 7 处"搬对了"**只是侥幸**：它们是新增文件之外的既有文件，git 的目录改名把它们一起映射了过去；下一个改名周期会同样断。而新增的 2 处**没有对应物可映射**，停在旧名，守卫已实测**双红**（`grep: .../skills/and-machine/...: No such file or directory`）。

根因很清楚：**`ROOT` 本已由自身位置推导**（`ROOT="$(cd "${HERE}/../../.." && pwd)"`），只是**下一步又把 skill 名写了回去**；而项目内已有自推导先例——master 新加的 `check_skill_residue.py` 就是 `ROOT = Path(__file__).resolve().parents[3]`。

**其二：两个在飞 change 的命名引用未跟随。** 两个**已 complete** 的在飞 change（`declare-registry-ui-surface` 17/17、`align-prepare-configure-contract` 13/13）共 **16 处**旧名引用；其中 `declare` 的 **spec delta 路径** `specs/and-machine/` 指向已不存在的目标能力，`openspec validate` 明确报：

> `Archive would refuse this delta: and-machine: target spec does not exist; MODIFIED and RENAMED operations require an existing spec.`

即：**这两个 change 目前无法归档**，其"可合并性"被扣住。

**为什么现在做**：master 修改名遗留走的是**专门的 change**（`harden-skill-rename-residue`），但它管的是"改名**之后**的残留"（空壳 skill / 悬空 spec，配 `check_skill_residue.py`，本仓实测 0 命中）——**没有覆盖"引用与在飞 change 的跟随"**。本次补上这半，并以同样形态（新 change 收敛改名遗留，不回开旧 change）交付。

## What Changes

- **测试/守卫不再写死自身 skill 名**：`skills/and-machine-manage/tests/` 的 6 个测试改为**从自身位置推导** skill 根（沿用文件里既有的 `HERE`，改为 `SKILL="$(cd "${HERE}/.." && pwd)"`），消除 9 处 `${ROOT}/skills/<写死的名>` 形态；顺带同步 `@component` 标签。
- **在飞 change 的引用跟随改名**：两个 change 产物里的旧名引用（16 处）对齐到新名；`declare` 的 spec delta 路径 `specs/and-machine/` → `specs/and-machine-manage/`（含 delta 正文中的能力名），使其重新可校验、可归档。
- **不变量 + 确定性守卫**：行为标准补一条——**skill 内的测试/守卫 [禁止] 写死自身 skill 名**（[必须] 由自身位置推导）；配 `skills/_shared/tests/` 下的离线守卫（含负向用例），防下一个改名周期重演。
- **不改**任何行为、任何能力语义——纯引用/路径的收敛。

## Capabilities

### New Capabilities

无 —— 不引入新的对外能力。

### Modified Capabilities

无 —— **不改变任何能力的 requirement**（`and-machine-manage` 的采用范围枚举不变；本次只动测试实现、在飞 change 的产物引用、与 skill 内部行为标准）。故 `.openspec.yaml` 设 **`skip_specs: true`**，与 master 的 `harden-skill-rename-residue` 同型（同为先例：不回开旧 change，以新 change 收敛改名遗留）。

## Impact

- **skill 源**：`skills/and-machine-manage/tests/{image-name-align, invariants, observe-readonly, provision-dag, registry-ui-surface, prepare-configure-contract}.test.sh`（路径自推导 + 标签）；`skills/and-machine-manage/references/machine-standards.md`（新增不变量）；`skills/_shared/tests/`（新增守卫 + 其单测）。
- **在飞 change 产物**：`openspec/changes/declare-registry-ui-surface/**`（8 处 + delta 路径）、`openspec/changes/align-prepare-configure-contract/**`（8 处）。
- **非目标（明确划分，不在本 change 范围）**：
  - **同步主干 / 解 merge 冲突 / 推送分支** → 归 `and-feature-qualify`（§三 步骤 2/4）；且 `./norms/AGENTS-test.md` §四.1 明令 tasks [禁止] 承载收口指派。
  - **`.opencode/` 副本与 commands 的再生** → 归 `and update`（`cli/src` 的 `fs.copyFile` 覆盖式派生；实测本仓已无 `and-*` 退役项可清）。
  - **`and-machine-manage/SKILL.md` 的未解内容冲突** → 归 merge 的冲突解决（本 change 只负责**改名类**引用，不代解内容冲突）。
  - **改名"之后"的残留探测** → 已由 master 的 `check_skill_residue.py`（I1 空壳 / I2 悬空 spec）覆盖，本仓实测 0 命中。
  - **制度层：让"在飞 change 自动跟随改名"** → 记为观察项，另议（本 change 只修当前这一代引用）。
