# AGENTS-feishu.md 飞书集成项目级规则

> 归属：**团队层**（团队约定，团队可整份改，项目可声明特例）；加载条件：遇到飞书链接（见 `../AGENTS.md` §二）。
> 类型：**规范正文**

## 一、路由规则

**重要**：遇到飞书/Lark/豆包文档链接时，[禁止] 使用 `webfetch` 工具，[必须] 使用 `bash` 工具调用 `lark-cli` 命令。

路由依据是 URL 路径模式和 token，不是域名。doubao.com 的资源类型与 feishu.cn 一致，按相同规则处理。

## 二、安全规则

- [必须] 写入操作前确认用户意图：不得在用户未明确同意的情况下修改或删除飞书文档内容
- [必须] 高风险操作先预览：删除、覆盖等操作先用 `--dry-run` 预览效果
- [必须] 遇到 `exit 10` 确认门禁：`lark-cli` 对高风险操作有强制确认，遇到 `exit code 10` 时向用户确认后再追加 `--yes` 重试，绝不自带 `--yes`
- [禁止] 输出密钥：appSecret、accessToken 等不出现在终端输出中

## 三、工具用法

飞书工具用法以 `lark-cli` 自带帮助为准；本仓库不固化具体子命令（子命令随工具版本变化）：

```bash
lark-cli --help                 # 查看可用服务与命令
lark-cli skills list            # 查看自带 skill（若该子命令存在）
```

> 以上命令为 Unix shell（bash）示例；Windows PowerShell 环境需使用等价命令。

> 具体子命令与参数以 `lark-cli <service> --help` / `lark-cli skills list` 的运行时输出为准。

**最后更新**：2026-09-12
**版本**：2.1
**相关文件**：`../AGENTS.md`（主索引 / 路由表）、`../../docs/reference/norm-map.md`（规范地图）
