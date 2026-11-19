# Proposal

## Why

17 个 `and-*` skill 里有 6 个是「多 mode 包」，共承载 18 / 29 个 mode（`env-ready` 3、`env-tidy` 2、`feature-discard` 2、`localenv-govern` 2、`machine-manage` 5、`workitem-ledger` 4）。命令面按**目录**生成，一个包只出一条命令，包内的子能力不可发现：本轮实证——按命名规则用户预期 `/and-workitem-dispatch`，实际不存在（dispatch 只是 `and-workitem-ledger` 的第 4 个 mode）。

2026-11-18 以成本侧拒绝过 D-06「所有 skill 单 mode 化」，理由是「全拆 27 skill 增益为负：命令面膨胀、契约重复、跨进程交接成本；3.x 以 mode 级声明 + checker 消解命令面问题」。但「mode 级声明能消解命令面问题」这个前提已被上面的实证推翻。本 change 改判 D-06：**一 mode 一 skill**，类型由该 skill 唯一的 mode 派生（不再给 skill 贴类型标签）。

## What Changes

- **拆 6 个多 mode 包为 17 个单 mode skill**：
  - `and-env-ready` → `and-env-diagnose` / `and-env-fix` / `and-env-warm`
  - `and-env-tidy` → `and-env-tidy`（apply）+ `and-env-inspect`（report-only）
  - `and-feature-discard` → `and-feature-discard`（apply）+ `and-feature-inspect`（report-only）
  - `and-localenv-govern` → `and-localenv-clean` / `and-localenv-migrate`
  - `and-machine-manage` → `and-machine-provision` / `and-machine-repair` / `and-machine-observe` / `and-machine-retire`
  - `and-workitem-ledger` → `and-workitem-register` / `and-workitem-grade` / `and-workitem-close` / `and-workitem-dispatch`
- **`act` 删除**：机器域的机制闭集执行（`fs` / `service` / `package` / `runtime` / `cluster` / `git`）下沉为内部方法（`references/` + `scripts/`），由 provision / repair / retire 各自携带；[禁止] 新建 `and-machine-act`（万能口不存在）。
- **对偶只报类命名**：`report-only` 不能作动作段（会成三段，违反 `and-<对象>-<动作>`），改用动词 `inspect`。
- **命名规则收紧**：动作段 [必须] 为动词；旧名登记 `norms/retired-names.yaml`（`and-env-ready` / `and-localenv-govern` / `and-machine-manage` / `and-workitem-ledger`）。
- **规范改写**：`norms/AGENTS-skill.md` §16（动作段动词）与 §88（一 skill 一 mode、按对象 / 动作拆，删「包多 mode」「>3 复核口径随单 mode 失效」）；`docs/technical/mode-system.md` §2 声明 mode **长期保留**、当前形态为单 mode。
- **装配面与守卫同步**：`skills/` 28 个目录、`.dsh/skills/` 镜像、`.dsh/.andops-manifest.json`、`docs/reference/mode-matrix.md`、`check_skill_contracts.py` / `check_skill_copy_sync.py` / `check_skill_residue.py` 的假设。
- **BREAKING**：4 个旧 skill 名退役（`and-env-ready` / `and-localenv-govern` / `and-machine-manage` / `and-workitem-ledger`），其 `profile` / `action` 选择器随之消失。

**非目标（姐妹 change，另立）**：

- `and-requirement-harvest` 收口（不消费他轮审计报告、三层对账命名、D/F 判型与查重归 ledger）；
- 新增 `and-iteration-draft`（定义环三件套起草，D-13）；
- 删除 `and-version-release` 占位桩（发布能力转文档占位）；
- 目标 skill 清单与远期占位落 `docs/reference/skill-map.md`、四张环图落架构层；
- 机器域对象面拆分（registry / cluster / network / storage / monitor / runtime 占位）。

## Capabilities

（无——本仓不承载 specs（根 `AGENTS.md` §六.9）；`.openspec.yaml` 已置 `skip_specs: true`。）

## Impact

| 面 | 触点 |
|---|---|
| skill 目录 | 6 个旧包删除、17 个新目录建立（净 +11，17 → 28）；每个 `SKILL.md` 保留一行 mode（type / 环 / 线 / path / 终态 / 门 / 契约） |
| 机器域 | `act` 的机制闭集下沉为内部方法；`provision` / `repair` / `retire` 的 `references/` 与 `scripts/` 承接 |
| 规范 | `norms/AGENTS-skill.md` §16 / §88、`norms/retired-names.yaml`、`docs/technical/mode-system.md` |
| 守卫 | `check_skill_contracts.py`（目录 / 命名 / mode 表断言）、`check_skill_residue.py`、`check_skill_copy_sync.py` |
| 装配面 | `.dsh/skills/`（28 目录）、`.dsh/.andops-manifest.json`（skills 清单） |
| 文档 | `docs/reference/mode-matrix.md` 拆 29 → 28 行；其余文档面随姐妹 change |
| 命令面 | 17 → 28（DSH 按目录自动生成；本仓无命令文件） |
| 风险 | 旧名残留（`retired-names` 扫描）、checker 对「包多 mode」的隐含假设、`.dsh` 镜像漂移 |
