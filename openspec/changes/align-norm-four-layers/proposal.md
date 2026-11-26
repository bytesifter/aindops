# Proposal

## Why

规范体系的层模型现在有两份互不相容的清单：[根 `AGENTS.md` §2.1](../AGENTS.md) 的「核心层 / 流程层 / 默认值层 / 项目扩展层」与 [契约 §一](../../../norms/core/norm-ownership-contract.md) 的「core 契约 / business 约定 / 声明值」。两份清单对同一批文件给出不同归属——至少 6 份 `AGENTS-*.md` 两边判得相反（`article` / `notebook` / `feishu` 被判 business，`openspec` / `deploy` / `priority` 被判 core 契约），而 `check_norms.py` 只做「§二 ↔ 目录」集合差，对此完全无感（当前 errors=0）。

同时，层模型与实际送达已经脱节：`business` / `defaults` 两层被复制进每个项目，但项目根 `AGENTS.md` 模板只指回 AndOps 仓，副本没有任何指针指向它；跨层引用也在这轮搬层中全面断裂（本次扫描 17 处悬空，如 `AGENTS-docs.md:5` 指 `./business/AGENTS-docs-style.md`）。定义不清的代价已经落在现场，不是潜在风险。

本轮与用户逐轮收敛出的目标模型是四层：**core = AndOps 核心原则能力 / flow = AndOps 内置流程（可调整与扩充）/ team = 团队约定（住在 AndOps 仓，单源指针分发）/ project = 项目特例（随项目走，AndOps 指向项目内目录）**。把它一次落成，并补上缺失的机械面（层归属、成员地图、命名类型），是本 change 的目的。

## What Changes

- **BREAKING**：层模型改为四层 `core` / `flow` / `team` / `project`；删除「默认值层」与「business」两个层名，`norms/business/` 与 `norms/defaults/` 并入 `norms/team/`。
- 合并两份归属清单：根 `AGENTS.md` §二 成为层归属与偏离权的唯一权威；契约 §一 的三类表降为指针，只保留分发语义与基址声明。
- 删除两条方向相反的 `>` 公式，改为**偏离权**语义：core 无偏离 / flow 可扩充与调整 / team 可整份改（团队）与声明特例（项目）/ project 即特例本身；同主题冲突按「配置错误」处理，不排序。
- **BREAKING**：team 层改**单源指针**送达（决策 A）：项目经 `{{ANDOPS_REPO}}/AGENTS.md` 读 team，不再复制进项目；`and init/update` 的规范复制链路、`--force-norms` 参数与 `.andops-norms.json` 基线退役。
- project 层随项目走：项目根 `AGENTS.md` 新增指向项目内 `norms/project/` 的指针；`and init` 脚手架该目录，`and update` 不写其中内容。
- 存量项目迁移：把已改的 `norms/business/` 与 `norms/defaults/` 副本迁入 `norms/project/`（保留内容、改标项目特例），未改副本删除；迁移在 `and update` 内一次性执行并留痕。
- 规范文件归位：`AGENTS-code.md`、`AGENTS-article.md`、`AGENTS-notebook.md`、`AGENTS-feishu.md` 从 `norms/core/` 移入 `norms/team/`；`code-*.md` 同批移入并统一命名；`AGENTS-feishu.md` 整份保留（不拆分、不进 core/flow）。
- 命名统一：norms 文件统一「目录编码层、名字编码主题与类型」，新增 `> 类型：` 元数据行（规范正文 / 契约 / 标准 / 取值），checker 改为按元数据选区；7 份游离契约名不改名、只补类型标记。
- 新增 `docs/reference/norm-map.md`（规范地图）：主题 × 权威文件 × 层 × 加载条件 × 消费方、契约族清单、缺口与规划、阅读路径；并新增三方对拍检查器（`norm-map` ↔ `§二` ↔ `norms/` 目录）。
- 修复既有缺陷：17 处跨层悬空引用、16 处旧层名（触发层 / 横切层 / 程序项目层 / 文档项目层）、2 份契约缺元数据、契约 §五 引用的不存在脚本 `check_business_norms.py`。
- docs 重写与微调：`reference/contracts/norm-ownership.md`、`technical/norm-ownership/README.md` 重写；`user-guide/project-owner.md`（新增「项目特例」一节）、`reference/objects.md` 实质改写；`architecture/system-model.md`、`architecture/compatibility.md`、`reference/contracts/README.md`、`architecture/technology.md` 微调；`docs/README.md` 三处登记。

## Capabilities

无。本仓 `openspec/` 只作变更工作台、不设 specs（`AGENTS.md` §六.9），`skip_specs: true` 已在 `.openspec.yaml` 声明。本 change 改的是规范层模型与分发/文档面，不新增能力行为。

## 触碰路径

```text
AGENTS.md
norms/core/
norms/flow/
norms/team/
norms/business/
norms/defaults/
cli/src/opencode.ts
cli/src/args.ts
cli/templates/
cli/README.md
skills/_shared/references/
skills/_shared/tests/
docs/reference/
docs/technical/norm-ownership/
docs/user-guide/
docs/architecture/
docs/README.md
```

## Impact

- **规范面**：`norms/` 全树重排（三目录 + 取值面）；根 `AGENTS.md` §2.1 / §2.2 重写；契约 §一 / §二 / §三 / §五 改写；四个 `AGENTS-*.md` 换层；17 处悬空引用与 16 处旧层名重写；约 30 份团队层文件合并进 `norms/team/`。
- **分发面**：`cli/templates/AGENTS.md.template` 新增 team 与 project 指针；`deployDefaultNorms` / `DEFAULT_NORM_SETS` / `--force-norms` / `.andops-norms.json` 退役；`and update` 新增存量迁移分支。
- **机械面**：`check_norms.py` 的层归属与选区口径改写；新增 `check_norm_map.py`。
- **文档面**：4 份重写 / 改写、5 处微调、1 份新增、`docs/README.md` 索引；21 份文档中「权威在快照」类指针按新基址修正。
- **兼容性**：层名、目录名、CLI 参数与副本机制均属破坏性变更，需在 `docs/architecture/compatibility.md` 记一条版本说明与迁移口径；目标项目升级 `and update` 时执行一次性迁移。
