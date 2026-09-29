# Design

## Context

动机见 proposal.md「Why」。设计所需的事实基线：

- 文档体系现状：`docs/` 混装规划与对外文档（roadmap/architecture/technical/user-guide/api-reference/getting-started），`articles/` 单独成目录，治理报告落 `.and-governance/reports/`，测试计划落 `docs/testing/`（不在 `layout.docs` 中），无迭代层概念
- 测试主题现状：`AGENTS-test.md` 有分层/目录/测试计划/过程/语言专项，无测试报告；测试运行只作「通过」门禁，不留痕
- 体系元规则：§六.7 主题单一权威、§六.9 规范与 spec 边界（规范正文走规范变更、skill 行为契约走 spec）、§六.5 默认值分离
- 已确认语义（对话决策）：docs=规划阶段+对外可见；测试报告=成果物不进 openspec；迭代需求与 openspec proposal 语义重叠（迭代=团队多人多任务、openspec=一次 change）；跨项目通用进 norms

## Goals / Non-Goals

**Goals:**
- 建立四层文档模型（对外层 / 顶层规划层 / 迭代层 / 落地层），`dev-notes/` 承载迭代层
- 补测试报告：feature 级、三阶段各一份、落 `dev-notes/test-reports/<feature>/`
- 测试计划与测试报告分离：计划落 `dev-notes/test-plans/`、报告落 `dev-notes/test-reports/`，均按 feature 分目录
- 治理报告落点迁移至 `dev-notes/governance/`，同步 skill 行为契约 spec
- `docs/technical/` 语义收窄为「全局技术方案/流程」

**Non-Goals:**
- 不新增/不修改其他 skill 行为契约（仅 and-worktree-governance 报告落点牵连）
- 不改 openspec 变更流程本身（落地层独立）
- 不做存量项目文档/测试的强制迁移（渐进式：新遵循、存量迁移）
- 不定义测试报告的具体内容模板细节（记入规范团队增量，不写死为 spec）

## Decisions

### D1 四层文档模型进 AGENTS-docs.md

`AGENTS-docs.md` 新增文档体系分层一节（权威源），定义四层及各层目录：

```
层 1 对外层    articles/        宣传文章
层 2 顶层规划层 docs/           roadmap/architecture/technical(全局)/user-guide/api-reference/getting-started
层 3 迭代层    dev-notes/       governance/requirements/proposals/test-plans/test-reports
层 4 落地层    openspec/        独立目录
```

**备选**：迭代层放 docs/ 下作为子目录——否决：docs 语义是「规划+对外」，迭代证据（报告/需求/方案）是「过程+对内」，象限不同，混装违反分层意图。

### D2 dev-notes/ 五个子域

```
dev-notes/
├── governance/    治理报告（迁移自 .and-governance/reports/）
├── requirements/  迭代需求
├── proposals/     迭代技术方案（区别于 docs/technical/ 全局方案）
├── test-plans/    测试计划（迁移自 docs/testing/，按 feature 分目录）
└── test-reports/  测试报告（新增，按 feature 分目录，三阶段各一份）
```

命名 kebab-case（对齐 AGENTS-notebook.md §2.2 主题目录约定）。默认结构进 `agents-defaults.yaml` 的 `layout.dev_notes`。

### D3 测试报告：feature 级、三阶段各一份

```
dev-notes/test-reports/<feature>/
├── unit-report.md
├── integration-report.md
└── e2e-report.md
```

- 每个 feature（一次迭代/change）一份三阶段报告集；目录=feature、文件=阶段
- 内容：用例数 / 通过 / 失败 / 覆盖 / 关键风险；未执行阶段记「未执行」或缺省
- `AGENTS-test.md` §三 补测试报告定义（规则正文），落点为默认值引用

**备选**：一份报告内分三节——否决：用户明确「三阶段各一份」，且三阶段执行时机不同（开发时/CI/发布前），独立文件各记其时点。

### D4 测试计划与测试报告分离（方案 B）

- 计划落 `dev-notes/test-plans/<feature>/README.md`（迁移自 `docs/testing/`）
- 报告落 `dev-notes/test-reports/<feature>/`
- 分离理由：计划=事前方案（方案环节与迭代技术方案互锁），报告=事后证据（验证环节）；同属迭代层但生命周期不同

### D5 治理报告落点迁移（含 skill 行为契约）

- 规范：`AGENTS-worktree-governance.md` §八 报告要求落点改 `dev-notes/governance/`；`agents-defaults.yaml` §worktree_governance.reports_dir 改
- 行为契约：`openspec/specs/and-worktree-governance/spec.md`「治理报告落盘」Requirement 落点改（delta spec 已含）
- skill 实现：`skills/and-worktree-governance/SKILL.md` 硬编码路径（**含 M 链 M0 落盘 + Step 7 落盘两处**）、`references/report-template.md` 路径同步改
- **master 收口（M 链）对齐**：master 已引入「master 工作区提交」Requirement（master 收口提交，报告先落盘随提交入库）。该 Requirement 在 spec 层不写死报告路径（路径在 SKILL.md 层），落点迁移经 SKILL.md 两处路径覆盖即完整；M 链报告「随 master 提交入库」的版本化证据性质不因落点迁移改变
- **备选**：保留 `.and-governance/` 只迁测试——否决：用户明确「治理文档也需要移动过来」，且四层模型下治理报告属迭代层证据

### D6 规范变更 vs spec 变更的边界

- 规范正文变更（AGENTS-docs/test/worktree-governance/defaults）走规范文档变更，不进 spec（§六.9）
- 仅 and-worktree-governance 因报告落点（skill 行为）声明 Modified Capability，写 delta spec
- 其他 skill（审计类）运行时经根 AGENTS.md 定位规范、不写死目录，四层模型天然兼容，无需改 spec

## Risks / Trade-offs

- **[风险] docs/testing/ 存量文档迁移** → 缓解：渐进迁移，新遵循 `dev-notes/test-plans/`，存量显式迁移；`AGENTS-test.md` §三 同步改落点避免新旧并存
- **[风险] .and-governance/ 迁移破坏既有治理报告引用** → 缓解：git 可追溯，迁移即 git mv；`reports_dir` 默认值改后新报告落新目录，存量报告一次性迁移
- **[风险] 四层模型改变审计类 skill 的文档定位** → 缓解：审计 skill 运行时抽取规范、不写死路径；`AGENTS-docs.md` 分层定义成为抽取依据，天然兼容
- **[风险] 迭代需求与 proposal 语义重叠造成两套需求文档** → 缓解：明确边界——迭代需求=团队多人多任务级（dev-notes/requirements/），proposal=单次 change 级（openspec 落地层）；不做去重迁移，规范写清各自适用粒度
- **[风险] test-reports 无内容模板导致格式漂移** → 缓解：`AGENTS-test.md` §三 团队增量写清报告结构要点（用例数/通过/失败/覆盖/风险 + 三阶段各一份），不写死为 spec

## Migration Plan

纯规范文档 + 行为契约变更，分四步：

1. 规范正文与默认值：AGENTS-docs.md（四层）、AGENTS-test.md（测试报告 + 测试计划落点）、AGENTS-worktree-governance.md（报告落点）、agents-defaults.yaml（layout.dev_notes + reports_dir）、AGENTS.md（§二 层表如涉及）
2. 行为契约：and-worktree-governance delta spec + skill 文件路径（SKILL.md 两处：M 链 M0 + Step 7；report-template.md）
3. 存量迁移：`.and-governance/reports/*`（含 master 收口新增 `20260929-233557.md`）→ `dev-notes/governance/`；`docs/testing/` 如存在 → `dev-notes/test-plans/`
4. 验证：`openspec validate --all` 全绿；grep 确认无残留 `.and-governance/reports` / `docs/testing` 旧引用；`and-norm-audit` 抽查（重点 ① 归属加载 / ③ 边界重复 / ④ 内部一致性）；各文件版本号与「最后更新」更新（AGENTS-worktree-governance 基于 master 0.5 → 0.6）

无部署、无回滚（git 可追溯）。

## Open Questions

无——探索阶段已确认全部决策（四层模型、dev-notes 命名、计划报告分离、三阶段各一份、按 feature 分目录、治理迁移、openspec 不动、跨项目通用）。
