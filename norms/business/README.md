# 业务规范层（business）

- 定位：**业务项目可调整**的约定规范层；core 契约在 `../AGENTS-*.md`，声明值在 `openspec/config.yaml` / `<宿主>/andops.yaml`。
- 归属：业务项目；`and init` 从 `cli/templates/norms/business/` 复制；`and update` 未改刷新、已改 blocked、`--force-norms` 显式覆盖。
- 优先级：core 契约 > business 约定 > default / 声明值。
- 文件头 [必须] 带 `<!-- andops:business-norm -->`。

## 成员

| 文件 | 主题 |
|---|---|
| `AGENTS-test-conventions.md` | 测试框架 / 命名 / 覆盖率 / 栈专项 |
| `AGENTS-docs-style.md` | README / 文档风格 |
| `AGENTS-writing-style.md` | 文风（语言政策仍归 core） |

**最后更新**：2026-11-13
**版本**：2.0
