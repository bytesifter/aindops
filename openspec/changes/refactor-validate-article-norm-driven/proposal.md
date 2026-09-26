## Why

`validate-article` 把文章规范正文复述进 skill（`references/article-types.md`、`references/red-lines.md`、`SKILL.md` 的 L2/L3 规则表），并与规范文件硬耦合（`lint.py` 引 `AGENTS-docs.md §1.4`、`SKILL.md`/`lint.py` 引 change 内部编号 D8）。其后果是规范演进后 skill 静默漂移：`AGENTS-article.md` 已升到 v4.0（新增事实纪律出处闸门、空靶禁令、meta 叙述禁令、内容质量、红线、事实核查纪律），skill 却仍只查旧的四维与自造隐喻，导致「规范要求了但 skill 不查」。skill 不应复述规范，应经项目根 `AGENTS.md` 定位规范体系、运行时抽取规则、再据以校验。

## What Changes

- **BREAKING**：`validate-article` 改为**规范驱动**——先读项目根 `AGENTS.md` 定位规范体系并确定适用规范集，再运行时从规范文本抽取文章规则（每条引「规范依据（文件+节）」），不再在 skill 内嵌规范正文或规则清单。
- **规则集 + 固定解释器**：由 LLM 抽取出「规则集（数据）」；新增固定解释器 `engine.py` 执行其中的机械规则。`lint.py` 的硬编码规则与全部外部引用（`AGENTS-docs.md §1.4`、D8）随之移除。
- **规则编译缓存**：规则集按「适用规范内容哈希 + 抽取器版本 + 指令集版本」缓存；规范未变则跳过抽取（零 LLM 抽取开销），规范一变自动重编译。缓存目录置于 skill 目录之外（避免被 `sync.sh` 的 `rsync --delete` 清除）。
- **回落策略**：现有解释器原语无法表达的规范规则，回落为 `llm_judge`，并在报告记录**覆盖缺口**，提示补原语，不静默丢弃。
- **参考文件收敛**：删除 `references/article-types.md`（与 `AGENTS-article` 类型骨架重复）；`references/red-lines.md` 瘦身为「红线 → hard-fail 映射机制」，红线清单改为抽取；`references/scoring-rubric.md` 保留（评分透镜属 skill 固有，不属规范）。
- **修复模式语义保留**：`--fix` 仅执行规则集中标记为安全可修的动作。
- **规范平面清理**：删除 `AGENTS-article.md §一` 中规定 skill 实现方式的「不改变校验 skill 的自包含性」表述，使层模型只描述「规范 / 规划 / 校验」职责与遵循关系，不规定 skill 内部实现。

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

- `validate-article`: 判定标准从「skill 内嵌规范正文 + 自包含」改为「经项目根 `AGENTS.md` 定位规范、运行时抽取规则集（可缓存）后据以校验」；评分权重与 S/A/B/C 分级仍属校验器自身的评分透镜，不写入规范。

## Impact

- 修改：`skills/validate-article/SKILL.md`（Step 0 规范定位 + 抽取、L1/L2/L3 改为对照规则集、输出语言改为抽取）
- 新增：`skills/validate-article/engine.py`（固定解释器，不含规范内容）
- 删除：`skills/validate-article/lint.py`（规则内容移入抽取产物，机械能力移入 `engine.py`）
- 删除：`skills/validate-article/references/article-types.md`
- 修改：`skills/validate-article/references/red-lines.md`（瘦身为映射机制）
- 修改：`skills/validate-article/sync.sh`（缓存目录约定）
- 修改（平面 A 清理）：`AGENTS-article.md §一`
- 修改主 spec：`openspec/specs/validate-article/spec.md`（delta）
- 不修改其他 skill；不修改 `openspec/specs` 其他能力
