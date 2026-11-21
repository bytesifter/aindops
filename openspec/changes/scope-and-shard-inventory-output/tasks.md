# Tasks

## 1. 契约先行：范围过滤与分片输出契约节

- [ ] 1.1 文档：`skills/_shared/references/inventory-contract.md` 增「范围过滤与分片输出」契约节——`--only` / `--item` / `--since` 取值闭集与对象锚点 / 活跃锚映射表（按 design.md D3 表定稿，先复核闭集成员初名单这一「待裁决」项）、`filter` 记因面结构（D4）、`--output-dir` 分片形态与索引目录树（D5）、兼容面锁定句（D6）、消费侧 `inventory_scope` 遗漏口径记法（D7），版本记录加一行；验证：契约节与 design.md D1-D7 逐条比对一致，映射表行数 = 闭集成员数

## 2. 引擎范围过滤参数（--only / --item / --since）

- [ ] 2.1 编写测试：`skills/_shared/tests/test_worktree_inventory.py` 增参数面用例——`--only` 闭集内 / 闭集外 type、`--item` 可重复点名与最左 `:` 切分、`--since` 正整数校验、同 type 下 `--only` 与 `--item` 并用 → rc=2（D2 互斥）；验证：跑新用例先红（现实现无这些参数）
- [ ] 2.2 实现代码：`worktree_inventory.py` main() 增三参数与收集后投影（D1：`build_inventory` 与回退链 / 记因面不动），输出顶层 `filter` 键（D4：faces kept / excluded / kept_unverifiable 计数，无过滤参数时键不出现）；验证：2.1 用例转绿、`python -m pytest skills/_shared/tests/test_worktree_inventory.py` 全绿
- [ ] 2.3 编写测试：投影语义用例——`--only` 后其余对象面省略输出且 filter 计数如实、`--since` 排除近 N 天外活跃对象且活跃锚 `null` 的对象保守保留（kept_unverifiable）、`correlations` 随端点收缩且孤儿区重算、`data_plane` 的 `unobserved:<reason>` 原值保留（D1 / D3 / D4）；验证：跑新用例先红
- [ ] 2.4 实现代码：投影规则按 D3 映射表落笔（对象型清单键按锚点过滤、投影面随源类型走、db_probe 不触及）；验证：2.3 用例转绿、全文件既有用例不破

## 3. 分片输出（索引落盘 + 摘要 stdout + 按对象读）

- [ ] 3.1 编写测试：`--output-dir` 触发分片用例——`inventory.json` 含过滤后索引 + filter 面、`objects/<type>/<anchor>.json` 逐对象文件落盘、stdout 只出摘要（`--json` 机器读摘要 / 缺省人类可读行）、未命中 `--item` → rc=2 非零退出且记因指名（[禁止] 静默空索引）、无 `--output-dir` 时输出形态与现行全量逐字节一致（回归锁，D5 / D6）；验证：跑新用例先红（现实现无落盘分支）
- [ ] 3.2 实现代码：main() 增 `--output-dir` 分支与索引落盘 / 摘要 stdout；验证：3.1 用例转绿、回归锁用例证明无参调用形态不变
- [ ] 3.3 编写测试：新增 `read_inventory_slice.py` 读面用例——合法 `--index-dir <dir> --type <type> --anchor <id>` 输出单对象文件内容、非法 type / 锚点不存在 → 非零退出带记因；验证：跑新用例先红（工具不存在）
- [ ] 3.4 实现代码：新增 `skills/_shared/read_inventory_slice.py`（纯文件读取面：入参校验后读 `objects/<type>/<anchor>.json` 入 stdout 立即退出，[禁止] 发起任何数据源查询，D5）；验证：3.3 用例转绿

## 4. 处置判定引擎子集容错

- [ ] 4.1 编写测试：`skills/_shared/tests/test_worktree_classify.py` 增子集输入用例——含 `filter` 键的盘点 JSON：被省略对象面按「未观测」容错记因、[禁止] 判「可信空集」（`data_plane.degraded` 先例同款语义），无 `filter` 键的全量 JSON 判定行为逐字节不变（D6）；验证：跑新用例先红
- [ ] 4.2 实现代码：`worktree_classify.py` decide() 对 `filter` 键的容错分支；验证：4.1 用例转绿、该文件既有用例全绿

## 5. 消费侧口径分工

- [ ] 5.1 编写测试：`skills/_shared/tests/check_skill_contracts.py`（或就近守卫）增断言——`and-worktree-audit` L0 采集句存在「[禁止] 传过滤参数」红线声明（扫描型全量红线的机械守卫）、`and-env-tidy` / `and-env-inspect` 盘点句存在 `inventory_scope` 记法；验证：跑守卫先红（现状四处 SKILL.md 均无对应声明）
- [ ] 5.2 文档：`skills/and-env-tidy/SKILL.md:58` 与 `skills/and-env-inspect/SKILL.md:53` 盘点义务句补「自跑盘点可带过滤收窄 + [必须] 记 `inventory_scope`（filter 面摘要），收窄结论 [禁止] 冒充全量口径」；`skills/and-worktree-audit/SKILL.md:57` L0 采集句补「[禁止] 传过滤参数，全量发现能力不变」；`skills/and-feature-discard/SKILL.md:12` 补「候选报告带 `inventory_scope` 时 [必须] 沿用其遗漏口径」；验证：5.1 守卫转绿，四处义务句与契约节 / design.md D7 口径逐句比对一致，现行「复用优先、缺失自跑」链句式未被破坏

## 6. 集成验证

- [ ] 6.1 编写测试并全量验证：`python -m pytest skills/_shared/tests/` 全量（含新用例计数）+ 守卫脚本全跑——验证：全绿零 fail；无过滤参数调用输出与改造前基线一致（回归锁复核）；design.md Open Questions 三项在实现完成后复核定稿

## Workflow follow-up

- 台账 D-24 状态推进（已立项 → 已修 / 关闭）由 master 侧台账单写者在收口链执行（[禁止] feature 侧直改 `dev-notes/backlog.md`）。
- 实施完成后按项目流程准出 / 归档（上层治理能力从 `openspec list` 发现 complete 状态驱动）。
- 处置型收窄的强制立法（点名对象已知时 [必须] 收窄）归同批 `make-skill-inputs-executable` 裁决，本 change 不预支。
