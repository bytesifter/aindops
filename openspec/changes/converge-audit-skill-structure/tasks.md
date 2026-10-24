# Tasks

## 1. 规范微编辑（守卫与回补的依据先行）

- [x] 1.1 编辑 `norms/AGENTS-skill.md` §四：加一句澄清——守护对象为 LLM 自身裁量行为、无动作路径可卡的不变量，以「显式 `[禁止]` + 判定标准进 references + 报告留痕供人工覆核」为替代守护，能配确定性校验的仍须配；文档验证：该节含此句且模态用词符合 §六.3
- [x] 1.2 编辑 `norms/AGENTS-skill.md` §二：点名 `metadata.distribute: false` 为「仅本仓」正式标记；文档验证：该节含字段名，守卫许可集的 `distribute` 键由此获得规范依据
- [x] 1.3 更新 `norms/AGENTS-skill.md` 尾部「最后更新 / 版本」元数据；文档验证：无重复元数据行（§六.2）

## 2. references 改名与指针联动（机械，先行）

- [x] 2.1 改名 4 个文件：`and-openspec-upstream-audit` / `and-design-system-audit` / `and-implementation-audit` 的 `references/audit-criteria.md` 与 `and-norm-audit` 的 `references/audit-dimensions.md` → 各自 `references/audit-standards.md`；实现验证：`git status` 显示 4 个 Rename
- [x] 2.2 更新 `skills/_shared/tests/check_norms.py` 中提及 `audit-dimensions.md` 的描述字符串及其实现；实现验证：`skills/` 下除 4 个 SKILL.md 指针行（任务 4.1-4.5 重写时消解）外零命中；check_norms.py 本体旧名清零

## 3. 契约守卫扩展（TDD：测试先于实现）

- [x] 3.1 编写守卫测试：`skills/_shared/tests/test_check_skill_contracts.py` 新增用例覆盖——九章检查的概念→标题模式表（含 flow 家族变体标题正例 `停止（目标塌）` / `需要做的事（义务）`，缺章反例）、frontmatter 许可集（顶层与 metadata 子键超集反例、`distribute` 合法正例）、占位豁免（description 含「占位·未实现」）；测试验证：新用例运行且按当前树状态失败（红）
- [x] 3.2 实现 `check_skill_contracts.py` 两项检查：九章存在性（模式表随脚本注 `AGENTS-skill.md` §三 依据）+ frontmatter 许可集（顶层 `{name, version, description, metadata}`、metadata 子键 `{requires, distribute}`）；实现验证：新增测试全绿，且全仓空跑输出恰为——5 个 audit 家族 skill 各报缺章、`and-env-ready` 报 2 缺章、`and-machine-manage` 报 1 缺章（4.6/4.7 消解）、2 个 skill 报 `cliHelp` 超集；其余 skill 全绿

## 4. SKILL.md 回补：audit 家族 5 个 + flow 家族缺章 2 个（按 skill 分 commit）

- [x] 4.1 重组 `skills/and-openspec-upstream-audit/SKILL.md`：按九章模板重排（Steps 0-4 → 义务条目，`[门禁]`/`[义务]` 标记；领域内容并设计见 design.md D1 映射），frontmatter 删 `cliHelp`、`bins` 修 `[python3]`、指针改指 `references/audit-standards.md`、version +0.1；实现验证：守卫对该 skill 全绿
- [x] 4.2 重组 `skills/and-design-system-audit/SKILL.md`：同 4.1 口径（无脚本，`bins` 保持 `[]`）；实现验证：守卫对该 skill 全绿
- [x] 4.3 重组 `skills/and-implementation-audit/SKILL.md`：同 4.1 口径；实现验证：守卫对该 skill 全绿
- [x] 4.4 重组 `skills/and-norm-audit/SKILL.md`：同 4.1 口径，「八维度」保留为额外章；实现验证：守卫对该 skill 全绿
- [x] 4.5 重组 `skills/and-article-validate/SKILL.md`：同 4.1 口径，「源模型 / 原语目录（ISA）」保留为额外章；实现验证：守卫对该 skill 全绿
- [x] 4.6 补章 `skills/and-env-ready/SKILL.md`：补「执行入口」「与共享模块的协作边界」章（内容从既有「作用对象 / 对象边界 / 能力边界」正文改写收敛，既有章保留为额外章），version +0.1；实现验证：守卫对该 skill 全绿
- [x] 4.7 补章 `skills/and-machine-manage/SKILL.md`：补「执行入口」章（内容从「形态」章既有正文改写收敛，既有章保留为额外章），version +0.1；实现验证：守卫对该 skill 全绿

## 5. 集成核验

- [x] 5.1 全仓守卫终检：`check_skill_contracts.py` 全绿（12 skill 零报错，含占位豁免路径）；测试验证：守卫与测试套件全量通过
- [x] 5.2 运行 `openspec validate`（含 4 份 delta spec）通过；测试验证：命令零 error
- [x] 5.3 文档影响豁免声明：本 change 无 `docs/` 更新任务——已核实 `docs/` 无旧文件名 / `cliHelp` / 章结构描述引用（grep 零命中）；文档验证：本声明即记录

## Workflow follow-up

- 合并前核对在飞 change（`upgrade-buildkit-and-realign-gc-policy`）无 `audit-criteria.md` / `audit-dimensions.md` / `cliHelp` 旧名引用（design.md D6）
- 收口时由 `and update` 同步 `.opencode/skills/` 分发副本（不手改）
- 归档由上层治理能力从 change 状态发现后执行（`AGENTS-openspec.md` §一），不在本 tasks 装载
