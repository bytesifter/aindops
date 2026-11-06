# Proposal：wire-plan-stance-assembly

## Why

2026-11-05 两轮迭代在同一区域相撞立法：`institute-iteration-doc-triad`（master 侧：三方案为被验证对象、计入证据指纹、缺失阻断）与 `wire-test-plan-gate`（分支侧：计划不入指纹、qualify 计划读面提示不阻断）。宽松模式合并（`4eed2ab`，收口报告 20261105-195827）按文件取边：6 个冲突文件经用户确认取 master 侧，但 wire 对 `norms/AGENTS-test.md` §3.2 的修改因 master 未触及该文件而**无冲突干净并入**——结果是代码（引擎 `FINGERPRINT_EXCLUDES` + 测试断言）说计划**计入**指纹、法律（§3.2 措辞）说计划**不计入**，两套各自全绿的守卫（单测对齐引擎、norms 检查器查文本结构不查语义对齐）之间没有任何哨兵。同时暴露三处报告面缺位：其一，`integration-report.md` 模板（结构唯一权威，最后更新早于三方案立法）无三方案判定列、未合并原因枚举无三方案值、无语义对齐 AI 判定结论小节，而 qualify/admit 的 SKILL.md 均明文要求语义对齐结论写入报告；其二，qualify 侧「验证报告」被 verify-standards 引用 5 次作留痕落点但从未定义体例（无文件名、落点、模板），每轮临时发挥；其三，stance 豁免语义在 verify-standards §三/§六 存在，但 qualify 没有任何步骤去读计划表态段——豁免没有执行入口。

用户已裁决**终态 A**：三方案（requirements / proposals / test-plans）是被验证对象的一部分，计入证据指纹；取证后改动材料即证据作废重跑（AI 执行，代价可接受）。据此代码与测试无需改动，法律与报告面是对齐性施工。另经核实，195827 裁定留痕「wire 引擎增量由 master 更新版本承载」不成立（test-plans 指纹排除与 qualify 计划读面均未被 master 承载），须按 T2 规则勘误。

## What Changes

- **法律对齐（终态 A）**：`norms/AGENTS-test.md` §3.2 指纹语义措辞修正——移除「测试计划目录」的排除承诺，写入三方案计入指纹的理由（被验证对象、faf43de 教训）与「取证后至收口前材料冻结」的预期；引擎与测试不动（已是终态 A）。
- **模板补槽（admit 侧）**：`skills/_shared/templates/integration-report.md` 合并门禁表补三方案（`docs_triad`）判定列；「未合并（原因）」枚举补三方案值；新增「三方案语义对齐（AI 判定）」小节。
- **qualify 报告体例（终结幽灵概念）**：新增 `skills/_shared/templates/qualify-report.md`（结构唯一权威），`verify-standards.md` §八 定义落点 `dev-notes/test-reports/<feature>/qualify-report.md` 与必含区。
- **表态装配恢复（triad 语义版）**：`verify-standards.md` §二 加计划表态段读取（缺失 case 已被三方案门禁阻断，不设「提示不阻断」通道）；§三 落层装配优先级链（显式输入 > 计划表态 > skill 默认，偏离留痕）；`and-feature-qualify/SKILL.md` 同步指针句。
- **记账勘误**：`dev-notes/governance/20261105-195827.md` 按 T2 规则追加「更正」行（只追加，不改写 T1 判定）。
- 无 **BREAKING**：引擎与测试行为不变（已是终态 A）；法律与报告面为对齐性修正与假承诺纠正。

## Capabilities

### New Capabilities

（无——本仓按宪法 §六.9 不设能力 spec，本 change 声明 `skip_specs: true`。）

### Modified Capabilities

（无——变化落在 norms 措辞、报告模板与 skill 标准，非 openspec spec 层行为。）

## Impact

- 文件清单：`norms/AGENTS-test.md`、`skills/_shared/templates/integration-report.md`、`skills/_shared/templates/qualify-report.md`（新增）、`skills/and-feature-qualify/references/verify-standards.md`、`skills/and-feature-qualify/SKILL.md`、`dev-notes/governance/20261105-195827.md`（追加更正行）；改动命中 `skills/`，`.opencode/skills/` 镜像随 `local_copy_sync.py` 同步。
- 语义影响：取证后改动三方案 → 全层证据作废重跑成为**契约预期**——此前法律承诺相反，属纠正假承诺而非收紧。
- 在途影响：`add-agent-memory` 准入前分支树冻结（其证据指纹含三方案内容）；其 admit 若在本 change 落地后运行，集成收口报告按新模板出。
- 依赖：无前置 change；`add-agent-memory` 的准入收口在时间上与本 change 并行无冲突（其报告如用旧模板出，属存量兼容）。
