# Proposal: audit-norm-meta-injection

## Why

根 `AGENTS.md` §六「体系元规则」33 行 / 5,771 字节，占根文档 30.4%，无条件常驻每次会话。而它自身的注入判据（§六.8 Q2 三档：代价高 → 常驻、代价中等 → 钩子表检查、代价低 → 路由指向）在当前落点结构下**不可执行**：钩子表（`norms/flow/AGENTS-workbench.md` §三）12 行检查全部挂在 openspec 阶段（propose / apply / update / archive），依据列零条指向根 `AGENTS.md` §六；而元规则的违反时机是「写 / 改 `AGENTS-*.md`」——两个时机不相交，中间档没有落点，于是十条元规则全部停在常驻档。

这是**判据与落点之间的结构性缺口**，不是措辞冗余：规范自己给出了降档判据，却没有承接该档位的加载面。后果是每次会话为「写规范时才需要的作者判据」持续付费，且该部分无任何机械锚点。

## What Changes

- **§六 二分（保留读者遵守面）**：`AGENTS.md` §六 只保留——四家族表 + 归族规则 + 检查器声明 + §六.1–§六.10 各 1 句判据 + §六.8 的 `Q1` / `Q2` / `Q3` 字母锚短句 + 元数据尾。
- **新增作者面规范文件**：`norms/core/AGENTS-norm-authoring.md`（核心层，触发型加载）承接从 §六 迁出的细则——准入三问全文（Q1 归属含作者集判据 / Q2 三档与落点表 / Q3 引用）、§六.6 事实纪律细则（未核实事实的处理、平台标注、一次性迁移记录禁令与修订记录豁免）、§六.4 引用方向条件判定细则（本地完整表述 / 出处闸门先例 / advisory 清单化口径）、§六.2 版本格式分派细则（**本批不迁，见下条**）、元规则增删流程（归族 → 准入三问 → 检查器映射更新 → 三处登记）。
- **§二 路由表登记**：`AGENTS.md` §2.2 成员表新增一行，加载条件 = 触发（新增 / 修改任一 `AGENTS-*.md` 规范正文，或裁决规范准入三问时）。
- **§六.8 Q2 补中间档落点裁决**：明确「元规则违反时机不在 openspec 阶段」→ 钩子表不适用，中间档落点 = 触发型规范文件（加载条件落在 §2.2），本条是本批的核心裁决，也是 `T-36` 复议前置的解除条件。
- **编号冻结（硬约束）**：§六.1–§六.10 编号、标题、家族归属 **一字不动**；`Q1` / `Q2` / `Q3` 字母锚留守 §六.8（仅压短，不迁走）。理由 = `skills/aind-norm-audit/references/audit-standards.md` 按「一条一依据」枚举 §六.1–§六.10，另有 `AGENTS-writing.md` / `AGENTS-skill.md` / `norm-ownership-contract.md` / `AGENTS-workbench.md` 引用 `§六.8 Q1`；编号变动会让 `norm-anchor-resolves` 当场报红。
- **§六.2 例外（跨批协调）**：本批**不**迁 §六.2 的版本格式分派细则（约 120 字节，为 §六 总量的 2%）。该行同时被批次 ⑤ 的 `F-112`（`clarify-skill-file-version-format`）裁决，两批改同一行会在合并时撞车。细则迁移由 `F-112` 落地后接续，本 change 在 design 写明承接项。
- **承接两项**：① `T-36`（规范侧加载面体积治理）的复议触发点是「D-34 档位裁决落地时」——本 change 落定档位后解锁其复评；② `D-35`（触发层机械信号）——新文件的触发条件仍需机械锚点，本 change 的 design 声明该触发面纳入 D-35 的信号设计范围。

## Capabilities

### New Capabilities

（无。本仓 `openspec/` 只作变更工作台、不设 specs，`AGENTS.md` §六.9；`.openspec.yaml` 已声明 `skip_specs: true`。本 change 为规范正文重组与注入档位裁决，不产生能力级行为契约。）

### Modified Capabilities

（无。同上。）

## Impact

- `AGENTS.md`：§六 重写（33 行 / 5,771 字节 → 约 22 行 / 2,600 字节）；§2.2 成员表新增 1 行。
- `norms/core/AGENTS-norm-authoring.md`：新增（规范写作判据正文，触发型加载）。
- `docs/reference/norm-map.md`：§3 主题清单新增 1 行（`check_norm_map.py` 要求地图 ↔ §二 ↔ 目录三方一致）。
- `skills/aind-norm-audit/references/audit-standards.md`：可能新增「元规则档位一致性」审计项（待设计裁决）。
- 不改：`skills/_shared/tests/check_norms.py` 的 `CHECKS` 映射（仍按 §六.x 条款号引用，编号冻结后无需改）；`norms/flow/AGENTS-workbench.md` §三 钩子表（本批裁决为「钩子表不适用元规则」，不新增行）。
- 下游影响：新文件随 `aind update` 分发；下游项目的 `norms/project/AGENTS-*.md` 同受本文件约束（§六 适用范围为「所有 `AGENTS-*.md`」）。

## 触碰路径

```text
AGENTS.md
norms/core/AGENTS-norm-authoring.md
docs/reference/norm-map.md
skills/aind-norm-audit/references/audit-standards.md
```
