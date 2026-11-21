# Tasks

## 1. 权威表与守卫（表先行）

- [x] 1\.1 编写测试：`skills/_shared/tests/test_check_skill_contracts.py`（或就近新建 `test_entry_anchors.py`）增用例——某 `SKILL.md` 未命中权威表 → 红；表内出现 `skills/and-*/` 之外的行 → 红；某 skill 的锚点域不在闭集 `governance` / `object` / `host` → 红；某 skill 入口章指向不含自身的表 → 红（悬空指针）；验证：跑新用例先红（现状 28 个里 24 个未入表）
- [x] 1\.2 实现代码：守卫增入口锚点完整性断言（成员集按 `skills/and-*/` 目录推导，[禁止] 写死清单；悬空指针判定 = 入口章引用的 `§一` 权威表须含本 skill）；验证：1.1 用例转绿
- [x] 1\.3 文档：`skills/_shared/references/safety-redlines.md` §一 改写为「执行入口（全 skill 权威表）」28 行 × 5 列（`skill` / `锚点域` / `入口判定` / `机械面` / `指纹要求`），按 design D1 的域归属落笔（10 governance / 12 object / 6 host）；验证：1.2 守卫转绿；表行数 = 28 且与目录名逐一相等

## 2. 悬空指针与散文去重

- [x] 2\.1 文档：`skills/and-env-inspect/SKILL.md:52` 与 `skills/and-feature-inspect/SKILL.md:48` 改指 §一 权威表，保留各自输入门槛句；验证：守卫悬空项为零
- [x] 2\.2 文档：28 份 `SKILL.md` 入口章中与权威表重复的规则句改指针（[禁止] 复述表内规则），只留本 skill 入口细节；每份改动提升 frontmatter `version`；验证：抽查 5 份确认无「master worktree」类重复判据句；`check_skill_contracts.py` 全绿

## 3. 执行强度最低线

- [x] 3\.1 编写测试：守卫增断言——每个 skill 的「机械面」列取值 ∈ {`G1`, `Step 0`, `无（仅指认 + 指纹）`}，且取值为 `无（仅指认 + 指纹）` 时其 `SKILL.md` 入口章 [必须] 含指纹义务句；annotation：`governance` 域成员 [必须] 取 `G1` 或 `Step 0`（`无` 非法）；验证：跑新用例先红
- [x] 3\.2 文档：治理域 7 个仅散文的 skill（`and-env-inspect` / `and-feature-inspect` / `and-workitem-close` / `and-workitem-dispatch` / `and-workitem-grade` / `and-workitem-register` / `and-worktree-audit`）逐一升 B 档（Step 0 自查 + 指纹义务；`and-worktree-audit` 已有 Step 0，补指纹义务即可）；`and-feature-admit` 的 G1 引用改指权威表机械面列；验证：3.1 用例转绿

## 4. host 域口径与指纹

- [x] 4\.1 文档：host 域 6 个（`and-localenv-clean` / `and-localenv-migrate` / `and-machine-observe` / `and-machine-provision` / `and-machine-repair` / `and-machine-retire`）补入口口径句——本机执行 vs 仅 andops 仓库的可指认判据 + `entry_fingerprint` 义务；按 design D4 的裁决结果落笔（未裁决时先落 B 档机械部分）；验证：6 份入口章含「可指认」与指纹两句，无「固定 master」表述
- [x] 4\.2 文档：`skills/_shared/references/report-contract.md` §三 Envelope 增 `entry_fingerprint` 四字段（`branch` / `worktree` / `host` / `session`）与 `N/A（<原因>）` 填法（design D5）；验证：与 `base-definition.md` §七 降级记法口径一致，旧报告不回溯失败
- [x] 4\.3 编写测试：报告 schema 校验用例——带 `entry_fingerprint` 的新报告过、缺字段或空值 → 红、`N/A（宿主不支持会话映射）` → 过；验证：跑新用例先红（现 schema 无该字段）

## 5. 集成验证

- [x] 5\.1 编写测试并全量验证：`python -m pytest skills/_shared/tests/` 全量 + `check_skill_contracts.py` + `check_norms.py` + `check_skill_copy_sync.py`；验证：全绿零 fail；28 命中 / 悬空为零 / 域闭集三项实证；`openspec validate align-skill-entry-anchors` 通过

## Workflow follow-up

- 台账 F-107 状态推进（已派发 → 已修 / 关闭）由 master 侧台账单写者在收口链执行（[禁止] feature 侧直改 `dev-notes/issues.md`）。
- 实施完成后按项目流程准出 / 归档（上层治理能力从 `openspec list` 发现 complete 状态驱动）。
- host 域 A / B 裁决若选 A，须在本 change 内追加「例外表落点与判据」任务，且 [禁止] 让例外表与主表分裂（design D4）。
