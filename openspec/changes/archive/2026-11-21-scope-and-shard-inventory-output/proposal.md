# Proposal

## Why

盘点 / 枚举引擎缺「范围过滤 + 分片输出」：`skills/_shared/worktree_inventory.py:1319-1322` 参数面仅 `--project` / `--master-dir` / `--opencode` / `--json`，无 `--only` / `--item` / `--since`；`:1341-1345` 把 `build_inventory` 的全量 JSON（`indent=2`）直接 print 进 stdout，无分片、无落盘索引；处置判定引擎 `skills/_shared/worktree_classify.py:481-500` 也只接受全量盘点入参。处置型 skill 因此被绑死在扫描型全量盘点上——`skills/and-env-tidy/SKILL.md:58` 与 `skills/and-env-inspect/SKILL.md:53` 的盘点义务均委托 `and-worktree-audit` 全量。每轮治理 / 收口全量扫描并整包读入，上下文随对象数线性放大；「只看某一棵树 / 某批会话」不生效，只能人工全文读；报告被迫全量摊开（需求台账 D-24，60 [3,5,1,3,2] / P1，已立项，承接 2026.11.20-skill-input-hardening）。

## What Changes

- `worktree_inventory.py` 增三个范围过滤参数（过滤发生在收集后、输出前，数据源取数面与回退链不动）：
  - `--only <type,...>`：限定产出的对象面（对象类型闭集取自盘点契约输出结构的对象清单键）；
  - `--item <type>:<id>`：可重复点名（形态对照 `skills/_shared/scripts/ledger/ledger.py:315` 的 `--item` 先例）；
  - `--since <天数>`：按对象各自载体活跃字段的时间下限过滤（只保留近 N 天有活跃的对象）；
- 输出增「索引落盘 + 摘要 stdout + 按对象读」分片形态：显式指定落盘目录时明细写盘、stdout 只出索引摘要、处置单对象读逐对象文件；
- 兼容面锁定：`--project` / `--master-dir` / `--opencode` / `--json` 既有参数行为 [必须] 保持；无过滤参数调用维持现行全量 stdout 形态（扫描型消费者不破）；
- 过滤不静默：被过滤排除的对象面省略输出（[禁止] 以空集冒充）+ 新增 filter 记因面（原值与 kept / excluded 计数），遗漏口径可复核；
- 消费侧口径分工：扫描型（and-worktree-audit）[必须] 保持全量发现能力；处置型（and-env-tidy / and-feature-discard / and-env-inspect）显式收窄为点名 / 过滤盘点并 [必须] 记遗漏口径；
- 盘点契约同步：`skills/_shared/references/inventory-contract.md` 增「范围过滤与分片输出」契约节。

不新增 norms 正文、不重建 spec：本仓不承载 specs（根 `AGENTS.md` §六.9），本 change 已声明 `skip_specs: true`。

## Capabilities

### New Capabilities

（无——本 change 已声明 `skip_specs: true`（`.openspec.yaml`）：本仓不设 specs（根 `AGENTS.md` §六.9），交付面为引擎脚本 / 契约随包文件 / 消费侧义务句，无 spec 级行为变化，本小节留空。）

### Modified Capabilities

（无——同上；盘点行为契约落 `skills/_shared/references/inventory-contract.md` 随包维护，不建 spec delta。）

## Impact

- `skills/_shared/worktree_inventory.py`：main() 参数面（过滤三参数 + 落盘参数）与输出通道（收集后投影 / 索引落盘 / 摘要 stdout）；
- `skills/_shared/worktree_classify.py`：判定入参接受过滤后子集（被省略对象面容错记因，[禁止] 误判为空集事实），全量入参行为不变；
- `skills/_shared/references/inventory-contract.md`：增「范围过滤与分片输出」契约节；
- 消费侧义务句：`skills/and-env-tidy/SKILL.md:58`、`skills/and-env-inspect/SKILL.md:53`（处置轮自跑盘点可用过滤 + 记遗漏口径）、`skills/and-worktree-audit/SKILL.md:57`（扫描路径 [禁止] 传过滤参数、覆盖面不变）、`skills/and-feature-discard/SKILL.md:12`（候选报告为收窄盘点时沿用其遗漏口径）；
- `skills/_shared/read_inventory_slice.py`：新增按对象读小工具（纯文件读取面，读索引目录的单对象文件，[禁止] 发起数据源查询，见 design.md D5）；
- 测试：`skills/_shared/tests/test_worktree_inventory.py`、`test_worktree_classify.py` 增过滤 / 分片 / 容错用例与全量回归锁；
- 上游：`dev-notes/backlog.md` D-24 行（状态推进归 master 侧台账单写者，不在本 change 任务内）；上游缺层——无独立技术方案文档，上游 = 台账行（D-24）+ 盘点契约现行实现（`skills/_shared/references/inventory-contract.md`，0.2）；
- 同批关联：同树 `make-skill-inputs-executable`（F-117）把 skill「入参」升级为被引擎消费的断言，本 change 的过滤参数是其机械前置；实施顺序推荐本 change 先落引擎面，两 change 互不阻塞起草。
