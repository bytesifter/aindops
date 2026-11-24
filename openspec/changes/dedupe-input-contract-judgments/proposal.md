# Proposal：dedupe-input-contract-judgments

## Why

入参形态判据的权威已被 `e9b825a6` 上移 `norms/AGENTS-skill.md` §三（F-126 已收口），但消费侧仍把随包契约当判据权威：`skill-input-contract.md:3` 自述「本文件不复述判据」，`:42` 却近逐字复述解析段判据正文、`:32-39` 示例表「判定」列直出 `[通过]` / `[失败]` 绑定结论；守卫 `check_skill_contracts.py` 两处 docstring（`:356`「形态权威：契约（本守卫是唯一实现面）」、`:400`「判定口径见契约 §三」）把契约当权威——同一判据两处副本随改漂移，且契约的「不承载判据」自声明与正文自相矛盾。同批四条（F-126 / F-124 / F-127 / F-122）登记的实施面已由 `e9b825a6` 全部落地（逐条核实：§三完整承载、`../` 已改反例、I6d 已实现、复述句已删），只缺显式验证与台账闭环。

## What Changes

- **契约 `:42` 判据复述纯指针化**（裁决 2-a）：删除与 `norms/AGENTS-skill.md` §三同义的判据正文（解析段三分 + 注释不算命中），降为 §三指针；陷阱提醒不留副本（norms 同义正文已覆盖）。
- **契约 `:32-39` 示例表「判定」列改名**：「判定」→「预期判定（由 norms §三派生）」，语义自洽为样例派生结论而非独立判据；不另加声明行。
- **守卫两处判据锚改指 norms**：`:356` 与 `:400` 按 `:79` 既有模板（「判据：`norms/AGENTS-skill.md` §三；样例：`_shared/references/skill-input-contract.md`」）改写，纯 docstring / 文案，零行为改动。
- **四条验证闭环**（裁决 1-a，并入本 change 承载）：对照 `e9b825a6` 逐条复核 F-126 / F-124 / F-127 / F-122 的登记问题已消，跑 I6a-I6d 全树取证 + 台账双 checker，验证报告落迭代 `test-reports/`；四条在 admit 归档时按「验证已消」关闭。

## Capabilities

### New Capabilities

无（本仓 openspec 为变更工作台，不设 specs——`AGENTS.md` §六.9；`.openspec.yaml` 已声明 `skip_specs: true`）。

### Modified Capabilities

无（复述降级与文案改锚，无 spec 级行为变化）。

## Impact

- **随包契约**：`skills/_shared/references/skill-input-contract.md`（§三 两处）。
- **守卫**：`skills/_shared/tests/check_skill_contracts.py`（两处 docstring，不改断言逻辑）。
- **消费方**：28 份 `SKILL.md` 入参表零改动（I6a-I6d 断言不变，复跑应全绿）；`check_norms.py` 复跑；副本 `.dsh/skills/` 同步面（`local_copy_sync.py` 义务）。
- **前置**：无外部依赖（norms 权威已在位，与 C 组的 §1.8 定稿无顺序耦合）。
- **台账承接**：F-126 / F-124 / F-127 / F-122 / F-145 五行（本 change 承接；admit 归档时按承接关闭——四条以验证结论为关闭依据，F-145 以实施 diff 为依据）。
