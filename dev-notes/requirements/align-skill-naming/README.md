# 迭代需求：align-skill-naming

> 本迭代为 **skill 命名立规则并按规则对齐**：把 `norms/AGENTS-skill.md` §二 从"只有 `and-<name>` 一行"扩为 **`and-<对象>-<动作>`**，并据此改名 **8 个** skill（五处对齐：skill 目录名 == `SKILL.md` name == spec ID == command 名 == `.opencode/skills/` 副本目录名）。只改**标识与一条命名规则**，不改任何 skill 的行为语义。
> 本文件是**迭代层需求文档（权威）**（`norms/AGENTS-docs.md` §1.8）；openspec change `align-skill-naming` 引用本文档。
> 最后更新：2026-10-17

## 一、需求清单与判据摘要

| 编号 | 需求 | 优先级 | 判据摘要 |
|------|------|--------|----------|
| **R1** | 立命名规则：skill 名 = `and-<对象>-<动作>`（段2 = 作用对象、段3 = 施动动作；**两段必填、段序固定**） | P0 | `norms/AGENTS-skill.md` §二 含该规则与"两段必填 / 段序固定"判据；`skills/_shared/tests/check_norms.py` 为绿 |
| **R2** | 按规则改名 8 个 skill，**五处对齐** | P0 | 8 个 skill 的目录名 == `SKILL.md` name == spec ID == command 名 == `.opencode/skills/` 副本目录名 |
| **R3** | 活面（`skills/` `norms/` `docs/` `cli/` `.opencode/`）零旧名 | P0 | `git grep` 旧名（排除 `openspec/changes/**`、`dev-notes/**`、`articles/**`）= 0 |
| **R4** | 不改行为语义 | P0 | 各 skill 执行入口 / 门禁判据 / 义务 / 停止纪律**不变**；`skills/_shared/tests/` 全绿 |
| **R5** | 下游承接指引齐备 | P0 | 本文档 §三 列全 **6 个可分发**改名 skill 的旧→新映射与迁移指引 |

**改名映射（8 个）**

| 现名 | 新名 | 对象 | 动作 |
|------|------|------|------|
| `and-qualify` | `and-feature-qualify` | feature | qualify |
| `and-admit` | `and-feature-admit` | feature | admit |
| `and-discard` | `and-feature-discard` | feature | discard |
| `and-tidy` | `and-env-tidy` | env | tidy |
| `and-readiness` | `and-env-ready` | env | ready |
| `and-release` | `and-version-release` | version | release |
| `and-machine` | `and-machine-manage` | machine | manage |
| `and-validate-article` | `and-article-validate` | article | validate |

> 不变（4 个，已合规）：`and-norm-audit` / `and-design-system-audit` / `and-implementation-audit` / `and-openspec-upstream-audit`。

## 二、非目标

- **不拆 skill**：`and-machine-manage` 的 4 个动作（`provision|repair|observe|act`）保持为**入参**。
- **不改行为**：入口门禁 / 门禁判据 / 义务 / 停止纪律一律不变；本迭代只动标识与规则。
- **不改历史与在飞 change 产物**：`openspec/changes/**`（含 `archive/**`）是**记录**，一律不改。
- **不改 `dev-notes/**`、`articles/**` 历史**。
- **不改生产部署 / 机器域行为**。

## 三、下游承接项

> [BREAKING] 下列 **6 个可分发** skill 改名后，下游项目中的 `/and-*` 调用与文本引用失效。`and-machine`（`distribute: false`，**仅本仓**）不在承接范围。

| 现名（下游已分发） | 新名 | 下游 [必须] 做 |
|---------------------|------|----------------|
| `and-qualify` | `and-feature-qualify` | 调用改 `/and-feature-qualify`；替换项目自身文本引用 |
| `and-admit` | `and-feature-admit` | 同上 |
| `and-discard` | `and-feature-discard` | 同上 |
| `and-tidy` | `and-env-tidy` | 同上 |
| `and-readiness` | `and-env-ready` | 同上 |
| `and-release` | `and-version-release` | 同上（占位 skill） |

**迁移方式**：① 跑 `and update` 刷新 `.opencode/` 受管子树（旧 command 文件 / 旧 skill 副本目录由 CLI 自动清理）；② 逐项替换下游**项目自身**文档 / 脚本里对旧名的引用。

**归属**：下游各项目。本迭代与下游无跨仓硬门控（接口语义不变，仅标识变更）。

## 四、引用关系

- 本文档为迭代层权威需求（`norms/AGENTS-docs.md` §1.8）。
- openspec change `align-skill-naming` 的 `proposal.md` / `design.md` 引用本文档。
- 命名规则权威：`norms/AGENTS-skill.md` §二。
