# AGENTS-feishu.md 飞书集成项目级规则

## 一、路由规则

**CRITICAL: 遇到飞书/Lark/豆包文档链接时，禁止使用 `webfetch` 工具。必须使用 `bash` 工具调用 `lark-cli` 命令。**

路由依据是 URL 路径模式和 token，不是域名。doubao.com 的资源类型与 feishu.cn 一致，按相同规则处理。

## 二、安全规则

- **写入操作前必须确认用户意图**：不得在用户未明确同意的情况下修改或删除飞书文档内容
- **高风险操作先预览**：删除、覆盖等操作先用 `--dry-run` 预览效果
- **遇到 `exit 10` 确认门禁**：`lark-cli` 对高风险操作有强制确认，遇到 `exit code 10` 时向用户确认后再追加 `--yes` 重试，绝不自带 `--yes`
- **禁止输出密钥**：appSecret、accessToken 等不出现在终端输出中

## 三、工具用法

飞书工具详细用法见 lark-cli 自带 skills：

```bash
# 查看所有可用 skill
lark-cli skills list

# 读取具体 skill 文档
lark-cli skills read <skill-name>
```

常用 skill：

| Skill | 用途 |
|-------|------|
| lark-doc | 飞书云文档（Docx / Wiki 文档）读取和编辑 |
| lark-sheets | 飞书电子表格创建和操作 |
| lark-base | 飞书多维表格（Base）操作 |
| lark-wiki | 飞书知识库管理 |
| lark-drive | 飞书云空间（云盘/云存储）管理 |
| lark-shared | 认证、权限处理、全局参数（所有操作通用） |

> 遇到以上未覆盖的命令时，先用 `lark-cli <service> --help` 查看可用子命令，再用 `lark-cli <service> +<cmd> --help` 查看具体参数。

**最后更新**：2026-07-18
**版本**：2.0
**相关文件**：./AGENTS.md（主索引，工具层）
