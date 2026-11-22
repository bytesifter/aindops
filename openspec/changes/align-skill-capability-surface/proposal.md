# Proposal

## Why

skill 产物（`SKILL.md` 与 `_shared/references/`）的**文本层口径**当前有多处与实际不符或自相矛盾：文档声明的 skill 计数与目录数不一致、入参契约同一句内给出两套互斥的路径基准、入参表形态规则正文落在 skill 参考文件而非规范面，且两条 `[必须]` 声明（表上方说明行、入参表结构化）各自只有一半有机械断言。这些问题不改变运行行为，但让「skill 该怎么写」无法被作者与校验器一致执行，是本轮 skill 能力面收口的第 1 层（文本层）。

## What Changes

- **计数与示例校正**（F-106）：`docs/reference/mode-matrix.md` 导语的 skill 计数由 17 校正为 28；`norms/AGENTS-skill.md` 命名示例的动作段由 `manage` 校正为 `provision`；`skills/_shared/tests/check_norms.py` 增「文档声明的 skill 计数 = 实际目录数」断言，防止同类残留再犯。
- **入参路径基准统一**（F-124）：`skills/_shared/references/skill-input-contract.md` 的引擎绑定写法改为单一基准——一律 `skills/...` 全路径，删除与实际守卫（`ROOT / 首 token`）相反的 `../` 示例。
- **入参表形态规则上移**（F-126）：六列清单、列取值闭集、两种引擎绑定形态与「参数解析段」判据的**规则正文**从 `skill-input-contract.md` 移入 `norms/AGENTS-skill.md` §三并本地完整表述；该契约文件降为操作面，只留原因、示例、迁移维护与 F-118 口径。
- **表上方说明行加断言**（F-127）：`skills/_shared/tests/check_skill_contracts.py` 增 `I6d`——「入参」章第一张表上方最近非空行必须含「加载面零参数」说明行，缺失即红；同步契约文件的守护清单。
- **复述降指针**（F-122）：`skills/and-article-validate/SKILL.md` 删除复述 `norms/AGENTS-article.md` §3.5 的判定终审口径，改为单指针引用。
- **既有旧名收口**（F-106 扩展）：`docs/reference/skill-map.md` 的审计门行仍用退役术语「两件套」（`norms/retired-names.yaml:112` 已登记替代名），改为新名。该行是**既有检查器红**（master 上同红、台账未登记），但 5.1 的「三守卫全绿」被它阻塞，故随本 change 一并收口。
- **迭代层产物**：本轮改动随迭代目录 `dev-notes/feature/2026.11.22-align-skill-capability-surface/` 提交三件套（`requirements.md` / `design.md` / `test-plan.md`）与 `README.md` 页脚身份锚（`**批次**` = `2026.11.22-align-skill-capability-surface`；`**change 清单**` 含 `align-skill-capability-surface`）。该产物是准出（`and-feature-qualify`）三件套门禁的输入，属迭代层文档，不是本 change 的实现代码。

不改变任何 skill 的运行行为、入参语义、门禁判据与产物形状；`and-*` 目录集与 mode 表不变。

## Capabilities

### New Capabilities

无。

### Modified Capabilities

无——本 change 只改「作者怎么写 skill 产物」的规则面与守卫，不改变系统对外行为要求。`openspec/config.yaml` 已声明本仓不设 specs（`AGENTS.md` §六.9），本 change 的 `.openspec.yaml` 置 `skip_specs: true`。

## Impact

| 面 | 文件 | 变化 |
|---|---|---|
| 规范 | `norms/AGENTS-skill.md` | §三 入参表规则正文本地完整化；§二 命名示例校正；结尾版本刷新 |
| 契约 | `skills/_shared/references/skill-input-contract.md` | §二–§三 规则正文上移、路径基准统一、守护清单补 I6d |
| 守卫 | `skills/_shared/tests/check_skill_contracts.py` | 新增 I6d |
| 守卫 | `skills/_shared/tests/check_norms.py` | 新增 skill 计数一致断言 |
| 文档 | `docs/reference/mode-matrix.md` | 导语计数 17 → 28 |
| 文档 | `docs/reference/skill-map.md` | §6 审计门行旧名「两件套」改新名（既有检查器红） |
| skill | `skills/and-article-validate/SKILL.md` | 复述句降为指针 |
| 迭代层 | `dev-notes/feature/2026.11.22-align-skill-capability-surface/` | 三件套 + `README.md` 页脚身份锚（批次 + change 清单） |

- 运行时零影响：无脚本行为变更，无 `deploy/` 与门禁引擎改动。
- 分发面：改后需经 `and update` 再生副本，副本一致性由 `check_skill_copy_sync.py` 复核。
- 与门禁/证据层（`worktree_merge_check.py`、`verify-standards.md`、`ledger.py`）文件面无交叉，可并行推进。
