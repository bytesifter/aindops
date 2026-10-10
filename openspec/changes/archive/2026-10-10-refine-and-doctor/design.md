# Design

## Context

动机见 `proposal.md - Why`。设计所需现状（本轮已核对）：

- `and-doctor` 现诊断 **L0–L6**（`skills/and-doctor/scripts/checks/check.sh`，302 行）：L0 工具面/漂移、L1 指针面、L2 声明面（`active`）、L3 机器声明面、L4 **审 `deploy/deploy.sh` 五动词 + `--json`/凭据**、L5 执行/目标前置、L6 机器运行时（委托可用性）。
- 声明面 `.opencode/andops.yaml` 现为 `active` + `skills.and-tidy.idle_days`；模板 `cli/templates/andops.yaml.template` 同。
- `converge-ops-deploy-contract`（已归档）把声明面砍到单字段 `active`，判据 = **"声明面 = 唯一不可推断的项目事实"**（明写"删 `test.*`，因为 integration/e2e 是入口 check/smoke，非声明"）。
- ops 三件套（`and-qualify`/`and-admit`/`and-tidy`）行为正文在各自 `references/`；其 `ensure-ready` = 探入口 `check --json`（`verify-standards.md` §五/§七），走就绪三态。
- 两类型实测：`andops` 有机器声明（`active: 101`）但**无** `deploy/`；`myagent` 有 `deploy/deploy.sh` 且 `active: 101`。
- `and-doctor` **无主 spec**（`add-and-doctor` 未归档，其 delta 在 `openspec/changes/add-and-doctor/specs/and-doctor/spec.md`）。

## Goals / Non-Goals

**Goals:**

- 三层**对象**边界清晰：配置（`.opencode`）/ 环境（部署环境）/ 机器（底座），各自只有一个判者。
- `and-doctor` 成为**配置层**的"诊断 + **智能修复**"。
- 环境适用性由**声明**（`env`）决定，替代存在性推断。

**Non-Goals:**

- ops 的"环境诊断能力化"（另起 change）、`and-machine`、`deploy/*` 实现、`deploy/*` 审计、**规范正文**（按用户指示本轮搁置）。

## Decisions

### D1 三层对象与能力矩阵

```
 层     对象                    诊断          引导          修复            运行
 ─────────────────────────────────────────────────────────────────────────────
 配置   .opencode 声明           and-doctor    and-doctor    and-doctor       -
                                                            (改文件=修配置)
 环境   本分支部署环境就绪         ops 三件套     ops 三件套     ✗ → and-machine   ops 驱动入口
 机器   机器底座（runtime/k8s）    and-machine   and-machine   and-machine      -
```

- 理由：**"修" = 变更状态**——要么改配置（文件），要么动机器。ops 既不动机器（红线 `[禁止]` 直连集群/机器），又不持配置声明，故**无修复能力**，只"诊断 + 引导 + 驱动部署"。

### D2 and-doctor 收敛到配置层

- 诊断面 = **工具面/漂移**、**指针面**、**声明面**（`active` + `env`）、**机器声明面**（`machines/<active>.env`）。
- **取消**原 L4（审 `deploy/*` 实现——本就不该由任何 skill 审）；**移出**原 L5（执行前置）/ L6（运行时）——归环境 / 机器。
- 理由：同一表面一处判；不越对象（不审实现、不判运行态）。

### D3 智能修复（配置层）

- 修复面（白名单）：`.opencode/andops.yaml`（`active` / `env` / 可迭代默认值）、`.opencode/machines/<machine>.env`。
- 方式：AI 读项目与机器 schema → **生成 / 修正**声明；经确认；幂等；**复检为绿**才算"配置完成"。
- 边界：[禁止] 覆盖项目已有值（只补缺 / 纠错）；[禁止] 机械安装（装文件 / 删退役 / 刷指针 → `and` CLI）；[禁止] 机器写（→ `and-machine`）。
- 备选"代跑 `and update`" → 否决：`and update` 的 `deployDeclaration()` 只生成空壳 + 回填**空头键**（`DECL_KEYS` 仅 `skills.and-tidy.idle_days`）、`deployMachinesFace()` 只建空目录——**它填不了 `active`，也不会建 `machines/<m>.env`**（缺"事实"）。

### D4 环境适用性声明 `env`

- `.opencode/andops.yaml` 增 `env: auto | skip`（缺省 `auto`）。
- 判据（过 D1 的"不可推断事实"门槛）：**缺标准入口 ≠ 不需要环境**——存在性推断的软肋正是这条（漏配会被误判为"不适用"）。
- 读者：`and-doctor`（配置层适用性）+ ops（环境层是否适用）——双读者，非死字段。

### D5 ops 最小读取 `env`

- ops 各 `references/` 的"环境层适用"判定改为：先读 `env`；`skip` → 记「不适用（已声明）」；`auto` → 维持现推断（就绪三态）。
- 不引入 ops 的环境诊断能力（Non-Goal）；仅一处读取点。

### D6 与 `add-and-doctor` 的关系

- `add-and-doctor` 未归档，其 spec delta 枚举了 L0–L6；本次收敛改变行为，但 skill spec 约定"行为正文变更不产生 spec delta"（本 change 设 `skip_specs: true`，与 `converge-ops-deploy-contract` / `add-machine-egress-declaration` 先例一致）。
- 处理：`add-and-doctor` 归档前，其 delta 应**收为指针式**（删枚举的 L0–L6），避免与收敛后行为矛盾；归并时机见 Open Questions。

### D7 规范搁置（已知债）

- 规范正文（`norms/AGENTS-deploy.md` §七 等）滞后于本设计；本轮不改，记已知债，后续 change 同步。

## Risks / Trade-offs

- [ops 读 `env` 的 spec 归属] skill spec 为"采用声明 + 指针"→ 不产生 delta；对齐既有先例。
- [`add-and-doctor` 的 delta stale] → D6 对账。
- [智能修复越界写坏配置] → 白名单（仅 `.opencode/` 声明面）+ 只补缺/纠错 + 经确认 + **复检**。
- [`env` 成为死字段] → 本 change 即落 doctor + ops 双读者。
- [取消 L4 后失去"入口契约质量"信息] → 那本属"审实现"，不在任何 skill 对象内；入口问题由 ops 驱动时暴露（非审计）。

## Migration Plan

- 无破坏性（新增 `env` 键，缺省 `auto` = 现行为）。
- 落地：改 `skills/and-doctor/`（check.sh 收敛 + 修复指令 + standards）；`cli/templates/andops.yaml.template` 与 `.opencode/andops.yaml` 加 `env`；三个 ops `references/` 加读取；`and update` 同步 `.opencode/` 副本。
- 回滚：`git revert`（文本改动，无数据迁移）。

## Open Questions

- `env` 是否需 **per-change** 维度（`.opencode` 是项目级文件）。默认项目级；per-change 属增强，可后置。
- `add-and-doctor` 的**归档与对账时机**（先归档旧范围再改，还是先改后归档）——属流程，可后置。
- ops"环境诊断能力化"change 的边界（另起）。
