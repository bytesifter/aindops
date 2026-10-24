# Proposal

## Why

audit 家族 5 个 skill（and-openspec-upstream-audit / and-design-system-audit / and-implementation-audit / and-norm-audit / and-article-validate）诞生于 2026-09 老模板，此后 `./norms/AGENTS-skill.md` 收紧（正文必含九章、frontmatter 许可集），SKILL.md 一直未回补；契约守卫 `check_skill_contracts.py` 只查五面对齐 / 旧名 / spec 指针式，章结构与 frontmatter 字段无机器守卫——守卫绿灯不等于合规（and-openspec-upstream-audit 五面全绿但缺 7/8 必须章）。历次收口（f2b54e3 / 5c526e5）均未覆盖此面，欠账持续累积。

## What Changes

- **5 个 SKILL.md 按九章模板重组**（目标 + 执行入口 / 入参 / 安全红线 / 义务 / 停止 / 标准驱动 / 反触发 / 与共享模块协作边界）：原工作流 Steps 改写为「义务」章的条目序列（`[门禁]` / `[义务]` / `[条件性义务]` 标记）；领域章（原语目录、八维度等）保留为额外章；`references/` 行为标准正文零变更；version 各 +0.1；按 skill 分 commit
- **2 个 flow 家族 SKILL.md 缺章回补**（apply 阶段守卫口径实测发现、经确认扩入）：`and-env-ready` 补「执行入口」「与共享模块协作边界」章、`and-machine-manage` 补「执行入口」章；内容从既有正文改写，既有章保留为额外章，version 各 +0.1，不建 spec delta（两者 spec 为指针式，本次不改其 references 标准正文与文件名）
- **frontmatter 清理**：and-openspec-upstream-audit 与 and-article-validate 删除规范未许可的 `cliHelp` 字段；and-openspec-upstream-audit `metadata.requires.bins` 修正为 `[python3]`（运行 `python3 lint.py` 却声明空集）
- **references 命名对齐落点表（§六 `*-standards.md`）**：`audit-criteria.md` ×3 与 `audit-dimensions.md` ×1 改名 `audit-standards.md`；5 份 SKILL.md 指针、4 份 spec 指针行、`check_norms.py` 一处描述字符串联动
- **守卫补位**：`check_skill_contracts.py` 新增两项机器检查——九章存在性（概念→标题模式匹配，模式表随脚本注 §三 依据）+ frontmatter 许可集（顶层 `{name, version, description, metadata}`、metadata 子键 `{requires, distribute}` 严格，超集报错）；占位 skill 以 description 含「占位·未实现」自我声明豁免；配套测试进 `test_check_skill_contracts.py`
- **规范两处微编辑**（`./norms/AGENTS-skill.md`，按 §六.9 走 skip_specs 不建行为 spec）：§四加一句澄清——守护对象为 LLM 自身裁量行为、无动作路径可卡的不变量，以「显式 `[禁止]` + 判定标准进 references + 报告留痕供人工覆核」为替代守护，能配确定性校验的仍须配；§二点名 `metadata.distribute: false` 为「仅本仓」正式标记

## Capabilities

### New Capabilities

（无——本次不改任何行为语义，不新增能力。）

### Modified Capabilities

- `and-openspec-upstream-audit`：指针式 spec 的指针行随 `references/audit-criteria.md` → `references/audit-standards.md` 改名同步（Requirement「行为标准权威指针」及其两个 Scenario 内嵌旧文件名）
- `and-design-system-audit`：同上（`audit-criteria.md` → `audit-standards.md`）
- `and-implementation-audit`：同上（`audit-criteria.md` → `audit-standards.md`）
- `and-norm-audit`：同上（`audit-dimensions.md` → `audit-standards.md`）

（and-article-validate 指向的 `red-lines.md` / `sources.yaml` / `engine.py` 均不改名，SKILL.md 重组不动 spec 指针，无需 delta。）

## Impact

- **skills/**：7 份 SKILL.md 重组 / 补章 + frontmatter 清理；4 个 references 文件改名
- **skills/_shared/tests/**：`check_skill_contracts.py` 扩两项检查；`test_check_skill_contracts.py` 增测试
- **norms/AGENTS-skill.md**：§四、§二 各一处微编辑（规范内容变更，skip_specs）
- **openspec/specs/**：4 份指针式 spec 经本 change delta 同步指针行
- **.opencode/skills/** 分发副本：不手改，由 `and update` 在收口同步
- **在飞 change**：`upgrade-buildkit-and-realign-gc-policy` 为 buildkit/gc 域，预计无旧文件名引用；按 `./norms/AGENTS-skill.md` §二改名纪律精神，合并前核对一次
