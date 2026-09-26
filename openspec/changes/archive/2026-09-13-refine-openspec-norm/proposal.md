## Why

审计残留复核暴露 `AGENTS-openspec.md` 两处与元规则相悖的「越位」，外加两处平台注缺失：

- **§一** 先复述 `AGENTS-project.md` §6.1 的 tasks.md 规则、再说「本节不复述」——违反 §六.7「其他文件不得复述该规则正文，只可指针引用」。
- **§四** 硬编码 8 个 skill 名与固定 CLI 命令；skill 是随工具版本变化的事实，本仓库已因此出现过「表里列出不存在的 `openspec-update-change`」。同仓库 `AGENTS-feishu.md` §三 已确立正确先例：**「以自带帮助为准，本仓库不固化具体子命令」**。
- **R4**：`AGENTS-feishu.md` §三 与 `AGENTS-project.md` §4.4 的 shell 示例缺平台注（§六.6「环境相关示例标平台」）。

## What Changes

- **R2：`AGENTS-openspec` §一 指针化**——删除对 §6.1 规则的重述，只保留指向 `./AGENTS-project.md` §6.1 的指针。
- **§四 去固化**：删除 skill 名表与固定 CLI 命令枚举，改为「openspec 工具用法与 skill 清单以 openspec 自带 skills 与 `openspec --help` 为准；本仓库不固化（随工具版本变化）」，与 `AGENTS-feishu` §三 一致。
- **R4 就地补注**：为 `AGENTS-feishu.md` §三 与 `AGENTS-project.md` §4.4 的 ```bash 块各补一句平台注（与既有 7 处同样板）。按「平台默认」不引入新概念——每条示例就地标注（§六.6 字面）。

## Capabilities

（无——纯规范内容与写作约定，行为契约不变；按 `AGENTS.md` §六.9 本变更 `.openspec.yaml` 设 `skip_specs: true`）

## Impact

- 规范文件：`AGENTS-openspec.md`、`AGENTS-feishu.md`、`AGENTS-project.md`
- 不改 spec、不改审计 skill、不改校验脚本、不改代码
- 与 `reanchor-norm-audit-crossref`（spec/skill）无文件重叠，可并行
