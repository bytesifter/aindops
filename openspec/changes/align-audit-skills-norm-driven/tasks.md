## 1. `audit-openspec` 抽取式改造

- [x] 1.1 改写 `skills/audit-openspec/SKILL.md` Step 0：经项目根 `AGENTS.md` 定位规范体系并抽取"细化链 + 各层文档落点 + 缺位规则"；删除写死的 `docs/roadmap.md`、`docs/architecture/`、`docs/technical/<topic>/`；验证：`rg 'docs/(roadmap|architecture|technical)' skills/audit-openspec` 无输出
- [x] 1.2 改造 `skills/audit-openspec/lint.py`：锚点分类依据抽取的层定义（而非写死 `roadmap`/`architecture`/`technical` 关键字），删除对已归档 change 内部 spec 的引用；验证：`rg 'openspec/changes/' skills/audit-openspec/lint.py` 无输出，且对样例 proposal 的锚点判定与新层定义一致
- [x] 1.3 清理 `skills/audit-openspec/references/audit-criteria.md` 的写死路径与 change 内部 spec 引用；验证：`rg 'openspec/changes/|docs/(roadmap|architecture|technical)' skills/audit-openspec/references` 无输出
- [x] 1.4 抽取失败（无法定位规范）时按"声明缺位"处理，不误报；验证：在无 `AGENTS.md` 的目录运行，确认提示缺位而非误判

## 2. `audit-implementation` 去硬编码

- [x] 2.1 改写 `skills/audit-implementation/SKILL.md` 的四类声明源表与 Step 1：删除 `AGENTS-openspec.md §三`、`AGENTS-docs.md §1.2/§1.7` 与 `docs/architecture/`、`docs/technical/<topic>/`，改为"经项目根 `AGENTS.md` 定位后确定"；验证：`rg 'AGENTS-(openspec|docs)\.md|docs/(architecture|technical)' skills/audit-implementation/SKILL.md` 无输出
- [x] 2.2 清理 `skills/audit-implementation/references/audit-criteria.md` 的同类硬编码；验证：同上 `rg` 在 references 无输出
- [x] 2.3 确认 spec 与实现自洽：四类声明源定位在 SKILL 中表述为运行时确定；验证：与 `openspec/specs/implementation-audit/spec.md` 更新后的需求描述一致

## 3. `audit-norms` 去可避免硬编码

- [x] 3.1 `skills/audit-norms/SKILL.md` Step 1 的一致性校验脚本改为运行时发现（不写死 `.githooks/check-spec-consistency.sh`）；验证：`rg '\.githooks/' skills/audit-norms/SKILL.md` 无输出
- [x] 3.2 清理 `skills/audit-norms/references/audit-dimensions.md` 中可避免的具体规范文件名，改为泛引用；对"以规范元规则为给定标准"的固有引用显式声明；验证：人工复核每处引用属"可泛化"或"已声明固有"

## 4. 防复发门禁（先测试后实现）

- [x] 4.1 在 `.githooks/test-check-spec-consistency.sh` 增加用例：向 `skills/` 临时副本注入具体 `AGENTS-xxx.md` 字面名 → 期望脚本失败；注入 `AGENTS.md` 入口或 `AGENTS-*.md` 通配 → 期望通过；先运行确认用例**失败**（门禁未实现）
- [x] 4.2 在 `.githooks/check-spec-consistency.sh` 新增检查：`skills/` 下出现具体 `AGENTS-*.md` 字面文件名即失败，放行 `AGENTS.md` 与 `AGENTS-*.md`；验证：`bash .githooks/test-check-spec-consistency.sh` 全部 PASS
- [x] 4.3 确认启用门禁后全仓通过：`bash .githooks/check-spec-consistency.sh` 输出 `OK: 规范自一致性校验通过`

## 5. 集成验证

- [x] 5.1 对含规范体系的项目分别运行三个审计 skill，确认各自经项目根 `AGENTS.md` 定位规范并正常出报告
- [x] 5.2 运行 `openspec validate align-audit-skills-norm-driven`，确认 change 通过校验
