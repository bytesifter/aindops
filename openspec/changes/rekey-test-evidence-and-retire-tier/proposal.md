# Proposal

## Why

合并门禁（`skills/_shared/worktree_merge_check.py`）的两处判定都建立在**代理信号**上，而不是事实：

1. **证据寻址用目录名代理代码树身份。** `norms/AGENTS-test.md` §3.2 只说证据落 `dev-notes/test-reports/<feature>/`，但 `<feature>` 的口径从未定义。入口 `deploy/deploy.sh` 按**分支名**派生（剥 `feature/` 前缀），门禁按 `--change` 的**change 名**读取；两侧都把「分支名 = change 名」当成了事实。当一条分支承载多个 change（本仓 `feature/add-host-clean-skill` 承载 3 个）时这条假设直接崩掉，而代码里没有任何检查能发现它崩了——实测把「证据齐全」报成「unit / systest / e2e 三层证据缺失」，唯一出口只能在运维层复制多份证据，或在准入时由人放行。

2. **档位（tier）用任务文本里的两个字代理改动性质。** `norms/AGENTS-openspec.md` §二 让「实现」二字承载「代码实现类任务」的归类，`integration-standards.md` §三 据此把 change 分成「免测（档位 1）」与「需测（档位 2）」。漏判是实测的：`tune-host-govern-thresholds` 改了 `scripts/lib/clean.ps1` 的状态判定（真代码改动），但任务文本写「判定」「并入」而不写「实现」，于是判档位 1，门禁**连计划都不读**就放行。它因此成了一条隐式豁免通道——而 `norms/AGENTS-test.md` §1.3 明写「显式表态是唯一合法豁免通道，未表态 = 未豁免，从严」，档位恰恰是这条原则的唯一例外。

两者病根相同：**该用事实的地方用了名字与字面词**。证据属于哪一棵代码树，指纹已经算出来了（`code_fingerprint`），只是没被用来寻址；这一轮要不要测哪些层，作者最清楚、也应当明说，而不是让机器从散文里猜关键词。

**为什么是现在**：本仓当前正被缺陷一阻塞（add-host 三个 change 全数 tier 2 阻断）；缺陷二尚未造成实际放行错误，但它的漏判面随「任务文本风格漂移」只增不减。两者改的是同一段判定，分开做会产生两次合并、两套计划、两次全量测试。

## What Changes

- **证据寻址改为指纹事实**：门禁不再按 `<feature>` 目录名定位证据，改为在 `dev-notes/test-reports/*/latest/**` 内定位「`code_fingerprint` == 当前代码树指纹」的那一份；目录名降级为**纯组织标签**（`deploy.sh` 的 `feat_dir` 行为不变，但不再参与判定）。判定输出新增 `evidence_source`，记录本次采信哪个目录，补回可追溯性。
- **计划仍按 change 名取，并补上口径**：计划是 per-change 的前置承诺，`norms/AGENTS-test.md` §3.1 明确 `<feature>` = change 名（闭合现在悬空的定义）。
- **删除门禁档位（tier）**：删 `has_code_tasks` 关键词启发式、删 JSON 输出的 `tier` 字段。改为「计划即唯一通道」——无计划 → 阻断（未表态 = 未豁免）；计划三层全 `not_needed`（各带非空理由）→ 放行（等价原档位 1）；有计划且某层 `needed` → 按 `norms/AGENTS-deploy.md` §10.1 的 `test_units` 义务单位对账证据。
- **`norms/AGENTS-openspec.md` §二 保留三类任务归类**（它另有消费方：tasks 组成的钩子检查要求三类各至少一项），但 [必须] 明确它**不得**再充当「是否需要测试」的判据。
- **「档位」一词回归单义**：门禁档位退休后，本仓的「档位」只指执行档位（`profile`：delivery / demo），不再有两套同名概念。
- **BREAKING**：
  - 门禁 JSON 输出移除 `tier`；`allowed` / `reasons` / `per_layer` / `task_completeness` 语义不变，新增 `evidence_source` / `plan_source`。
  - `--change` 不再参与证据寻址（仅用于定位计划与 change 目录）。
  - 文档型 change 从此 [必须] 留下计划（三层 `not_needed` + 理由），不再有「不写计划也能过」的路径。
- 本变更取代 `archive/2026-11-01-anchor-tier-to-change-delta` 的档位判据（该判据自本变更起前向失效，归档不回改）。

**非目标（本轮不做）**：

- 不改证据 `summary.json` 的字段体例（`status` / `counts` / `code_fingerprint` 照旧）
- 不改 `test_units` / `carrier` 声明面与入口 `test` 动词
- 不改 `deploy.sh` 的证据落点与 `feat_dir` 行为
- 不引入 `.openspec.yaml` 新键（用一行 `skip_tests: true` 让文档型 change 免测的方案已被否决：那等于把一条隐式豁免通道换成另一条显式通道）
- 不处理 `sweep-norm-topic-authority-residue` 分支上的规范冲突

## Capabilities

### New Capabilities

（无——本 change 只改门禁判定逻辑与规范口径，不引入系统行为。）

### Modified Capabilities

（无——spec 机制已由 `remove-specs` 退役，本仓不设 `openspec/specs/`（见 `AGENTS.md` §六.9）；本 change 在 `.openspec.yaml` 声明 `skip_specs: true`。）

## Impact

- **实现**：`skills/_shared/worktree_merge_check.py`（`judge` / `layer_status` / `_evidence_files` / `has_code_tasks` / `main`）
- **测试**：`skills/_shared/tests/test_worktree_merge_check.py`（现 39 用例，涉及证据目录约定与档位的用例须改写）
- **规范**：`norms/AGENTS-test.md` §3.1 / §3.2（`<feature>` 口径、无计划即阻断、文档型 change 的表态写法）；`norms/AGENTS-openspec.md` §二（关键词归类禁止充当需测判据）
- **skill**：`skills/and-feature-admit/{SKILL.md,references/integration-standards.md}` §三（档位分治改写）、`skills/and-feature-qualify/references/verify-standards.md`（档位表述）、`skills/_shared/references/verification-pipeline.md`（若涉档位）、`.opencode/skills/` 镜像副本
- **入口**：`deploy/deploy.sh` 仅注释降级（`feat_dir` 取消「= change 名」的断言），行为不变
- **兼容性**：存量证据目录名不迁移、历史 change 不回改；证据字段不变，故旧证据在新门禁下仍可被指纹命中
- **风险**：指纹寻址要扫全库（当前约 100 个 feature 目录、数百份 `summary.json`），须限定只扫 `*/latest/**` 并给出确定性选择顺序（同指纹多命中时按路径排序取第一，其余记入输出）；「历史轮次恰好同指纹」理论上不可能（整棵树 sha256），但设计上仍按「同指纹 = 同一棵树 = 任一命中均有效」接受多命中
