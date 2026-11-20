# 安装

本页给出把 AndOps 装到本机并准备接入目标项目的最小主线。命令的完整参数表、安全边界与登记表机制以 [`cli/README.md`](../../cli/README.md) 为唯一详尽权威，本页不复述。

## 前置条件

- 本机可运行 `npm`（Node.js 环境）
- 可访问 AndOps 仓库（团队 git 远端或本地 checkout）

## 安装 CLI

```bash
# 1. 获取 AndOps 仓库（已有 checkout 可跳过）
git clone <团队 AndOps 仓库地址> D:/code/andops

# 2. 开发模式安装（本地源码，全局可用 and 命令）
cd D:/code/andops/cli
npm link

# 3. 验证
and --version
```

发布后的替代安装方式（npm registry / 本地 tarball）见 [`cli/README.md`](../../cli/README.md)「安装」节。

## 下一步

- 把 AndOps 部署到目标项目并开始使用：见[快速开始](quick-start.md)。
- `and` 命令全表（`init` / `update` / `list` / `forget`）与通用参数：见 [`cli/README.md`](../../cli/README.md)「命令表」节。

**最后更新**：2026-11-20
**版本**：1.0.0
