# Tasks

## 1. 契约侧降指针

- [x] 1.1 `skills/_shared/references/skill-input-contract.md:42`：删除与 `norms/AGENTS-skill.md` §三 同义的解析段判据正文（三分闭集 + 注释不算命中），降为 §三 指针句（与 `:41` 指针形态一致）；验证 = 该文件 grep 不再含「add_argument(`、「case "$1"`」判据正文，且含 norms §三 指针
- [x] 1.2 `:32-39` 示例表列头「判定」→「预期判定（由 norms §三派生）」；验证 = 表头改名且 6 行样例文本不动

## 2. 守卫侧改锚

- [x] 2.1 `skills/_shared/tests/check_skill_contracts.py:356`：按 `:79` 模板改写——「判据权威：`norms/AGENTS-skill.md` §三「入参表」；本守卫是其实现面之一」，删除「契约 = 形态权威 / 唯一实现面」表述；验证 = grep 该文件不再把契约称为「权威」
- [x] 2.2 `:400`：改为「判定口径见 `norms/AGENTS-skill.md` §三『参数解析段判据』」；验证 = I6c docstring 无契约判据指针
- [x] 2.3 副本同步：`local_copy_sync.py` 同步 `.dsh/skills/` 副本面；验证 = 副本与源 diff 为空

## 3. 验证取证（四条已收口项闭环）

- [x] 3.1 对照 `e9b825a6` 逐条复核 F-126 / F-124 / F-127 / F-122：每条出「登记问题 × 当前现实 × 证据指针」对照行，落验证报告（迭代 `test-reports/`）；验证 = 四行齐全、证据指针可达
- [x] 3.2 全树取证：I6a-I6d 断言全绿（`check_skill_contracts.py` 28 份 SKILL.md）+ `check_norms.py` + 台账双 checker（`check_issue_ledger.py` / `check_demand_backlog.py`）rc=0，输出留档；验证 = 四命令 rc=0 留痕

## 4. 集成验收

- [x] 4.1 `openspec validate` 本 change 通过（skip_specs 已声明）；验证 = 命令 rc=0

## Workflow follow-up

- 准出（and-feature-qualify）时按承接更新 F-126 / F-124 / F-127 / F-122 / F-145 五行进展。
- admit 归档时按承接关闭五行：四条以验证报告为关闭依据，F-145 以实施 diff 为依据。
