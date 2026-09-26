## Context

见 proposal.md - Why。补充当前状态与技术约束：

- 现有规范在 AGENTS-openspec.md §二 与 AGENTS-project.md §6.2 将 `openspec/project.md` 作为目录结构权威源，且一致性检查仅在归档前触发。
- openspec v1.7 的 `legacy-cleanup.js` 明确将 `openspec/project.md` 标记为遗留文件，提示迁移至 `openspec/config.yaml` 的 `context` 字段后删除，并称 context「在每次 openspec 请求时注入，比旧 project.md 方式更可靠」。
- openspec 原生 spec-driven 模式的 artifact 仅为 proposal / specs / design / tasks，`project.md` 不在其列；`config.yaml` 的 `context` 通过 `instructions.js` 的 `<project_context>` 块在 propose 与 apply 阶段注入 AI 上下文。
- openspec SKILL.md 明确：`context` / `rules` / `operations.guidance` 均为「prompt-level behavior contracts, NOT enforceable checks」，guidance「never block」。

## Goals / Non-Goals

**Goals:**

- 将目录结构权威源从遗留 project.md 迁至 config.yaml `context`，顺应 openspec 方向。
- 使放置规则在写代码时（apply）即可见，而非等到归档才暴露。
- 在 propose（存在性）与 archive（一致性）设阻断门禁，作为 AI 自检层面的兜底。
- 守住公共仓库边界：myagents.md 只放要求 + 模板，不出现具体目录结构。

**Non-Goals:**

- 不引入对**下游项目文件放置**的机器级强制（pre-commit / CI / opencode 插件作用于业务项目）。门禁仍由 AI 执行，天花板是 AI 自觉；真强制属后续工具层工作。
- 不定义每个项目的具体目录结构（那是 per-project 的 config.yaml 实例内容）。
- 不改造 openspec 工具本身。

**在范围内（区分于上方 Non-Goal）**：允许对**规范仓库自身**的自一致性校验脚本（如扫描 `AGENTS-*.md` 确认不再以 `openspec/project.md` 为权威源、config.yaml 模板存在）。这是守护本变更自身正确性的回归守卫，不作用于下游项目放置，不属上述 Non-Goal。

## Decisions

### 决策 1：权威源 = config.yaml `context`，弃用 project.md

**选择**：目录结构权威源定为 `openspec/config.yaml` 的 `context` 字段。

**理由**：

- project.md 是 openspec 主动淘汰的遗留文件，继续锚定它等于逆 openspec 方向。
- `context` 在 propose 与 apply 阶段均自动注入（`<project_context>` 块），写代码时 AI 即可见结构，天然解决「写时无约束」。
- 合并到单一文件（config.yaml），避免 project.md + config.yaml 双文件割裂。

**备选（否决）**：保留 project.md 作为结构、config.yaml 作行为。否决原因：openspec 明确要求迁移并删除 project.md，双文件方案逆其方向且割裂。

### 决策 2：放置可见性走 openspec 原生注入，不走 §二 行为钩子

**选择**：不在 AGENTS-openspec.md §二 新增「apply 阶段读 project.md 定位」行为钩子；放置可见性依赖 `context` 的原生自动注入。

**理由**：

- §二 钩子是纯文本指令，AI 需另外读取并记得遵守；`context` 由 openspec 在 apply step6（创建文件时）自动注入，时机更准、更可靠。
- 在 §二 重复 placement 行为等于与 openspec 原生注入机制平行重造，属冗余。

**备选（否决）**：在 §二 apply 阶段加「新建文件前读 project.md」钩子。否决原因：①依赖已被弃用的 project.md；②与 config.yaml 原生注入重叠且更弱。

### 决策 3：阻断门禁留在 §二 / §6.2，建议性规则归 config.yaml

**选择**：

- 阻断性检查（propose 存在性、archive 一致性）保留在 AGENTS-openspec.md §二 与 AGENTS-project.md §6.2，由 AI 执行阻断。
- 建议性放置强化（可选）归入 config.yaml `operations.apply.guidance`。

**理由**：

- openspec SKILL.md 明确 `operations.guidance`「never block」「not enforceable」，无法承载阻断语义。
- 阻断只能由 §二（AI 执行）或真实工具承载；在文本规范层，§二 是阻断的唯一归属。

**备选（否决）**：把 archive 一致性门禁也写进 config.yaml `operations.archive.guidance`。否决原因：guidance 不可阻断，会失去归档兜底。

### 决策 4：公共仓库只放要求 + 模板，不放实例

**选择**：myagents.md 提供 config.yaml 模板（`context` 占位符 + 可选 `guidance`），不含任何具体目录名 / 技术栈；不提供 project.md 模板。

**理由**：

- 具体目录结构是 per-project 实例内容，不属于公共规范。
- 模板化一个被 openspec 弃用的文件（project.md）会误导新项目继续采用遗留方案。

## Risks / Trade-offs

- **[AI 自检非机器强制]** 门禁由 AI 执行，可被跳过 / 遗忘。-> 缓解：propose 与 archive 双门禁提供首尾兜底；context 原生注入使规则在写时即可见，降低跳过概率。真机器强制留待工具层。
- **[context 仍为 prompt-level，非 enforceable]** context 比 guidance 强（apply skill 称其为「required prompt-level input」），但仍非机器校验。-> 缓解：归档一致性门禁（决策 3）作为最终兜底，不一致即阻止归档。
- **[迁移成本]** 已有 project.md 的项目需手工迁移。-> 见 Migration Plan。
- **[context 膨胀]** 目录结构描述过长会稀释 context 信号。-> 缓解：模板约束 context 只含结构 + 放置规则，不堆背景。

## Migration Plan

1. 修改 AGENTS-openspec.md §二：archive 检查对象 `openspec/project.md` -> `openspec/config.yaml` 的 `context`；新增 propose 存在性门禁行；新增 config.yaml 模板节。
2. 修改 AGENTS-project.md §6.2：归档一致性行同步改对象；删除任何 project.md 引用。
3. 删除规范中所有 project.md 模板 / 引用。
4. 新增迁移说明：已有 project.md 的项目，将有用内容迁至 config.yaml `context` 后删除该文件。
5. 回滚策略：若新门禁造成 propose / archive 误阻断，临时放宽为警告；规范文件可 git revert。

## Open Questions

无。所有影响 specs / 方案 / 任务拆解的决策已在上方敲定。
