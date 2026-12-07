# Design

## Context

动机见 `proposal.md - Why`。现状与约束：

- **实现**：`skills/_shared/localenv/scripts/lib/config.ps1:222` 读共享节 `skills.aind-localenv`；`:268` 逐键覆盖用 `skills.aind-localenv.<key>`；`:227-228` 的退役检测只有单值 `skills.and-host-govern`（用字符串拼接避免活跃面出现旧名）。
- **文档**：`skills/aind-localenv-clean/SKILL.md:78` 写 `skills.aind-localenv-clean.*`；`skills/aind-localenv-migrate/SKILL.md:54` 写 `skills.aind-localenv-migrate.*`（回退 `.clean.*`）——与实现不一致，照文档声明即静默失效。
- **测试**：`skills/_shared/localenv/tests/docs-consistency.test.ps1` D5 只解析 `.opencode/aindops.yaml`（旧名兼容 `.opencode/andops.yaml`）；本仓装配面是 `.dsh/aindops.yaml`，两者都不存在 → `$andopsText = ''` → 整段断言静默跳过；旧名列表只含 `and-host-govern` / `and-host-clean`。
- **声明面**：`.dsh/aindops.yaml` 已声明 `skills.aind-localenv`（`age_days` / `scan_depth` / `unknown_min_bytes` / `max_suggestions` / `file_cap` / `subtree_seconds` / `deny_list`），键本身正确。

结论：实现与声明面已对齐，错的是**文档**、**退役告警覆盖面**与**一致性测试的读面**。

## Goals / Non-Goals

**Goals:**

- 唯一声明键（`skills.aind-localenv`）在实现 / 文档 / 测试 / 声明面四处一致。
- 旧键（旧名与文档旧键）命中时有明确告警与迁移提示，不再静默走兜底。
- 一致性测试在本仓真实装配面上生效，找不到声明面时显式失败。

**Non-Goals:**

- 不改 catalog、清理 / 迁移行为、参数默认值与兜底值。
- 不新增能以声明覆盖的键。
- 不改 `aind-localenv-clean` / `aind-localenv-migrate` 的能力边界与分类。

## Decisions

**D1 唯一键 = `skills.aind-localenv`（clean / migrate 共享一节）。**

`deny_list` 是清理与迁移**共用的硬地板**，拆成两节会让地板分叉（clean 加了条目 migrate 不生效）；两者共用同一 catalog 边界与同一组参数，共享节是唯一自洽形态。

备选（否决）：每 skill 独立节（`.clean` / `.migrate`）——地板重复维护且必然漂移；实现改读分节——需迁移既有声明且无行为收益。

**D2 文档改键、实现不改。**

实现已读共享键并支持逐键覆盖；唯一错源是两处 SKILL 文档与可能存在的 references 复述。改文档即可让「照文档声明」生效。

备选（否决）：实现兼容 `.clean` / `.migrate` 三种读法——制造多源解读，反而更难复核。

**D3 退役告警闭集 = 四个旧名 + 两个文档旧键，命中即 warn 且不解析。**

- 旧名：`skills.and-host-govern` / `skills.and-host-clean` / `skills.and-localenv-govern` / `skills.and-localenv-clean`（改名前的两代）。
- 文档旧键：`skills.aind-localenv-clean` / `skills.aind-localenv-migrate`（本 change 修正的错误键）。

命中任一 → warn「检测到旧声明键 X，请迁移至 skills.aind-localenv（旧键不再解析）」，继续走兜底（[禁止] 静默）。理由：F-103 的实证就是「声明在、但被静默忽略」，告警是唯一的用户可见面。

备选（否决）：只保留最早一代 `and-host-govern`——覆盖面不足，正是本条问题的成因。

**D4 一致性测试读声明面根并 fail-closed。**

解析顺序：`.dsh/aindops.yaml`（本仓 / DSH 装配面）→ `.opencode/aindops.yaml`（opencode 装配面）→ `.opencode/andops.yaml`（改名过渡兼容）。断言：`skills.aind-localenv` 节存在；六个旧键 0 命中；报告实际使用的声明面路径。三者皆无 → 显式失败并列出期望路径（[禁止] 静默跳过）。

理由：测试在本仓跑，`.dsh` 才是真实装配面；静默跳过使门禁形同虚设（F-103 实证）。

**D5 不改行为与默认值。**

本 change 只修声明面（文档键名 / 告警覆盖面 / 测试读面）。catalog 与清理逻辑、兜底数值不动——行为变更另立 change，避免把声明修复与行为变更混在一次提交里。

## Risks / Trade-offs

- [目标项目按旧文档键声明] → 文档改键后旧声明不生效；退役告警闭集覆盖 `.aind-localenv-clean` / `.migrate`，用户能看到迁移提示；迁移说明写进两处 SKILL 的申报段。
- [测试 fail-closed 变噪声] → 无声明面的项目会红并提示期望路径；这是有意的（缺声明面本就不该静默通过），但错误信息 [必须] 列出三条候选路径与本仓实际装配面。既有 62 条漂移断言（探针机制 / 文档路径 / `.opencode/commands` 缺失）不属本 change，另记台账。
- [测试脚本读不到仓库文件] → `docs-consistency.test.ps1` 的 `$repoRoot` 层级在迁移后错位（指向 `skills/`）；本 change 顺带修为 4 层，否则 D5 之外整脚本都无从运行。
- [两装配面并存时优先级] `.dsh` 优先可能不是用户意图 → 测试报告「实际读取的声明面路径」，歧义可复核；本仓为 `.dsh`。
- [旧名活跃面泄漏] 旧名字面量 [禁止] 出现在活跃文件 → 沿用既有拼接写法（`'and-' + 'host-govern'`）构造旧名，避免改名终检红。
- [PowerShell 测试跨平台] 本 change 只改测试脚本逻辑，不改运行方式；验证在本机 `pwsh -File` 跑通。

## Migration Plan

1. 文档：`skills/aind-localenv-clean/SKILL.md`、`skills/aind-localenv-migrate/SKILL.md` 的解析链改为 `skills.aind-localenv.*`；两份 `references/` 中涉及键名的行核对（有则同改，无则记「无」）。
2. 实现：`config.ps1` 退役检测扩为六值闭集（拼接写法保留），warn 文案统一。
3. 测试：`docs-consistency.test.ps1` D5 改为声明面根解析 + 键存在断言 + 旧键 0 命中 + fail-closed。
4. 声明面：确认 `.dsh/aindops.yaml` 的键正确、六个旧键 0 命中（`grep` 拼接旧名）。
5. 验证：`powershell -NoProfile -ExecutionPolicy Bypass -File skills/_shared/localenv/tests/docs-consistency.test.ps1` 的 D5 组通过（其余既有漂移另记）；`config.test.ps1` 78/0；`check_skill_contracts` / `check_norms` / `check_skill_copy_sync` 绿。
6. 副本：`local_copy_sync.py` 同步 `.dsh/skills`。

回滚：`git revert` 本 change 提交；声明面无数据迁移（`skills.aind-localenv` 本来就在）。

## Open Questions

- 退役告警是否需要区分「旧名」与「文档旧键」两类文案（迁移动作不同：改机名 vs 改节名）：倾向同一文案 + 各自示例，实施时定。
- 目标项目若同时存在 `.dsh` 与 `.opencode` 两份装配面，测试读 `.dsh` 是否符合其意图：本 change 只记实际路径，跨装配面优先级另议。
