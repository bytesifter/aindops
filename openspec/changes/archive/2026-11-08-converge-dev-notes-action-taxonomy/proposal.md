# Proposal

## Why

`dev-notes/` 顶层混杂三个维度：动作类目录（`analysis/` `governance/` `host/` `test-reports/`）、动作实例（6 个迭代目录直接平铺顶层）、史前化石（`proposals|requirements|test-plans/` 三树约 110 个目录）。迭代目录随每次 admit 在顶层无限累积，`analysis/` 内两代惯例并存（4 个旧子目录 + 7 个平文件），`governance/` 是 100 个平文件——各动作的生产者各自定落点，缺一张「每类动作一个目录、每次动作一个子目录」的总账。

同时，只改 `docs/`、`articles/`、`dev-notes/` 的纯文档迭代被迫走全三件套 + 测试计划仪式：三份文件全在复述 openspec change 已有信息，且 G3 因无计划把全部层视同 `needed` 阻断——「没有代码修改就不需要测试」的合理需求被门禁从两道闸拦死。

## What Changes

- **动作分类学**（**BREAKING**）：`dev-notes/` 顶层只允许动作类目录——`feature/`（迭代）、`analysis/`（分析）、`governance/`（治理）、`host/`（主机治理）、`test-reports/`（非迭代执行单元测试）、`archive/`(史前存档)；每类一个目录、每次动作一个子目录；各类唯一生产者写入 `dev-notes/README.md` 总账。
- **迭代目录收进 `feature/`**（**BREAKING**）：迭代目录从 `dev-notes/<YYYY.MM.DD>-<feat_dir>/` 改为 `dev-notes/feature/<YYYY.MM.DD>-<feat_dir>/`；`worktree_merge_check.py` 的 `resolve_iteration` 扫描基路径、`deploy.sh` 的 `iter_dir()` 反查、三件套与证据全部读点同步；身份权威仍是迭代 `README.md` 页脚，目录名仍是投影。
- **纯文档迭代豁免**（**BREAKING** 门禁语义）：迭代 `README.md` 页脚新增 `**形态**：纯文档` 声明；声明后由 `worktree_merge_check.py` 机械复核本轮 diff ⊆ 白名单（`docs/`、`articles/`、`dev-notes/`），复核通过即豁免三件套与测试计划，G3 判 `not_applicable`（一等状态，非 missing）；未声明从严，现行 fail-closed 口径不变——豁免必须有主，防止「忘提交代码被误判纯文档」的 fail-open 洞。
- **治理与分析动作子目录化**（**BREAKING**）：治理报告落 `dev-notes/governance/<YYYYmmdd-HHMMSS>/`，分析报告落 `dev-notes/analysis/<YYYYMMDD>-<主题>/`；「时间戳最新」定位语义改为最新目录名。
- **史前层 `archive/`**：`proposals|requirements|test-plans/` 三树连根平移至 `dev-notes/archive/`（保持兄弟结构）；树间互引路径失真按既有「时间点快照不回改」原则吸收，`AGENTS-docs.md` §1.8 存量边界改口径指向 `archive/`。
- **存量迁移**：6 个迭代目录 `git mv` 进 `feature/`（页脚身份零破坏）；`analysis/` 7 个平文件、`governance/` 100 个平文件各自归入子目录；`test-reports/` 下 98 个旧执行单元目录原地不动（已在类目录内，不污染顶层）。
- **原子生效**：当前无在途迭代（实测两个本地残留分支均已完全并入 master），规范、引擎、入口、skill 文本与迁移同分支合并，master 无过渡态、无双读兼容期。

## Capabilities

### New Capabilities

- 无。本项目不设 `specs/`（`AGENTS.md` §六.9），本 change 为布局重组 + 门禁语义修订 + 工具迁移，无 spec 级行为变更，`.openspec.yaml` 已声明 `skip_specs: true`。

### Modified Capabilities

- 无。

## Impact

- 规范：`norms/AGENTS-docs.md` §1.8（布局改版 + 动作分类学总账 + 形态声明豁免条款 + §存量边界改口径）、`norms/AGENTS-test.md` §3.1 / §3.2（G3 例外 + 证据路径）、`norms/agents-defaults.yaml`（`layout.dev_notes` 重画）。
- 引擎：`skills/_shared/dev_notes_layout.py`（迭代目录位置 + 形态声明解析）、`skills/_shared/worktree_merge_check.py`（`resolve_iteration` 基路径、`plan_text_of` / `_evidence_roots` / `docs_triad` 读点、形态复核与 `exempt` 取值、G3 `not_applicable`、`FINGERPRINT_EXCLUDES` 随迁移更新）及 `skills/_shared/tests/` 对应用例。
- 入口：`deploy/deploy.sh`（迭代目录解析改 `dev-notes/feature/` + 证据回落路径）、`deploy/tests/entry-contract.test.sh`（路径断言全量同步）。
- skill 文本：`and-feature-qualify`（门禁豁免分支 + 落点）、`and-feature-admit`（门禁 + 收口报告落点）、`and-env-tidy`（治理报告落点）、`and-feature-discard`（最新报告定位）、`and-worktree-audit`（分析落点）；`and-localenv-govern` 不动（`host/` 已合分类学）。
- 模板：`skills/_shared/templates/` 的 governance-report / integration-report（落盘路径 + `exempt` / `not_applicable` 取值枚举）、qualify-report（门禁留痕加形态字段）。
- 文档：`dev-notes/README.md` 整页重写（分类学总账 + 形态声明写法 + archive 说明）；`docs/` 引用面（roadmap、architecture 四篇、entry-matrix 等 6+ 处）同步。
- 迁移量：约 120 次 `git mv`（6 迭代目录 + 三树 + 107 个平文件归档）。
- 破坏面：旧顶层路径不再被门禁与入口读取；`docs_triad` 新增 `exempt` 取值、G3 新增 `not_applicable` 结局；报告落盘路径变更。无外部 API、无依赖变更、无应用接口（本仓零工作负载）。

**最后更新**：2026-11-08
**版本**：0.1
