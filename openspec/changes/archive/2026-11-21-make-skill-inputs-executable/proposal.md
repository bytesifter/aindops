# Proposal

## Why

skill「入参」章是契约装饰、不可执行：契约守卫 I6 只断言章存在——`skills/_shared/tests/check_skill_contracts.py:313-330` 用 `CHAPTER_PATTERNS`（`:63-72`，其中 `("入参", ("入参",))`）对标题做包含匹配，标题在即通过，入参是否被任何引擎消费**不判定**；加载面 `skill` 工具零参数，入参只能靠模型读散文自解析（无必填 / 无类型 / 无停止联动）。本轮实测 28 个 `and-*` `SKILL.md` 全部带「## 入参」章（`openspec-*` 9 个无此章，入参走 CLI 参数），而全仓把入参下沉到引擎的唯一落点是 `skills/_shared/scripts/ledger/ledger.py:315`（`--item`）。后果是处置型 skill 被绑死在全量处理——人或调用方点名的范围不生效，「有入参」不可复核，新 skill 照模板补章而不补执行面。（问题台账 F-117，60 [3,5,1,3,2] / P1，已派发，承接 2026.11.20-skill-input-hardening）

## What Changes

- `SKILL.md`「入参」章升级为**结构化入参表**（列闭集：参数 / 必填 / 默认 / 类型 / 引擎绑定 / 缺席行为），散文说明保留表后；
- 契约守卫 I6 由「章存在」升级为三层断言：**I6a** 章与表存在；**I6b** 列齐且取值合法（必填 ∈ 必填 / 可选；缺席行为 ∈ 停止并报原因 / 取声明默认）；**I6c 引擎绑定可解析**——绑定写 `<脚本路径> <参数串>`，断言脚本存在且每个 `--<name>` 出现在该脚本参数面、动词 token 命中该脚本的 `verb_*` 函数，或无引擎消费面时显式声明「不适用（无引擎消费面）」；
- 任一「必填」行的缺席行为 [必须] 落闭集取值，[禁止] 留空或写「视情况」——处置型 skill 的必填 / 默认 / 停止联动由此获得机械位置；
- 按守卫产出的**缺口清单**逐 skill 补表述（先出清单再生产，[禁止] 一次性重写 28 份正文）；
- 入参表契约随包落 `skills/_shared/references/skill-input-contract.md`（格式 / 取值闭集 / 绑定写法 / 不适用声明）；`norms/AGENTS-skill.md` §三 只加一行指针，不复制表格正文；
- 加载面零参数作**根因记录**（design D4），本 change [禁止] 改 harness；F-118 的 token 测量缺口在本 change 记现象与口径草案，实现归 D-25，不预支。

不新增 spec：本仓不设 specs（根 `AGENTS.md` §六.9），本 change 已声明 `skip_specs: true`。

## Capabilities

### New Capabilities

（无——本 change 已声明 `skip_specs: true`（`.openspec.yaml`）：本仓不承载 specs（根 `AGENTS.md` §六.9），交付面为契约守卫脚本 / 随包契约 / 各 `SKILL.md` 表述，无 spec 级行为变化，本小节留空。）

### Modified Capabilities

（无——同上；入参表形态规则落 `norms/AGENTS-skill.md` §三 一行指针 + `skills/_shared/references/skill-input-contract.md` 随包正文，不建 spec delta。）

## Impact

- `skills/_shared/tests/check_skill_contracts.py`：I6 拆为 I6a-I6c，新增入参表解析与引擎绑定断言（含缺口清单输出面）；
- `skills/_shared/tests/test_check_skill_contracts.py`：新增表结构 / 列闭集 / 绑定解析 / 不适用声明 / 反例（故意改坏夹具）用例；
- `skills/_shared/references/skill-input-contract.md`：新增（入参表形态唯一权威：列定义、取值闭集、绑定写法、动词形态豁免、不适用声明措辞）；
- `norms/AGENTS-skill.md` §三：加一行「入参 [必须] 为结构化表，格式权威 = `skills/_shared/references/skill-input-contract.md`」（不写死列，避免规范与守卫双事实源）；
- 28 个 `and-*` `SKILL.md`：按缺口清单补入参表（处置型优先：`and-env-tidy` / `and-feature-discard` / `and-env-inspect` / `and-feature-inspect` / `and-worktree-audit` / `and-feature-qualify` / `and-feature-admit` 及其余按清单）；每份行为正文变更 [必须] 提升 frontmatter `version`，副本由 `skills/_shared/local_copy_sync.py` 同步；
- 上游：`dev-notes/issues.md` F-117 行（状态推进归 master 侧台账单写者，不在本 change 任务内）；上游缺层——无独立技术方案文档，上游 = 台账行（F-117）+ 契约守卫现行实现（`check_skill_contracts.py`，I6）+ `norms/AGENTS-skill.md` §三；
- 同批关联：同树 `scope-and-shard-inventory-output`（D-24）提供引擎过滤面（`--only` / `--item` / `--since`），是本 change 引擎绑定断言的真实消费对象，实施顺序 [推荐] 引擎面先行；两 change 互不阻塞起草。
