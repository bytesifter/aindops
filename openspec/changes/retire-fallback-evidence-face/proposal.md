# Proposal：retire-fallback-evidence-face

## Why

根 `dev-notes/test-reports/`（回落收容）的立法自相矛盾（`norms/AGENTS-docs.md` §1.8:146 认「回落收容批次」↔ §1.8:152 说「不开常设收容目录」，即台账 F-04），且机制已无活的成因与消费者：唯一合法批次（`rebind-andops-machine-101-temp`，23 件入库）由月粒度迭代目录解析不命中触发，而月粒度目录已零采纳（§1.8:137）；缩编以来（converge-dev-notes-strata D3）再无新增合法批次。同时证据目录按白名单复制运行日志（`suites.log`、`checks/*.log`），这类文件零机器消费、不入库、无人清（台账 F-32：实测根面 159 个日志约 900 KB 全为忽略件），实为「证据产物」与「留痕产物」的身份错配。本 change 一次收口两条台账问题：常设收容目录整体退役 + 日志退出证据留档闭集。

被修订先例（修订谱系，供上游审计核对）：
- `2026-11-08-restructure-dev-notes-by-iteration` D：迭代解析失败时「证据仍写根 `test-reports/<feat_dir>/` 并报缺（证据不丢）」——本 change 反转为报缺拒跑（fail-closed），理由：补迭代目录成本低（§1.8:150 同款哲学），且事后实测回落只被月粒度目录这一死成因触发过。
- `2026-11-09-converge-dev-notes-strata` D3：`test-reports/` 缩编为回落收容——本 change 使其整体退役。

## What Changes

- **规范修订（[BREAKING]）**：测试证据落点从三类收敛为两类——迭代内 `test-reports/` ∪ master 集成验证证据（governance 档案袋 `evidence/`）；门禁寻址面从「迭代内 ∪ 根面」并集收窄为迭代内单路径；回落收容概念从 `AGENTS-docs.md` §1.8、`AGENTS-test.md` §3.2、`agents-defaults.yaml` layout.dev_notes 整体退役。
- **非迭代执行单元证据面立法**：契约沙箱等非迭代执行单元的证据面 = 入口 `EV_ROOT` 显式指定的临时面（不入库、不常驻、轮次即弃）；[禁止] 向 `dev-notes/` 持久落证据。
- **入口双模（fail-closed）**：默认模式（未设 `EV_ROOT`）下迭代解析失败 = 拒跑并报「缺迭代目录」；沙箱模式（显式 `EV_ROOT`）证据落指定临时面。
- **运行日志退出留档闭集（F-32）**：`runs/` 留档内容闭集 = 机器可消费原始件（`junit.xml` / `rc.txt` / `suites.rc` / `summary.json`）；`suites.log` 与 `checks/*.log` 不再复制进证据面（保留有消费方的 `rc.txt` / `suites.rc`）。
- **存量迁移**：根批次 `rebind-andops-machine-101-temp` 的 `runs/` 14 件（5 个轮次）`git mv` 归位月粒度迭代目录 `2026.11.08-rebind-andops-machine-101-temp/test-reports/runs/`（归位即封存，月粒度目录本体按 §1.8:137 存量不动）；`latest/` 9 件删除（8 件与 runs 件内容哈希全同、1 件过期派生形态，对照表留痕）；`master/` 152 个日志与 4 个小批次 7 个日志（全未跟踪）删除；根 `test-reports/` 目录随之消失。
- **表述面同步**：普查所得 20+ 处回落表述（dev-notes 总账、docs 契约页、skill 随包 ×7、模板 ×5）全部收敛为迭代内口径——台账 F-04 记「三处模板」按本轮普查扩容。

**排序依赖**：F-27（`fix-integration-evidence-integrity`，P0，改 `worktree_merge_check.py` 指纹排除面）[必须] 先行并入；本 change 与 F-31（`align-admit-ref-reads`）随后按 P1 排序。

## Capabilities

（本仓 `openspec/` 不承载 specs，`AGENTS.md` §六.9；`.openspec.yaml` 已声明 `skip_specs: true`。行为权威落在 `norms/AGENTS-test.md` §3.2、`norms/AGENTS-docs.md` §1.8 与 `deploy/deploy.sh` 实现本体。）

### New Capabilities

（无）

### Modified Capabilities

（无）

## Impact

- **规范**：`norms/AGENTS-test.md`（§3.2 五处 + 新增非迭代执行单元条款 + runs 留档闭集）、`norms/AGENTS-docs.md`（§1.8 :120/:139/:146 + :152 退役史实）、`norms/agents-defaults.yaml`（layout.dev_notes 删回落行）。
- **声明面**：`openspec/config.yaml` context（删回落子句）、`dev-notes/README.md`（分类学行 + 证据落点行）。
- **文档**：`docs/architecture/contracts/evidence.md`。
- **skill 随包**：`and-feature-qualify/SKILL.md`、`verify-standards.md`、`and-feature-admit/integration-standards.md`、`_shared/references/{gate-rubric,evidence-contract,report-contract}.md`、`and-env-ready/readiness-standards.md`。
- **模板**：`templates/{qualify-report,test-report,integration-report}.md` 与 `templates/reports/{test,qualify}.md`。
- **实现**：`deploy/deploy.sh`（evidence_root 双模 + 白名单瘦身）、`skills/_shared/worktree_merge_check.py`（证据根收窄 + 文案）、`deploy/tests/entry-contract.test.sh`（沙箱改 `EV_ROOT`、(6)/(6d) 断言反转）、`skills/_shared/tests/test_worktree_merge_check.py`（根面用例反转/删除）。
- **存量数据**：根 `dev-notes/test-reports/` 6 个批次（23 件入库件迁移 14 / 删除 9；166 个未跟踪日志删除）；迁移用 `git mv` + 文件数与字节数守恒核对 + 映射清单留痕（`2026.11.08-converge-dev-notes-strata` 方法先例）。
- **下游承接项**：`layout.dev_notes` 变更经 `and update` 继承；下游项目 `dev-notes/` 存有根 `test-reports/` 者，按 `AGENTS-docs.md` §1.8:152 迁移指引自行考古搬移（`git mv` + 守恒 + 留痕）。本仓立法不清偿下游存量。
- **台账**：F-04 / F-32 随本 change 准入由 master 侧登记关闭。
