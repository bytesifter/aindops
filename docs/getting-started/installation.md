# 安装

本页给出把 AINDops 装到本机并准备接入目标项目的最小主线。命令的完整参数表、安全边界与登记表机制以 [`cli/README.md`](../../cli/README.md) 为唯一详尽权威，本页不复述。

## 前置条件

- 本机可运行 `npm`（Node.js 环境）
- 可访问 AINDops 仓库（团队 git 远端或本地 checkout）

## 安装 CLI

```bash
# 1. 获取 AINDops 仓库（已有 checkout 可跳过）
git clone <团队 AINDops 仓库地址> <AINDops 仓库路径>

# 2. 开发模式安装（本地源码，全局可用 and 命令）
cd <AINDops 仓库路径>/cli
npm link

# 3. 验证
aind --version
```

发布后的替代安装方式（npm registry / 本地 tarball）见 [`cli/README.md`](../../cli/README.md)「安装」节。

## 下一步

- 把 AINDops 部署到目标项目并开始使用：见[快速开始](quick-start.md)。
- `aind` 命令全表（`init` / `update` / `list` / `forget`）与通用参数：见 [`cli/README.md`](../../cli/README.md)「命令表」节。

## 旧装配面升级（andops → AINDops）

已装旧版的项目：先安装新 CLI（得到 `aind`），再执行 `aind upgrade --all --dry-run` 预览、`aind upgrade --all --yes` 迁移——声明 `andops.yaml`、清单 `.andops-manifest.json`、技能 `and-*`、命令 `and-*.md`、退役台账 `.andops-norms.json`、主目录 `~/.andops` 一次收口；旧面备份到 `~/.aindops/backup/`，迁移后删除（备份保留）。`aind update` 仍保一版声明 / 环境变量 / 主目录读兼容。保留面：命令 `aind`、`aind-*` 前缀、协议 token `<!-- andops:pointer -->` / `<!-- andops:snapshot`、目标机机制品。自查清单见[项目接入指南](../user-guide/project-owner.md) §6。

**最后更新**：2026-12-10
**版本**：1.3.0
