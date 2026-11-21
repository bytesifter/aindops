# Tasks

## 1. 入参表契约（格式先行）

- [x] 1.1 文档：新增 `skills/_shared/references/skill-input-contract.md`——六列定义与固定顺序（design D1）、`必填` / `缺席行为` 取值闭集、引擎绑定写法（`<脚本路径> <参数串>`）、动词形态豁免（`verb_<name>`）、`不适用（无引擎消费面）` 措辞、表上方「加载面零参数」缓解句（D4）、F-118 测量口径草案（D5）；验证：与 design D1-D5 逐条比对一致，无 `SHALL` / `MUST`
- [x] 1.2 文档：`norms/AGENTS-skill.md` §三 正文加一行指针「入参 [必须] 为结构化入参表；列闭集与引擎绑定写法权威 = `skills/_shared/references/skill-input-contract.md`」（[禁止] 复制表格正文，§六.10）；验证：`python skills/_shared/tests/check_norms.py .` rc=0，diff 仅新增一行

## 2. 守卫 I6a / I6b：章 + 表结构

- [x] 2\.1 编写测试：`skills/_shared/tests/test_check_skill_contracts.py` 增用例——缺「入参」表 → 红；表缺一列 → 红；`必填` 列写成非闭集字样 → 红；`缺席行为` 列留空 / 写「视情况」→ 红；六列齐全的正面夹具 → 过；验证：跑新用例先红（现实现只查标题）
- [x] 2\.2 实现代码：`check_skill_contracts.py` 把 I6 拆 I6a（章 + 表存在）/ I6b（列齐 + 取值闭集 + 必填行不留空），表解析按二级标题下第一张 Markdown 表；验证：2.1 用例转绿、该文件既有 I6 用例（若引用 `chapter_issues()`）同步调整后全绿

## 3. 守卫 I6c：引擎绑定可解析

- [x] 3\.1 编写测试：绑定脚本不存在 → 红；绑定 `--items` 而脚本只有 `--item` → 红；`不适用（无引擎消费面）` → 过；`ledger.py --item` 正例 → 过；`deploy/deploy.sh test --async` 动词形态 → 过；注释里出现 `--x` 但参数解析段无该分支 → 红；验证：跑新用例先红
- [x] 3\.2 实现代码：`check_skill_contracts.py` 增 I6c（脚本存在性 + 参数解析段命中，口径按 design D3；先以 `ledger.py --item` 与 `worktree_classify.py` 正反例校准）；验证：3.1 用例转绿，校准两例判定正确

## 4. 缺口清单与逐 skill 补表述

- [x] 4\.1 编写测试（取数）：跑新守卫产出缺口清单，落 `dev-notes/feature/2026.11.20-skill-input-hardening/input-gap-list.md`（列 skill / 缺口类型 / 建议补法 / 是否处置型）；验证：清单覆盖 28 个 `and-*` `SKILL.md` 全部命中（含「不适用」判定），条数与守卫输出一致
- [x] 4\.2 文档：处置型族先补（`and-env-tidy` / `and-feature-discard` / `and-env-inspect` / `and-feature-inspect` / `and-worktree-audit` / `and-feature-qualify` / `and-feature-admit`）——入参表 + 必填行缺席行为 `停止并报原因`（或 `取声明默认`）；引擎面已有参数的按真实参数绑定；验证：守卫对这 7 份全绿
- [x] 4\.3 文档：其余 `and-*` 按清单补「不适用（无引擎消费面）」或真实绑定；每份改动 [必须] 提升 frontmatter `version`；验证：`python skills/_shared/tests/check_skill_contracts.py` 全绿（零 issues），`local_copy_sync.py` 同步后副本一致
- [x] 4\.4 文档：F-118 现象面与测量口径草案落 design / 迭代目录说明（不进产品代码、不写断言）；验证：草案含「计量对象 / 落点 / 不进守卫」三要素，与 design D5 一致

## 5. 集成验证

- [x] 5\.1 编写测试并全量验证：`python -m pytest skills/_shared/tests/` 全量 + `check_skill_contracts.py` + `check_norms.py` + `check_skill_copy_sync.py` 全跑；验证：全绿零 fail；五类故意改坏的夹具在「改坏 → 红 → 复原」三步中逐一实证（防二次装饰，design D2 红判据）；`openspec validate make-skill-inputs-executable` 通过

## Workflow follow-up

- 台账 F-117 状态推进（已派发 → 已修 / 关闭）由 master 侧台账单写者在收口链执行（[禁止] feature 侧直改 `dev-notes/issues.md`）。
- 实施完成后按项目流程准出 / 归档（上层治理能力从 `openspec list` 发现 complete 状态驱动）。
- 「处置型 skill 点名已知 [必须] 收窄」的强制立法：本 change 的缺席行为闭集是它的落点；与 `scope-and-shard-inventory-output` 的 `inventory_scope` 记因口径在实施期对齐一次，不预支本 change 之外的裁决。
