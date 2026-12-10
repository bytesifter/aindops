# Proposal

## Why

两条缺陷同源：**层证据根不可复算、计划通过标准与证据根不锚定**，于是「计划说验了什么」与「证据证明验证了什么」互相不指认，跨轮对齐只能靠人补判断。

- **F-167**：`2026.11.26-align-norm-four-layers` 的 `test-plan.md:30` 把 systest 通过标准定为「六检查器逐个 exit 0 + `openspec validate` exit 0」，但该轮 systest 层证据实际是 29 个正交 shell 套件（`evidence/systest/andops/summary.json` `counts.cases=29`），不含六检查器结果；六检查器结果落在 apply 期 `closeout-assertions.md`，判据只引 tasks 任务号、**无代码指纹绑定**。共享套件计数从 692 漂到 723，计划文本也没锚定。
- **F-168**：`2026.11.26` 的 `test-plan.md:31` 把 e2e 通过标准定为「夹具迁移演练」（旧布局 plan→apply→二次 actionable=0），该轮实际执行的是部署域全动词演练（build→up→check→smoke→recycle×2→entry-contract）；迁移幂等证明散落在 apply 期断言与 cli 迁移单测，**无层证据根**。同时 e2e 证据面只有 `report.md` + `summary.json`（406B / 356B），**无 `timing`、无原始件**，不可复算。

同批的另一条 F-170 已由归档 change `2026-11-28-diagnose-cli-runner-spawn-flaky` 完整交付（该行漏关，本迭代只做复核销账、不重做，详见迭代 README）。

## What Changes

- **F-167 六检查器入证据根**：`deploy/project.yaml` 的 `static_checks` 增 6 项（`check_norms` / `check_norm_map` / `check_core_snapshot` / `check_skill_contracts` / `check_docs` / `check_skill_copy_sync`），每项 `name` + `cmd` + `unit`；证据落 `dev-notes/feature/<迭代>/test-reports/latest/checks/<name>.json`（`rc` + `code_fingerprint` + `fingerprint_scheme`）。声明即硬门禁（`norms/flow/AGENTS-test-flow.md` §2.4）：证据缺失 / `rc≠0` / 指纹不符均阻断合并。
- **前置修红（A1 方案）**：`check_skill_contracts` 在 master 上即红——2 处退役词 `roadmap` 出现在命名史注记（`norms/core/AGENTS-glossary.md:63`、`skills/aind-workitem-register/references/ledger-standards.md:51`，由 `3657e8bb` 引入、未登记台账）。守卫无「提及豁免」且 `allow` 是文件级开口，故改写注记指向 `norms/core/retired-names.yaml` 台账（旧名的唯一合法落点；`add-workitem-roadmap-model` 这类连字符 change 名不受边界正则命中），并在 `.dsh` 镜像同步。
- **通过标准归位**：`norms/flow/AGENTS-test-flow.md` 增一条判据——迭代测试计划的「通过标准」[必须] 以**证据根可寻址的判据**陈述（层 × 单位 × 计数 / `checks/<name>` rc / 阈值），[禁止] 只写叙述性演练描述；旧计划的「计划与实际偏离」类缺陷只追加更正注记、不改正文（与 change `closeout-report-conformance` 的「内部自相矛盾」类就地修正区分）。
- **F-168 e2e 取证补全**：`deploy/deploy.sh` 的 e2e 分支补 `timing`（submit / terminal / collected 三点 + elapsed）与 `steps`（逐动词 rc 的机器可读映射），落 `latest/e2e/summary.json`；e2e 证据面口径成文为**机器可消费件闭集**（`summary.json` + `report.md` + `steps`；零消费者的原始日志仍不入，沿用既有 runs 留档闭集口径）。
- **旧计划更正注记**：`2026.11.26-align-norm-four-layers/test-plan.md` 的 systest（`:30`）与 e2e（`:31`）通过标准两行追加更正注记（不改正文）。
- **守卫用例**：`deploy/tests/entry-contract.test.sh` 增「六检查器声明可解析 + 无证据阻断 + `rc≠0` 阻断 + e2e summary 含 `timing`/`steps`」用例。
- **连带影响声明**：`static_checks` 声明落 master 后，所有在途 worktree 同步即继承；其下次准出必须产出这 6 份 `checks/*.json`，否则合并门禁阻断。
- **非目标**：不扩 `systest/summary.json` 的检查器字段（避免造第二套检查器口径，检查器证据归静态检查面）；不引入 Job `limits`；不给守卫加全局「提及豁免」。

## Capabilities

本项目不设 specs（根 `AGENTS.md` §六.9；`.openspec.yaml` 声明 `skip_specs: true`）。本次改的是执行载体的取证路径与测试计划判据，不新增能力行为规格。

### New Capabilities

（无）

### Modified Capabilities

（无）

## Impact

- 声明面：`deploy/project.yaml`（`static_checks` 六项）
- 入口：`deploy/deploy.sh`（e2e 取证 timing / steps；`summary.json` 字段扩展）
- 入口测试：`deploy/tests/entry-contract.test.sh`
- 规范：`norms/flow/AGENTS-test-flow.md`（通过标准判据）；`norms/core/AGENTS-glossary.md` 与 `skills/aind-workitem-register/references/ledger-standards.md`（命名史注记改写，修既有红）
- 冻结文档：`dev-notes/feature/2026.11.26-align-norm-four-layers/test-plan.md`（两行更正注记）
- 副本：`.dsh/skills/` 镜像同步
- 台账承接：F-167 / F-168（`dev-notes/issues.md`）

## 上游引用

- 静态检查判定口径：`norms/flow/AGENTS-test-flow.md` §2.4
- 静态检查声明 schema：`norms/flow/AGENTS-deploy.md` §10.1
- 证据体例与寻址：`norms/core/evidence-contract.md`；`skills/_shared/references/raw-evidence-contract.md`
- 报告契约（e2e 证据面口径）：`norms/core/report-contract.md`
- 旧名台账：`norms/core/retired-names.yaml`
- 台账来源：`dev-notes/issues.md` 的 F-167 / F-168

## 触碰路径

```text
deploy/project.yaml
deploy/deploy.sh
deploy/tests/entry-contract.test.sh
norms/flow/AGENTS-test-flow.md
norms/core/AGENTS-glossary.md
skills/aind-workitem-register/references/ledger-standards.md
dev-notes/feature/2026.11.26-align-norm-four-layers/test-plan.md
.dsh/skills/aind-workitem-register/references/ledger-standards.md
```
