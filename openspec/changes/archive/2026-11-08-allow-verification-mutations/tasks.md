# Tasks

> 文档影响分析（`AGENTS-docs.md` §三）：本变更为规范 / 标准文本修订，映射表无命中行（非 API / 特性 / 配置 / 架构 / 愿景 / 安装 / 破坏性变更），`docs/` 顶层无需变更；迭代层三件套随任务 1 落地。
> 证据口径：纯文本修订，验证以现有守卫（检查器 + pytest）为准，不跑目标机部署。
> 引用基准：下述路径按 AndOps 仓库根解析。

## 1. 迭代三件套

- [x] 1.1 建立 `dev-notes/2026.11-allow-verification-mutations/`：`README.md`（迭代索引 + 页脚身份锚：分支全 ref + 批次）+ `requirements.md` + `design.md` + `test-plan.md`（结构以 `skills/_shared/templates/dev-notes/` 三模板为唯一权威；test-plan 三层表态 `not_needed` 带非空理由——文档 / 规范型迭代；R-<n> 互引）。验证：三件套二级标题集合 ⊇ 模板骨架集合；无 `<占位>` 空壳节；test-plan 以 R-<n> 引用需求项。

## 2. 安全地板修订（单一权威）

- [x] 2.1 改 `skills/_shared/references/safety-redlines.md`：§二 L19 后新增「测试验证类受控变更动作」豁免条（五门槛：依据在先 / 目标锚定 / 自愈可逆 / 探针取证 / 执行留痕；任一不满足回落人工代执行通道）；页脚 最后更新 2026-11-08、版本 1.9 → 2.0。验证：`python skills/_shared/tests/check_norms.py . --format text` 0 错；人工核对五门槛齐备、L16–L18 与 L20 原文未动。

## 3. verify-standards 人工代执行通道

- [x] 3.1 改 `skills/and-feature-qualify/references/verify-standards.md`：受阻处置语义段（步骤状态三态表之后）补「人工代执行通道」小节——指针 `safety-redlines.md` §二豁免门槛、标注要求（执行人 + 时间入证据）、两条 [禁止]（不得替代应经入口执行的动作 / 不得绕过豁免门槛）；页脚版本 2.4 → 2.5、最后更新。验证：`python skills/_shared/tests/check_verification_pipeline.py` 与 `python skills/_shared/tests/check_skill_contracts.py` 均 0 错。

## 4. 装配面副本同步

- [x] 4.1 同步 `.opencode/skills/_shared/references/safety-redlines.md` 与 `.opencode/skills/and-feature-qualify/references/verify-standards.md`。验证：`python skills/_shared/tests/check_skill_copy_sync.py` 退出 0。

## 5. 守卫全量复核

- [x] 5.1 全量守卫复核：`check_norms.py` / `check_skill_contracts.py` / `check_skill_copy_sync.py` / `check_verification_pipeline.py` / `check_no_action_verbs.py` / `check_skill_residue.py` 全 0 错；`pytest skills/_shared/tests/test_check_norms.py skills/_shared/tests/test_check_skill_contracts.py skills/_shared/tests/test_check_verification_pipeline.py` 全绿；人工 diff 确认红线 L13–L18、L20 及 §三–§五零改动。
