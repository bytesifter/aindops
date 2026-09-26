## Why

B1 已把模态标准定为方括号四档（`norm-layer-model`「模态标记统一」）：使用 `[必须]`/`[禁止]`/`[推荐]`/`[参考]`，SHALL NOT 使用加粗「必须」「禁止」等混用标记。但该要求**尚未执行**：

- `AGENTS-go.md`(13)、`AGENTS-java-spring-cloud.md`(33)、`AGENTS-java.md`(14)、`AGENTS-ts.md`(12)、`AGENTS-ts-vue.md`(20)、`AGENTS-python.md`(16)、`AGENTS-project.md`(10)、`AGENTS-notebook.md`(4)、`AGENTS-openspec.md`(3) 仍用加粗模态词，合计约 125 处。
- 中文与英文 / 数字之间的半角空格不统一（`AGENTS-language.md §八` 已有排版要求）。

需一次全量统一，并加机器检查防回退。

## What Changes

- 所有加粗模态词 `**必须**`/`**禁止**`/`**推荐**`/`**参考**` → 方括号 `[必须]`/`[禁止]`/`[推荐]`/`[参考]`；**非模态加粗强调**（如 `**重点**`）保持不变。
- 中文与英文 / 数字之间补半角空格（**不触碰代码块**）。
- `check-spec-consistency.sh` 增加「禁止加粗模态」检查。

## Capabilities

（无——纯合规 / 样式统一，既有 `norm-layer-model` 要求已覆盖，无 spec 行为变化）

## Impact

- 修改规范文件：`AGENTS-go.md`、`AGENTS-java.md`、`AGENTS-java-spring-cloud.md`、`AGENTS-ts.md`、`AGENTS-ts-vue.md`、`AGENTS-python.md`、`AGENTS-project.md`、`AGENTS-notebook.md`、`AGENTS-openspec.md`（及 `AGENTS-article.md`/`AGENTS-docs.md` 各残留 1 处）
- 修改仓库校验：`.githooks/check-spec-consistency.sh`
- 不修改主 spec（既有「模态标记统一」要求已覆盖）
- 不修改任何代码
