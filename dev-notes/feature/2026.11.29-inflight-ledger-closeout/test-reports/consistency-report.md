# change↔代码一致性核对报告（qualify 步骤 4）

- 时间：2026-11-29 22:30
- 分支：feature/inflight-ledger-closeout（HEAD `48b90208`）
- 档位（profile）：delivery
- 核对对象（本步重取）：`fix-inflight-carrier-closure` / `wire-ledger-push-after-append` / `carry-closeout-threshold-tasks`（与第 3/4 门口径一致）
- 核对方式：`openspec validate`（三条均 `valid`）+ change 声明（What Changes / 触碰路径）↔ 代码逐项核对。**偏差**：openspec CLI 无独立 verify 子命令（`openspec --help` 仅 list / archive / validate / show / templates / schemas），故以 validate + 声明↔代码逐项核对替代，结论逐条给 `<file>:<line>` 证据。

## 结论字段

**可复核 CRITICAL 数：0**

## CRITICAL

（无）

## WARNING

| # | 对象 | finding | 判定依据 |
|---|---|---|---|
| W1 | `carry-closeout-threshold-tasks` | 判据/证据行号在长文件中会随改动漂移（本 change 已修正 F-36/F-46 两处历史漂移，但自身新增行号同样有漂移风险） | `openspec/changes/carry-closeout-threshold-tasks/design.md` §D6：指针只修活跃面、台账行号漂移交 master；属可记账项，不阻断 |

## SUGGESTION

| # | 对象 | finding | 判定依据 |
|---|---|---|---|
| S1 | `wire-ledger-push-after-append` | 推送目标依赖 upstream 配置；若下游项目未配 upstream 会稳定记 `skipped_no_upstream`（设计如此，但首次接入者可能误读） | `skills/_shared/scripts/ledger/ledger.py:1185`（`_push_ledger`）+ `skills/and-workitem-register/references/ledger-standards.md:100` |

## 声明 ↔ 代码覆盖明细

| change | 声明要点 | 代码证据（file:line） |
|---|---|---|
| fix-inflight-carrier-closure | 四态 + 单一实现 | `skills/_shared/scripts/ledger/ledger.py:310`（`_feature_branches`）、`:318`（`_classify_carrier`）、`:98`（`CARRIER_STATES`） |
| fix-inflight-carrier-closure | 候选口径 ∪ stale | 同文件 `:518`（`STALE_CANDIDATE_REASON`）、`plan_dispatch` 内 `stale` 参数消费 |
| fix-inflight-carrier-closure | 出口分流建议 | 同文件 `:554`（`stale_in_flight_report`）、`:529` / `:535`（change 回退解析） |
| fix-inflight-carrier-closure | legacy 写入口拒收 | 同文件 `:1066`（validate_event 的 legacy 拒收断言） |
| fix-inflight-carrier-closure | parallel 在途侧 | 同文件 `:704-715`（`tree_missing` 批标记） |
| wire-ledger-push-after-append | 引擎推送 + 五档 | 同文件 `:1172`（`_upstream_ref`）、`:1185`（`_push_ledger`）、`:1203`（`ANDOPS_LEDGER_NO_PUSH`）、`:1759`（`--no-push`） |
| wire-ledger-push-after-append | 标准写实 | `skills/and-workitem-register/references/ledger-standards.md:100`（§9.1-4）、`:107`（§9.2 验收）；`skills/and-feature-admit/SKILL.md:70` |
| carry-closeout-threshold-tasks | 治理侧 prune 调用点 | `norms/flow/governance-standards.md:67` / `:109`、`skills/and-env-tidy/SKILL.md:73` |
| carry-closeout-threshold-tasks | 文档映射 / 指针审计 | 活跃面 `docs/architecture/contracts/evidence` 零命中（norms / skills / docs 全树）；映射引用指向 `norms/flow/AGENTS-docs-flow.md` §二 |

> 本报告不作为 `and-feature-admit` 合并门禁的输入（门禁只消费 `summary.json`）。
