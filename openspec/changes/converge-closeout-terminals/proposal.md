# Proposal

## Why

收口链上有两条异常路径**只记账、无终态**，于是残留自我复制：

1. **归档**：change 的 spec delta 目标 capability 已随改名退役（`and-machine` → `and-machine-manage`、`and-qualify` → `and-feature-qualify`）时，`openspec archive` 每次报"目标 spec 不存在"，admit 按标准记一行异常就继续——`openspec list` 里 2 个 complete change 永远不收敛，每轮收口都重复报告。
2. **回收**：安全地板写"删除前 [必须] 保证其代码工作已入 git"，执行层被简化成"工作树脏就不删"。但真正的不变量是**不可丢失**而非**干净**：内容若能由 git 对象库完整还原，删除并不丢任何东西。判据错位导致本可安全删除的工作树被永久保留。同时 OpenCode 在 Windows 上 `DELETE` 的实际终态是"注册已移除 + 内容已删 + 目录空壳 + 孤儿记录"，标准却要求"保留原状"，无法执行，只能把空壳一代代交给看管方。

为何现在修：本机已积累 1 个被误判为"必须保留"的工作树、2 个永不归档的 change、14 个空壳目录与 15 条孤儿记录。不修判据，下一轮仍会长出同样的残留。

## What Changes

- **归档裁定三态**：delta 目标 capability 已退役时——内容已被后续 change 覆盖 → 以**不应用 delta** 的方式归档（`--skip-specs`，或移除 delta + `skip_specs: true`），并在 change 内记 `superseded-by` 与理由；行为仍未落地 → 停下交人；归档报错 → 记异常（现状保留）。[禁止] 把旧 delta 改写指向新 capability（会降级现行 spec）。
- **回收判据改为可还原性**：「删除前 [必须] 保证代码工作已入 git」补可判定口径——无未跟踪文件 + 每个修改文件的内容等于某 ref 可达的 blob（在 spec 中声明由工具拥有、且不承载人工改动的生成物除外，如部署清单）+ 删除的文件受 HEAD 跟踪；三条全满足即可删（**脏不构成阻断**）；任一不满足 → 保留并记原因。
- **回收终态四项核查**：`git` 注册 / 目录内容 / 目录节点 / OpenCode 记录。注册已移除且目录为空 → 判「空壳残留」，[必须] 清空目录（普通 `rmdir`，非 git 动作）并核验记录（目录不存在后 OpenCode 重启自动回收，未重启记「记录待回收」）；目录仍非空 → 保留并交 `and-env-tidy`。保留 [禁止] `git worktree remove` / `--force`。
- **孤儿记录兜底可执行**：`and-env-tidy` 对「目录空且非活跃/当前会话落点」的孤儿记录，从"只给人工一次性指引"改为**可清空壳**的常规兜底；非空目录或被活跃会话引用者仍保留。
- **一次性 backlog 清理不属本 change**：由落地后的收口 / 看管按新规则执行（master 侧动作，避免跨执行入口）。

## Capabilities

### New Capabilities

无。

### Modified Capabilities

无（`skip_specs: true`）。理由：`and-feature-admit` 与 `and-env-tidy` 的 spec 均为**指针式采用声明**，并各自声明「行为正文变更不同步 spec，行为规则只维护在 skill 内部 `references/`」；本 change 只改 `references/` 正文，按该声明不产生 spec delta。仓库先例：`extract-verification-pipeline-contract` 同样以 `skip_specs` 改写多个 skill 的行为标准。

## Impact

- 标准正文：`skills/_shared/references/safety-redlines.md` §三（删除动作的判据与终态）、`skills/and-feature-admit/references/integration-standards.md` §四（回收）与 §五（归档）、`skills/and-env-tidy/references/governance-standards.md`（孤儿记录兜底）。
- skill 入口：`skills/and-feature-admit/SKILL.md` 的回收义务与 `skills/and-env-tidy/SKILL.md` 的兜底表述改为指针，不复述规则正文。
- 行为：收口遇到上述两类对象时从"记异常/永久保留"变为"有裁定、有终态"；不改变合并门禁、安全红线与执行入口。
- 验证：`skills/_shared/tests/check_norms.py`、`check_skill_self_ref.py`、`check_no_action_verbs.py` 等守卫须保持 0 违规；无运行时行为变更。
