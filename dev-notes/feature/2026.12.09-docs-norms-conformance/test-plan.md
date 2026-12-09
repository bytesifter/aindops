# 迭代测试计划：docs-norms-conformance

- 分支：feature/docs-norms-conformance
- 批次：2026.12.09

## 覆盖取舍

- **unit**：本轮新增与改动的判定面集中在共享检查器——`check_docs.py` 的两项新断言（产品 tag 命名、技术方案两项义务）、`check_norms.py` 的规范一致性、`check_core_snapshot.py` 的快照对拍；共享 pytest 内含检查器行为回归，故判定正确性由 unit 层直接承载。**覆盖需求**：R-1、R-2、R-3、R-4、R-5、R-6、R-10、R-11、R-12。
- **systest**：规范正文改动横跨 `norms/core/` 四个文件（`AGENTS-docs.md` / `AGENTS-project.md` / `closeout-orchestration.md` / `gate-rubric.md`），跨检查器面（规范一致性 + 快照对拍 + 契约守卫），且需对 5 个 change 做结构校验 → 由 systest 层的「六检查器逐个 + `openspec validate`」承载。**覆盖需求**：R-1~R-13 全体（结构校验与跨检查器一致性）。
- **e2e**：人裁（2026-12-09，三层全跑）。改动面虽不含 `deploy/` 本身，但本批改了部署落点判据的消费面（`norms/core/AGENTS-docs.md` §1.8 与 `norms/agents-defaults.yaml` 的 `layout`）与共享检查器，故以部署域全动词演练验证「规范与检查器变更后入口仍可跑通」；本仓零工作负载，演练只涉入口自身存活与回收，不涉镜像构建产物。**覆盖需求**：R-7、R-8、R-9（迁位后入口与落点可用性）、R-13（判据脱管结论不破坏入口）。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "本轮断言落点均在共享检查器（check_docs 两项新断言 / check_norms / check_core_snapshot），unit 层直接覆盖判定正确性；共享 pytest 含检查器行为回归"
  - layer: systest
    stance: needed
    reason: "规范改动横跨 norms/core 四文件，属跨检查器面（规范一致性 + 快照对拍 + 契约守卫），且需对 5 个 change 逐个做结构校验"
  - layer: e2e
    stance: needed
    reason: "人判 2026-12-09（确认人：会话 lead）：本批触及部署落点判据的消费面（AGENTS-docs §1.8 与 agents-defaults layout）与共享检查器，以部署域全动词演练验证入口仍可跑通"
```

## 通过标准

- **unit**：`python -m pytest skills/_shared/tests -q` 全绿（含既有用例与检查器行为回归）；两项新断言的夹具三态逐条实测成立——① 无 `docs/technical/` → `skipped` ② 有目录但缺决策摘要或上游锚 → 报 finding ③ 合规 → 通过；无 tag → `skipped`、`v1.0.0` → 报 finding、`1.2.3` → 通过。
- **systest**：六检查器逐个 `exit 0`（`check_norms` / `check_docs` / `check_core_snapshot` / `check_skill_contracts` / `check_issue_ledger` / `check_demand_backlog`）+ `openspec validate` 对 5 个 change 逐个 `rc=0`。**已知基线**：`check_skill_contracts` 在本仓与 master 均有 2 处 `roadmap` 旧名命中（`AGENTS-glossary.md:63` / `ledger-standards.md:51`），非本批引入，通过标准按「无新增命中」判定。
- **e2e**：部署域入口全动词演练逐个 `exit 0`——`build`（本仓零工作负载：幂等成功且不产出镜像）→ `up`（确保目标 ns 存在，不部署工作负载）→ `check --env <env> --json`（`overall` 非 `fail`）→ `smoke`（ns 与入口自身存活）→ `recycle`（ns + 镜像 tag 幂等回收）。证据落本迭代 `test-reports/e2e/`（summary 含 timing + 原始日志）。**前提**：目标机可达（`machines/active` 可解析）；不可达则本层记 `blocked` 并交人裁，不记 `pass`。
