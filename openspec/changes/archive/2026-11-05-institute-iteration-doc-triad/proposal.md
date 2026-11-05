# Proposal：institute-iteration-doc-triad

## Why

迭代三方案（产品方案 requirements / 技术方案及实现 proposals / 测试方案及实现 test-plans）的落点规范早已声明（`AGENTS-docs.md` §1.8 + :110 权威边界 + :173 requirements 触发条款），但执行面从未跟上：实测 195 个归档 change 中 requirements 仅 12 个散点、proposals **0 个**（从未有一次提交，被 openspec design.md 顶替）、test-plans 29 个；3 轮 admit、5 次门禁命中全部因「测试计划缺失」被拦——而计划在 skill 与钩子层面**无作者**：qualify 全文 0 处提及 test-plans，钩子表 0 条指向计划，`openspec/config.yaml` context 的 dev-notes 清单漏 `test-plans/` 与 `proposals/`。规范声明了产出，流程没有任何环节负责产出，也没有任何门禁校验齐备。用户已拍板：三类工作由人显式声明、文档沉淀 dev-notes 按迭代组织、门禁判据 = 准出/准入时刻三样在 worktree 里齐备且上下对齐（产出时机不钉死）。

## What Changes

- **规范触点**：`AGENTS-docs.md` §1.8 补 proposals 的产出义务条款（现状 requirements 有 :173 触发条款、proposals 零义务）+ 新增对齐语义小节——机械面：三目录同名 feature 目录 + 互引可 grep；语义面：R 项 → 技术决策 → needed 测试层通过标准的链覆盖，AI 判定留痕。
- **引擎触点**：`skills/_shared/worktree_merge_check.py` 扩展三方案存在性机械检查（同名目录 + 文件在 + 互引 grep），输出加 `docs_triad` 字段；fail-closed——任一缺即门禁不通过。
- **skill 触点**：`and-feature-qualify` [门禁] 区与 `and-feature-admit` 同语义加三存在校验，判据按 Change A（align-skill-norm-pointer）确立的指针模式写——skill 引用 AGENTS-docs §1.8 判据，不复述。
- **声明面**：`openspec/config.yaml` context 的 dev-notes 清单补 `test-plans/`、`proposals/`。
- **顺路小账（引擎侧）**：`FINGERPRINT_EXCLUDES` 加 `dev-notes/governance/`——治理报告不是被测代码，排除后消除 T2 回写导致的 master 证据自指过期。
- **粒度与节奏**：per-change（每个 change 自备三样，与「禁止跨 change 混放」同向）；一步到位 fail-closed（在途 change 被拦即提醒，不设过渡期）。
- 无 **BREAKING**：门禁收紧属行为收紧，无接口变更。

## Capabilities

### New Capabilities

（无——本仓按宪法 §六.9 不设能力 spec，本 change 声明 `skip_specs: true`。）

### Modified Capabilities

（无——流程契约变化落在 norms 与 skill/引擎，非 openspec spec 层行为。）

## Impact

- `norms/AGENTS-docs.md` §1.8（proposals 义务 + 对齐语义小节）
- `skills/_shared/worktree_merge_check.py` + `skills/_shared/tests/test_worktree_merge_check.py`（docs_triad 检查 + FINGERPRINT_EXCLUDES）
- `skills/and-feature-qualify/SKILL.md`（[门禁] 区）、`skills/and-feature-admit/SKILL.md`（同语义校验）
- `openspec/config.yaml` context（dev-notes 清单补全）
- 在途 change 影响：fail-closed 生效后未备齐三样的 change 准出/准入即被拦（含本 change 之后在途的存量迭代），须补齐后过门——义务向前生效
- **明确不做**：0/195 的 proposals 存量补课（成本高、价值低，义务向前生效即可）；`AGENTS-test.md` §三 不动（:98 已写「准出与合并门禁只认计划表态」，规范已要求）；空壳/detached worktree 残留归 and-env-tidy
- **依赖**：Change A（align-skill-norm-pointer）先行——本 change 的 skill 校验面以 A 确立的指针纪律写，避免落地即违约
