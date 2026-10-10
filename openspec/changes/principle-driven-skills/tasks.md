# Tasks

> 本变更为**规范 + skill 契约（纯文本）**变更，无 `cli/` 代码改动。文档影响分析（`./norms/AGENTS-docs.md` §三）结论：需更新 `docs/ops-skills-manual.md`（归任务组 4），`docs/process-vision.md` 不受影响（豁免）。不产生收口 / 归档指派任务。

## 1. 基础定义（运行层 · 共享）

- [x] 1.1 新增 `skills/_shared/references/base-definition.md`，写三节：**价值序**（安全 > 可追溯/正确 > 效率 > 便捷）、**不变量清单**（不可逆失败即停禁 `--force`；本轮产出必入 git 且达归属主干；对象/动作唯一 owner；决定留痕）、**委托边界**（触不可逆/红线 → 写死交人；可逆可记账 → AI 裁量并留痕）；`safety-redlines.md` 作为「安全地板」以**指针**引用（不复述其正文，§六.10）。验证：文件存在且含三节；`grep "safety-redlines"` 命中且为指针、无正文复述。
- [x] 1.2 将 `skills/_shared/references/safety-redlines.md` 头部定位改为「基础定义 · 安全地板」，指向 `base-definition.md`，版本 +1。验证：文件头含指针且「最后更新」日期更新；其红线条款正文不变。
- [x] 1.3 各 skill `SKILL.md` 的「安全红线」块补一行运行时指针至 `./_shared/references/base-definition.md`。验证：`grep -l "base-definition" skills/and-*/SKILL.md` 命中全部收口/看管 skill。

## 2. 规范判据（`norms/AGENTS-skill.md` §四）

- [x] 2.1 将 §四 由「脚本 vs LLM 边界」升级为「**不变量 / 流程 / 手段**」三分判据：不变量写死 + 配确定性校验；流程顺序关乎安全时写步骤；手段 `[禁止]` 写死、交 AI 依目标与基础定义决定；`[必须]` 每条 `[必须]`/`[禁止]` 可回答「守护哪条不变量 / 安全红线」；`[禁止]` 为单个边缘情况追加条款（规则增生）。验证：§四 含三分判据与两条自检；模态标记为 `[必须]`/`[禁止]`（无 `SHALL`/`MUST`，§六.3）。
- [x] 2.2 §四 `[必须]` 以指针指向运行层 `skills/_shared/references/base-definition.md`。验证：`grep "base-definition" norms/AGENTS-skill.md` 命中且为指针引用。
- [x] 2.3 合规自检：引用格式（`./norms/AGENTS-x.md §x.y`，§六.4）、元数据（最后更新 / 版本，§六.2）。验证：逐条 `grep` 通过；`python skills/_shared/tests/check_norms.py` 退出码 0。

## 3. 报告归属（skill 行为正文）

- [x] 3.1 `skills/and-tidy/references/governance-standards.md` §八：新增义务「运行末以**显式路径**提交并推送本轮自己产出的治理报告（领先则推）」，并定义提交 / 推送失败处置（记账、报告已在盘）。验证：标准含该义务与失败处置；`grep` 命中「提交」「推送」于 §八。
- [x] 3.2 `skills/and-discard/references/discard-standards.md` §废弃报告：同 3.1（运行末提交并推送本轮废弃报告）。验证：同上。
- [x] 3.3 `skills/and-admit/references/integration-standards.md`：① 不变量改写——由「唯一写主干的 skill」收敛为「唯一**合并 / 归档 / 收口主干结构**的 skill，证据类产物各产出者自提交」；② §六 口径对齐——证据类残渣不构成「超出本次产物」、保持「非证据类残渣 → 停下问人」兜底；③ §六 / §九 收口顺序改**两段提交**（T1 结构：合并 + 归档 + 收口结构提交 + 推送 → 集成验证 → T2 证据：集成报告 + `test-reports/master/` 提交 + 推送）。验证：标准含①②③；与 `specs/and-admit/spec.md` delta 的 MODIFIED 要求一致。
- [x] 3.4 `skills/and-qualify/references/verify-standards.md`：对齐「验证产物随分支提交」（语义不变），必要时补「证据产物由产出者自提交」的一致措辞。验证：标准无与 base-definition「产物必达」冲突的表述。
- [x] 3.5 同步四个 skill 的 `SKILL.md` 义务 / 停止纪律 / 与共享模块协作边界章，使其与新标准一致。验证：`grep` 确认各 `SKILL.md` 无「唯一写主干」旧表述、无与两段提交冲突的步骤。

## 4. 采用声明、镜像与文档

- [x] 4.1 保持 `openspec/changes/principle-driven-skills/specs/and-admit/spec.md` delta 与 3.3 的标准正文一致（分层采用声明 + 证据类残渣不阻断 + 集成验证证据留存）。验证：`openspec validate principle-driven-skills --strict` 退出码 0。
- [x] 4.2 同步镜像 `.opencode/skills/**` 与 `.opencode/commands/and-admit.md`（改源头后按 `and update` 或手工对齐）。验证：`python skills/_shared/tests/check_skill_copy_sync.py` 退出码 0。
- [x] 4.3 更新 `docs/ops-skills-manual.md`：采用声明由「唯一写主干」改为**分层**（结构归 `and-admit` / 证据各自提交推送），并补报告归属说明。验证：`grep` 确认手册无「唯一写主干」旧表述、含分层表述。
- [x] 4.4 在 `skills/_shared/tests/` 增一条**确定性不变量校验**（如校验产出报告的 skill 的 `references/` 含提交义务、或 `SKILL.md` 引用 `base-definition.md`），dogfood「不变量配确定性校验」。验证：新增检查脚本可运行且当前全绿；接入既有校验入口。

## 5. 集成自检

- [x] 5.1 契约校验脚本全绿：`check_norms` / `check_no_loose_defaults` / `check_declaration_keys` / `check_no_action_verbs` / `check_skill_copy_sync` 逐个退出码 0。验证：命令退出码全 0。
- [x] 5.2 `openspec validate principle-driven-skills --strict` 通过；`openspec validate --all` 通过。验证：退出码 0。
- [x] 5.3 场景走查（对照 `base-definition.md` 不变量）：模拟「`and-tidy` 产出报告后工作区含该报告」→ 验证报告由 `and-tidy` 自提交推送、`and-admit` 不再因**证据类**残渣停下；模拟「master 含他人未提交代码」→ 验证仍「停下问人」。验证：两场景结论与不变量逐条对齐，报告落 `dev-notes/test-reports/principle-driven-skills/`。
