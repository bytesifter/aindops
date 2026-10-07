# Design

## Context

见 `proposal.md` — Why。承载本设计的现状与约束：

- 收口三件套的行为契约分布在多层；各产物的层落点见 `norms/AGENTS-skill.md` §六（归属与落点），涉及 `skills/_shared/*.py`、`skills/_shared/references/*-contract.md`、`skills/<s>/references/*-standards.md`、`skills/<s>/SKILL.md`、`.opencode/andops.yaml`。
- 现症：同一主题多处复述且强度不一（master 脏：`classify-contract` 的 `add -A` vs `integration-standards` 的「仅本次产物」vs `and-admit` spec 的「按锚点提交」）；声明面 `.opencode/andops.yaml` 被 7 处引用却**无生产者**，且当前缺 `skills.and-tidy.idle_days` 键（空头键）。
- 存量约束：老项目**只能 `and update`**，不会重跑 `and init`；`and update` 当前仅同步 AGENTS.md/commands/skills，无 backfill 能力，且无部署清单/版本戳。
- 团队元规则约束：`AGENTS.md §六.1/§六.7`（层归属/主题单一权威）、`§六.5`（默认值分离）；愿景约束：`docs/process-vision.md §四`（运行域 / 出域交接）。

## Goals / Non-Goals

**Goals:**

- 建立**分层独占边界**，消除跨层复述与越权（动作归 skill 策略层，数值归项目声明层）。
- 让 `.opencode/andops.yaml` 成为**唯一声明面且必有生产者**（init 建、update backfill）。
- 消除已观测的三个不收敛病症的病根：master 脏双权威、seed 契约漂移、声明面缺生产者。
- 使边界**可确定性校验**，防止再漂。

**Non-Goals:**

- R2 范围：悬停态与出域上抛、会话时间信号契约（更新时间语义 / 缺失默认 / 回退等价）、`and-tidy` 的 `only` 定点回收。
- 不改 `deploy/deploy.sh`（项目实现，域外）——本设计只补「契约-实现一致性校验」能力。
- 不引入新能力（capability）；声明面投递归属既有 `andops-cli`。

## Decisions

### D1 分层落点（引用规范）

各产物的层落点见 `norms/AGENTS-skill.md` §六（归属与落点），本设计不复述。本 change 以其为定位依据——**状态归机制·契约、动作归策略、数值归声明、编排归 SKILL**，据此修 master 脏双权威（D2）、`idle_days` 落位（D3）、声明面生产者（D4）。

### D2 master 收口动作单一归 `and-admit`

`classify` 只输出 `{is_master, dirty, owner:"and-admit"}`，删除动作正文（含 `add -A`）；动作与「仅本次产物 / 超范围停下」只在 `integration-standards`（skill 策略层）定义。

**选择理由**：master 脏的**状态**是共享事实、**动作**是本 skill 策略；两者分属不同层。当前共享契约层越权写动作，与 skill 策略层冲突。
**备选**：保留 `classify` 的 `add -A`、改 skill 策略层从之——违反「动作归策略层」，且会让共享引擎携带不可移植的项目动作。

### D3 `idle_days` 进入项目声明面（方案 A）

```
   cli/templates/andops.yaml.template   <- 团队默认值 2 的载体
             | init / update scaffold
             v
   .opencode/andops.yaml  skills.and-tidy.idle_days: 2   <- 唯一【声明】(项目可改)
             | SKILL 解析: 本次输入 > 项目声明 > (failsafe)
             v
   worktree_classify.py  --idle-days <必传>   <- 只读, 无内嵌常量
```

**选择理由**：`idle_days` 属「可迭代默认值」（§六.5），声明到项目声明面才使「唯一声明」成立；团队默认寄于 scaffold 模板，既不进机制层常量、也不让 skill 依赖项目规范体系（`agents-defaults.yaml`）。
**备选**：方案 B（留作 skill 默认、删契约引用句）——改动小，但默认值又退回散落，且放弃项目级覆盖。

### D4 声明面投递：manifest + init scaffold + update backfill

`.opencode/` 分四类：

| 类 | 例子 | init | update |
|----|------|------|--------|
| `and-*` 命名空间 | commands/skills 副本 | 建 | 覆盖刷新 + 退役清理 |
| AndOps 私有面 | `.andops-manifest.json` | 建 | 拥有并更新 |
| 项目声明面 | `andops.yaml` | 从模板 scaffold | 缺失 backfill、存在仅校验键、**不覆盖项目值** |
| 其它 | 用户自建 / openspec-* | 不碰 | 不碰 |

manifest 记录部署面清单 + CLI 版本 + 清单结构版本；缺失即视为旧版安装并重建。

**选择理由**：存量只能 update，故 backfill 必须落在 update；无清单则 update 无法"期望面/版本感知"，无法安全迁移。manifest 同时充当 update 的声明面白名单来源（安全边界由"仅前缀"扩为"前缀 ∪ 白名单"）。
**备选**：内建硬编码清单（无 manifest）——面少时够用，但无法版本感知迁移；本变更取 manifest。

### D5 部署面准入

新增部署面 / 声明面时，[必须] 同时定义 `init`（新建）与 `update`（backfill + 校验）通道并登记清单，否则视为未完成（存量不可达）。本 change 的应用：`.andops-manifest.json` 登记声明面、`and update` 承担存量 backfill（D4）。

### D6 一致性校验（确定性）

新增检查：① 共享契约不得出现执行动作动词（`add -A` / `branch -d` / `merge --no-ff` / `kubectl`）；② 默认常量不得散落在 skill 策略 / 共享契约 / 编排层；③ 声明面键存在性（空头键检测）；④ `.opencode/skills/` 副本与 `skills/` 源同步。**选择理由**：边界若无校验会再漂；这些都可脚本化（`skills/_shared/tests/` 已有先例）。本 change 的应用：落为 `skills/_shared/tests/` 下脚本（tasks 第 4 组）。

## Risks / Trade-offs

- [跨多文件编辑，易漏改某处复述] → 用一致性校验脚本（D6）+ 反例回归（master 脏 / in-progress tier / seed 语义）兜底。
- [**BREAKING**：`classify` 去掉 `add -A`] → 只删动作、保留状态判定；消费方（and-admit）同步改，回归测试覆盖。
- [**BREAKING**：`--idle-days` 改必传] → SKILL 必须解析项目声明面后传入；缺键走 failsafe 并提示，测试覆盖。
- [**BREAKING**：update 命名空间边界放宽] → 白名单严格列举（仅声明面 + 清单），用户文件仍一律不动；场景锁定。
- [存量需一次 `and update`] → 这是唯一通道，属预期迁移成本；写门禁保证可控。
- [键补齐可能扰动 yaml 格式/注释] → 只补缺失键、不覆盖存在值；格式保真为待定项（见 Open Questions）。
- [源仓库自身也需补齐声明面] → 本变更内含对其 `.opencode/andops.yaml` 的补齐。

## Migration Plan

1. 合并后：源仓库 `.opencode/andops.yaml` 补齐 `skills.and-tidy.idle_days`（手改或经 `and update`）。
2. 存量项目：执行一次 `and update` → backfill `.opencode/andops.yaml` + 写 `.andops-manifest.json` + 刷新副本。
3. 校验：跑 D6 一致性校验脚本，确认无越权动作动词、无散落默认、无空头键、副本同步。
4. 回滚：本变更为契约/约定变更，回滚 = revert 相关提交；新增的声明面与清单本身无破坏性，可保留。

## Open Questions

- 键补齐全文件重写 vs 局部插入：默认取「只做最小插入、保留原格式与注释」，若实现成本过高可退化为"仅报告不自动补"。可在实现期决定，不影响 spec 与任务拆分。
