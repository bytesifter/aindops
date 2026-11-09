# Proposal：enforce-branch-change-binding

## Why

门禁的两套键在堆叠分支上分裂：机械判定按**分支键**跑一次全过，AI 语义层按 **change 键**对账才拦——实证是 `feature/add-runner-go-image` 一条分支驮 4 个 change，经 3 轮 admit 拦截、12 个簿记文件补课（含簿记 change 自身递归补课）、补课改树指纹导致既有证据作废并全量重验证，才最终准入（证据：`archive/2026-11-06-complete-stacked-change-triads/proposal.md`；治理报告 `20261106-082837`、`20261106-114132`）。根因是绑定判定**写了没人查**：`norms/AGENTS-openspec.md` §六「幂等键与绑定判定」（change 名 ↔ worktree 名 ↔ `feature/<change>` 分支名）与 dev-notes 布局（一次迭代 worktree = 分支 = feature 一个目录）都以 1:1 为结构假设，但共享引擎 `worktree_merge_check.py` 从不断言关联 change 基数，违反绑定的分支一路走到 AI 层才可能被拦，拦截点过晚且不可复现。该立法悬置是 `complete-stacked-change-triads` 明确移交的「另案慢议」，至今未议。

随车落审计种子 S3（`dev-notes/analysis/gate-material-alignment/README.md` §11.2）：收口报告与裁定书的「承载 / 落地 / 已合并」类声称与树不符已实锤发生一次（`20261105-195827` 收口报告 L12 裁定路径误并、L37「wire 引擎增量由 master 承载」与丢弃事实相反），而报告随归档冻结无法勘误，失真曾被后续审计面当作权威引用——写入时点的声称核对缺失。

方向已裁决：**A（机械执行既有 1:1 绑定）**，否决 B（堆叠合法化 + per-change 引擎机制化）——232 个归档 change 中堆叠仅 1 例，孤例不建机制；master 作栈点的串行交付是合法替代路径。

## What Changes

- **引擎触点**：`skills/_shared/worktree_merge_check.py` 新增 `branch_binding` 判定块——按 `worktree_branch_changes.py` 既有口径（命名 ∪ 三点 diff ∪ 工作树未提交 / 未跟踪）计算当前 worktree 关联 change 集，**基数 > 1 → reasons 记「分支绑定违规（携带 N 个 change：<清单>）」，fail-closed**；基数 0 / 1 → 通过。纯文档豁免不覆盖本判定（豁免对象是三件套与测试义务，绑定属 git 结构面）。
- **skill 触点**：`and-feature-qualify/SKILL.md` 与 `and-feature-admit/SKILL.md` 的 [门禁] 区各增一条绑定基数判定（指针式，判据引 norms，不复述）。两 skill 共用引擎，**拦截左移到准出**是本 change 的核心收益。
- **标准触点（admit）**：`references/integration-standards.md` §三判据全集补「分支绑定基数」；§八「未合并（原因）」清单补「分支绑定违规」。
- **S3 标准触点（admit）**：`integration-standards.md` §八 AI 门禁层语义检查项新增「声称对树核对」——收口报告中「承载 / 落地 / 已入 / 已合并」类声称在写入时点对树核对（`git cat-file -e` / 路径存在性 / `git log`），失真即当轮更正后入库；报告与裁定书随归档冻结属**历史快照语义**，[禁止] 回改，更正走 T2 证据提交追加「更正」行（复用 §六 既有「T2 只允许填空与追加」语义，无新机制）。
- **模板触点**：`_shared/templates/integration-report.md` 填写规则的原因枚举补「分支绑定违规」；不新增节。
- **norms 触点**：`AGENTS-openspec.md` 绑定判定处补一句：绑定基数由合并门禁机械断言（判据指针），堆叠分支属绑定违规——单句指针，不复制判据正文（§六.7 / §六.10 纪律）。
- **粒度与节奏**：单 change 一步到位 fail-closed；义务向前生效，不设过渡期（先例：`institute-iteration-doc-triad`）。
- 无 **BREAKING**：门禁收紧属行为收紧，无接口变更。

## Capabilities

> 本仓 `openspec/` 不设 specs（根 `AGENTS.md` §六.9：能力行为归 `skills/` 随包文件），本 change 于 `.openspec.yaml` 声明 `skip_specs: true`。

### New Capabilities

（无。）

### Modified Capabilities

（无。流程契约变化落在 norms 与 skill / 引擎，非 openspec spec 层行为。）

## Impact

- `skills/_shared/worktree_merge_check.py` + `skills/_shared/tests/test_worktree_merge_check.py`（`branch_binding` 判定块 + 用例：1:1、堆叠 2 change、纯文档单 change、master 同步后三点 diff 无污染）
- `skills/_shared/worktree_branch_changes.py`（如引擎复用需轻量接口调整则改，目标零改或近零改）
- `skills/and-feature-qualify/SKILL.md`、`skills/and-feature-admit/SKILL.md`（[门禁] 各一条；版本递增）
- `skills/and-feature-admit/references/integration-standards.md`（§三、§八 两处；版本递增）
- `skills/_shared/templates/integration-report.md`（填写规则原因枚举）
- `norms/AGENTS-openspec.md`（绑定判定处一句指针）
- **在途分支影响（义务向前生效）**：apply 首步预检两个在途分支（`feature/converge-dev-notes-strata`、`feature/define-audience-faces-converge-templates`）的绑定基数，驮多 change 则先拆分再准入。
- **指纹后果（契约预期，接受）**：引擎改动改变树指纹，在途分支 merge master 后既有证据按 `norms/AGENTS-test.md` §3.2 冻结契约作废并重验证。
- **明确不做**：堆叠合法化与 per-change 引擎机制化（B 方案否决，理由见 Why）；低危种子 F1.2（引号空串）/ F3.2（`latest/` 滞留物与形状守卫）/ F2.2（triad-only 入口）另案扫尾；冻结契约成本调整；qualify / admit 语义判定时间差非确定性；`worktree_inventory.py` 的 `branch_touched_changes` 口径不动（与 `worktree_branch_changes` 分工有意不同）。
