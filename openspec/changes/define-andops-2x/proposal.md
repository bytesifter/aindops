# Proposal

## Why

AndOps 1.x 的 docs、skills、norms 已形成四套并行 taxonomy：docs 的「四业务域 / 五层 / 13 skill / A-B-C 三时间线」、`AGENTS-skill.md` 的「流程类 / 能力类」、问题与需求台账的「F-xx / D-xx」、报告的「每 skill 一套模板」。它们各自成立，但互不映射，导致：

- 同一判定（准入 / 准出）在 qualify 与 admit 两份标准里重复，语义漂移；
- 同一盘点（worktree / 分支 / 会话 / ns / 镜像）在 tidy / worktree-audit / env-ready / machine-manage 多处重复；
- 同一登记（F 项）在 admit / tidy / discard 三处「顺手」；
- 同一报告格式在多个 skill 里各自演化；
- 规范全单源远引，业务项目无法调整语言 / 代码规范。

AndOps 2.x 的目标是**一套系统模型 + 多个投影**：5 条线（对象生命周期）、8 条缝、6 档权限、mode 级类型、契约族（报告 / 证据 / 声明 / 台账 / 回收 / 规范归属）、carrier（skill / entry / CLI），并把 docs 重构为 6 类文档模型（charter / architecture / technical / guide / reference / getting-started）。

## What Changes

- **系统模型**：新增 5 线（交付 / 环境 / 知识 / 治理 / 分发）、8 缝、6 权限（observe / assess / prepare / execute / gate / destroy）、mode 级类型（一个 skill = 一组 mode；一个 mode = 格子或路径）。
- **docs 重构（原地重写、一文件一主题、6 类模型）**：`docs/README.md` 文档地图；`architecture/system-model.md` 单一权威；`architecture/lines/*`、`architecture/contracts/*`、`technical/*`、`user-guide/*`、`reference/*`；1.x docs 由 tag `v1.1` 保留，不在工作区并存。
- **skill 提炼 / 整合 / 拆分**：保留 14 个 skill；新增 `and-feature-assess`（准入准出判定器，能力，出 findings + 建议处置，流程仍持放行）；新增 `and-workitem-ledger`（F/D 登记 / 定级 / 关闭，能力）；把环境盘点归一到 `and-worktree-audit`，`and-env-tidy` 拆为「盘点（能力）/ 处置（流程）」；不合并 qualify / admit（入口与写权限是安全边界），不合并 5 审计（判据域不同）。
- **规范归属**：core 契约（单源指针）/ business 约定（副本，业务可改）/ 声明值（data）；混合文件 `AGENTS-test` / `AGENTS-docs` 拆 core 契约 + business 约定；`AGENTS-writing` 语言政策归 core、文风归 business；`and init/update` 复制 business 规范并按哈希 blocked / refresh。
- **契约族**：report（envelope + 每缝 schema + renderer / validator）、evidence、declaration、ledger、reclaim、safety、verification、norm-ownership；报告不建生成 skill。
- **分阶段落地**：P0 架构冻结 → P1 契约族 → P2 mode 声明 → P3 判定器 → P4 环境盘点归一 → P5 治理台账 → P6 docs + 规范分发 → P7 release（本轮仅占位，不实现）。

**BREAKING**：

- 业务项目根 `AGENTS.md` 从「纯指针」变为「组合根」（core 指针 + business 规范 + 声明值三段）。
- `docs/` 1.x 文档整体替换为 2.x 结构；旧路径不保留。
- `AGENTS-test` / `AGENTS-docs` 拆分为 core / business 两文件，引用面需改指。

### 非目标

- 不实现 `and-version-release`（P7 占位）。
- 不新增知识线生产者（需求 / 方案生产者，另行立项）。
- 不合并 5 审计 skill，不合并 qualify / admit，不拆 machine-manage / env-ready。
- 不改运行时行为（P0-P2）；P3-P5 的行为改动以 mode / 契约 / 判定器为主，部署入口与安全红线不动。
- 本 proposal 不写 docs 正文；docs 更新在 apply 阶段按 tasks 执行。

## Capabilities

### New Capabilities

- 不适用：本仓 `openspec/` 不设 specs（`AGENTS.md` §六.9），`.openspec.yaml` 已声明 `skip_specs: true`；本 change 是体系与文档重构，spec 层无新增 / 修改行为。

### Modified Capabilities

- 不适用（同上）。

## Impact

- **docs**：`docs/README.md`（新）、`charter.md`（重写）、`architecture/*`（重写 / 拆分）、`technical/*`（mode / report / engine）、`user-guide/*`（project-owner / operator / maintainer）、`reference/*`（mode-matrix / report-schemas）、`getting-started/*`（2.x 接入）。
- **norms**：`AGENTS.md`（组合根 / 归属标记）、`AGENTS-skill.md`（mode 级类型 + 能力可出建议不可放行）、`AGENTS-test.md` / `AGENTS-docs.md`（core / business 拆分）、`AGENTS-writing.md`（语言 core / 文风 business）、新增 `norms/business/*` / `cli/templates/norms/business/*`。
- **skills**：`and-feature-assess`（新）、`and-workitem-ledger`（新）、`and-worktree-audit`（扩环境盘点）、`and-env-tidy`（拆盘点 / 处置）、`and-feature-qualify` / `and-feature-admit`（改为「评估器 → 流程放行」+ 台账接线）、`and-feature-discard`（台账 / 盘点接线）；其余 skill 补 mode 声明。
- **CLI / 模板**：`and init/update` 复制 business 规范 + 哈希 blocked / refresh；`cli/templates/AGENTS.md.template` 变组合根；`cli/templates/norms/business/` 新增。
- **检查器**：`check_skill_contracts.py`（mode 声明断言）、`check_business_norms.py`（新）、report / ledger validator；`check_norms.py` 保持 core 校验。
- **无运行时行为变化**：P0-P2 零行为；P3-P5 只改判定 / 盘点 / 登记编排，不改部署入口与安全红线。
