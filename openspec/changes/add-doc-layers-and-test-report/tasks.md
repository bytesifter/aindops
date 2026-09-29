# Tasks

## 1. 四层模型进 AGENTS-docs.md

- [x] 1.1 在 `norms/AGENTS-docs.md` 新增「文档体系分层」小节（权威源），定义四层：对外层 `articles/` / 顶层规划层 `docs/` / 迭代层 `dev-notes/` / 落地层 `openspec/`，并验证：小节含四层及各层目录清单，`docs/technical/` 标注为全局技术方案/流程
- [x] 1.2 修订 `norms/AGENTS-docs.md` §1.7：`docs/technical/<topic>/` 语义收窄为「全局技术方案/流程」，迭代技术方案指针指向 `dev-notes/proposals/`，并验证：§1.7 不再声称 technical/ 承载迭代技术方案
- [x] 1.3 更新 `norms/AGENTS-docs.md` 尾部元数据（最后更新、版本号递增、相关文件），并验证：元数据字段存在且无重复行

## 2. 测试报告与测试计划落点（AGENTS-test.md）

- [x] 2.1 修订 `norms/AGENTS-test.md` §三：测试计划落点由 `docs/testing/<topic>/` 改为 `dev-notes/test-plans/<feature>/`（README 总览 + 按需拆篇），并验证：§三 无 `docs/testing` 残留
- [x] 2.2 在 `norms/AGENTS-test.md` §三 新增测试报告定义：feature 级成果物、落 `dev-notes/test-reports/<feature>/`、三阶段各一份（unit-report.md / integration-report.md / e2e-report.md），内容含用例数/通过/失败/覆盖/关键风险，未执行阶段记「未执行」，并验证：定义覆盖三阶段、粒度、内容要点
- [x] 2.3 更新 `norms/AGENTS-test.md` 尾部元数据（最后更新、版本号递增、相关文件），并验证：元数据字段存在且无重复行

## 3. 治理报告落点迁移（规范 + 默认值）

- [x] 3.1 修订 `norms/AGENTS-worktree-governance.md` §八 报告要求：落点改为 `<项目根>/dev-notes/governance/`，并验证：§八 无 `.and-governance/reports` 残留
- [x] 3.2 修订 `norms/agents-defaults.yaml`：`worktree_governance.reports_dir` 改为 `dev-notes/governance`；新增 `layout.dev_notes`（governance/requirements/proposals/test-plans/test-reports 五子域，kebab-case），并验证：defaults.yaml 含新 reports_dir 与 layout.dev_notes 结构
- [x] 3.3 更新 `norms/AGENTS-worktree-governance.md` 尾部元数据（最后更新、版本号递增，基于 master 当前 0.5 → 0.6），并验证：元数据字段存在且无重复行

## 4. skill 行为契约与实现同步（and-worktree-governance）

- [x] 4.1 同步 delta spec：确认 `openspec/specs/and-worktree-governance/spec.md`「治理报告落盘」Requirement 落点为 `dev-notes/governance/`（与本次 delta 一致），并验证：主 spec 落点与 change delta 一致
- [x] 4.2 修订 `skills/and-worktree-governance/SKILL.md` 全部报告落盘路径（**含 M 链 M0 落盘 + Step 7 落盘两处**）：`.and-governance/reports/<YYYYmmdd-HHMMSS>.md` → `dev-notes/governance/<YYYYmmdd-HHMMSS>.md`，并验证：SKILL.md 无 `.and-governance/reports` 残留
- [x] 4.3 修订 `skills/and-worktree-governance/references/report-template.md` 报告写入路径，并验证：模板无 `.and-governance` 残留
- [x] 4.4 核对 `openspec/specs/and-worktree-governance/spec.md` 的「master 工作区提交」Requirement（master 收口，M 链）：该 Requirement 不写死报告路径（路径在 SKILL.md 层），落点迁移经 4.2 覆盖，spec 无需额外变更，并验证：spec 的 master 提交 Requirement 无路径硬编码

## 5. 存量迁移

- [x] 5.1 迁移存量治理报告：`.and-governance/reports/*.md`（含 master 收口新增的 `20260929-233557.md`）→ `dev-notes/governance/`（git mv 保历史），并验证：git 状态无未跟踪残留、历史可追溯
- [x] 5.2 若存在 `docs/testing/` 存量测试计划，迁移至 `dev-notes/test-plans/`，并验证：旧目录无遗留内容
- [x] 5.3 确认 `AGENTS.md` §二 层归属表（如需因 AGENTS-docs.md 分层新增而调整）同步，并验证：层表无失效引用

## 6. 集成验证

- [x] 6.1 运行 `openspec validate --all` 确认全绿
- [x] 6.2 全量 grep：`norms/`、`skills/`、`openspec/` 内无 `.and-governance/reports` 与 `docs/testing` 旧引用残留，且 `dev-notes/` 新落点引用目标可达
- [x] 6.3 运行 `and-norm-audit` 抽查改动后体系（八维度，重点 ① 归属与加载 / ③ 边界与重复 / ④ 内部一致性 / ⑥ 元数据），并验证：无新增不合规项
- [x] 6.4 更新 `AGENTS-docs.md`、`AGENTS-test.md`、`AGENTS-worktree-governance.md` 版本号与「最后更新」，确认各文件元数据一致无重复
