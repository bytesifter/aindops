# AGENTS-feishu.md 飞书集成规范

## 一、核心原则

**CRITICAL: 遇到飞书/Lark/豆包文档链接时，禁止使用 `webfetch` 工具。必须使用 `bash` 工具调用 `lark-cli` 命令。**

系统已安装 `@larksuite/cli@1.0.51`，已配置用户认证（user: 用户252799）。所有命令默认使用 `--as user` 身份。

## 二、URL 路由表

根据链接域名和路径前缀，路由到对应的 `lark-cli` 子命令：

| URL 模式 | 资源类型 | 对应命令 |
|---------|---------|---------|
| `*.feishu.cn/docx/*` | 飞书文档 | `lark-cli docs` |
| `doubao.com/docx/*` | 豆包文档 | 同上 |
| `*.feishu.cn/sheets/*` | 电子表格 | `lark-cli sheets` |
| `doubao.com/sheets/*` | 豆包表格 | 同上 |
| `*.feishu.cn/base/*` | 多维表格 | `lark-cli base` |
| `doubao.com/base/*` | 豆包多维表格 | 同上 |
| `*.feishu.cn/wiki/*` | 知识库 | `lark-cli wiki` 或 `lark-cli docs` |
| `doubao.com/wiki/*` | 豆包知识库 | 同上 |
| `*.feishu.cn/drive/*` | 云空间 | `lark-cli drive` |
| `doubao.com/drive/*` | 豆包云空间 | 同上 |

> 路由依据是 URL 路径模式和 token，不是域名。doubao.com 的资源类型与 feishu.cn 一致，按相同规则处理。

## 三、核心命令速查

### 3.1 读取文档

```bash
lark-cli docs +fetch --api-version v2 --doc "<文档URL或token>" --as user
```

### 3.2 写入文档

```bash
# 追加内容
lark-cli docs +update --api-version v2 --doc "<URL>" --command append --content "<内容>" --as user

# 创建新文档
lark-cli docs +create --api-version v2 --content "<内容>" --as user
```

### 3.3 读取表格

```bash
lark-cli sheets +get --spreadsheet "<URL或token>" --as user
```

### 3.4 读取多维表格

```bash
lark-cli base +get --app-token "<URL或token>" --as user
```

### 3.5 知识库操作

```bash
# 读取知识库节点
lark-cli wiki +get-node --token "<URL或token>" --as user

# 或作为文档读取
lark-cli docs +fetch --api-version v2 --doc "<URL>" --as user
```

### 3.6 云空间操作

```bash
lark-cli drive +get --token "<URL或token>" --as user
```

> 遇到以上未覆盖的命令时，先用 `lark-cli <service> --help` 查看可用子命令，再用 `lark-cli <service> +<cmd> --help` 查看具体参数。

## 四、认证与身份

- 当前已配置认证：appId `cli_aabbcd2f7af8dbde`，user `用户252799`
- 默认使用 `--as user` 身份操作
- 遇到权限不足时，引导用户执行：

```bash
lark-cli auth login --scope "<missing_scope>" --no-wait --json
```

然后展示授权链接和二维码，等用户完成授权后执行：

```bash
lark-cli auth login --device-code <device_code>
```

## 五、安全规则

- **写入操作前必须确认用户意图**：不得在用户未明确同意的情况下修改或删除飞书文档内容
- **高风险操作先预览**：删除、覆盖等操作先用 `--dry-run` 预览效果
- **遇到 `exit 10` 确认门禁**：`lark-cli` 对高风险操作有强制确认，遇到 `exit code 10` 时向用户确认后再追加 `--yes` 重试，绝不自带 `--yes`
- **禁止输出密钥**：appSecret、accessToken 等不出现在终端输出中

**最后更新**：2026-06-19
**版本**：1.0
**依赖**：`@larksuite/cli@1.0.51`
**参考**：`lark-cli skills read lark-doc`、`lark-cli skills read lark-shared`