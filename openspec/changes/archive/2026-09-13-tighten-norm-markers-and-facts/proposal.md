## Why

`audit-norms` 八维度审计外加工作区复核，暴露出一批**规范内容 / 校验脚本**层面的残留，需要一次收敛：

- 模态标记为四档，但 `[参考]` 语义漂移——在 `AGENTS-article` 被当作「豁免」、在 `AGENTS-docs` 当作「可选」，且 `AGENTS.md` §六.3 只列词、未定义各档含义。
- 加粗从句（如 `**禁止使用 Maven**`）仍以加粗承担模态，与「模态统一用方括号」不一致。
- 文章事实纪律存在「常识豁免」**静默分支**，与「未验证」形成两个跨节逃逸口。
- `AGENTS-code.md` 声称「源文件命名 kebab-case（跨语言统一）」，但 Java / Go / Python / Vue 四个语言规范均为其他命名，规则自相矛盾。
- 在飞重构引入回归：中文空格批量规范化误伤 `AGENTS-language` §8 反例（正反例逐字节相同）；`AGENTS-openspec` skill 表出现不存在的 `openspec-update-change`；`AGENTS.md` §六.9 示例 `audit-*` 与实际 spec 命名 `*-audit` 不符。
- 既有欠账：`SHALL` 残留、shell 示例未标平台、重复 bullet 等。

## What Changes

- **模态标记降为三档**：`AGENTS.md` §六.3 由 `[必须]/[禁止]/[推荐]/[参考]` 收敛为 `[必须]/[禁止]/[推荐]`，退休 `[参考]`；`AGENTS-article:117`、`AGENTS-docs:66` 两处 `[参考]` 归并或去标记。
- **严口径（加粗不得承担模态）**：§六.3 明确「加粗不得用于表达模态；模态一律用方括号标记」，并放行 `**[必须] 整句**`（模态由方括号承担）。各规范中 `**禁止使用 X**`、`**所有 X 必须遵守**` 等加粗模态改为 `[禁止]` / `[必须]` 或去粗。
- **事实纪律收敛为单条主规则**：删除 `AGENTS-article` §3.4「公认常识豁免」静默分支；将 ① 改述为「可核实（来源可指认，不必逐条引注）」；合并 §3.8 两条「未验证」表述；同步 §4.2 检查清单。结果仅保留可见的「未验证」显式分支。
- **`AGENTS-code.md` 主题边界修正**：删除「源文件命名 kebab-case（跨语言统一）」「目录命名 kebab-case」（与语言规范冲突），保留「命名有意义 / 禁止无意义缩写」，加指针「文件 / 目录命名风格见各语言规范」。
- **修复在飞重构回归**：`AGENTS-openspec` skill 表恢复为真实 8 项；`AGENTS.md` §六.9 示例 `audit-*` 改为 `*-audit`；`AGENTS-language` §8.1 / §8.2 的 `❌` 反例还原为无空格形态。
- **既有欠账**：`SHALL` 改 `[必须]`（`AGENTS-article:25`、`AGENTS-docs:30/45`）；`AGENTS-notebook` §四 层成员括注改纯指针；`AGENTS-project` §5.2 两条近似重复 bullet 合并；`AGENTS-ts` 等 shell / heredoc 示例补「Unix shell（bash）」平台注。
- **校验脚本**：`.githooks/check-spec-consistency.sh` 的「禁止加粗模态」正则由精确 `\*\*(必须|禁止|推荐|参考)\*\*` 升为「加粗片段含模态词且不以 `[标记]` 开头」并去掉「参考」；新增 `SHALL/MUST` 检查（排除 `AGENTS-language` §7.1 翻译对照表）。

## Capabilities

（无——纯规范内容与校验脚本调整，行为契约不变；按 `AGENTS.md` §六.9「规范内容变更走 `skip_specs`」，本变更 `.openspec.yaml` 设 `skip_specs: true`）

## Impact

- 规范文件：`AGENTS.md`、`AGENTS-article.md`、`AGENTS-docs.md`、`AGENTS-code.md`、`AGENTS-openspec.md`、`AGENTS-language.md`、`AGENTS-notebook.md`、`AGENTS-project.md`、`AGENTS-java.md`、`AGENTS-java-spring-cloud.md`、`AGENTS-go.md`、`AGENTS-python.md`、`AGENTS-ts.md`、`AGENTS-ts-vue.md`、`AGENTS-comments.md`、`AGENTS-feishu.md`
- 校验脚本：`.githooks/check-spec-consistency.sh`
- 不修改主 spec（`skip_specs`）；不修改任何代码
- 不触及审计判定口径（审计环口径另见 `refine-norm-audit-crossref`）
