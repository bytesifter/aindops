# Proposal

## Why

仓库没有行尾策略的声明面：`core.autocrlf=true`、`core.eol` 未设、`.gitattributes` **从未存在**（`git log -- .gitattributes` 零提交）。于是「什么进索引、检出成什么」全靠每台机器的本地 git 配置与所用工具的习惯。

2026-11-29 本树实测现状：

- 索引面全 `i/lf`；工作区 `w/crlf`（Windows 检出），`attr/` 为空（无属性声明）。
- 台账 F-26 原记「12 个 `.dsh/skills` 文件 `git status` 为 M，而 `git diff --ignore-cr-at-eol` 为空」——本轮**未复现**（`git ls-files --eol` 命中 `i/crlf` = 0，工作树干净），当时那批索引内含 CRLF 的文件已在后续提交中被重写归一。

所以本条不再是「现状已脏」，而是「**无策略 + 无声明面**」：

- 任何成员配 `core.autocrlf=false`（Linux / macOS 默认）、或用 `Set-Content` / 编辑器以 CRLF 直写入库，都能把 CRLF 带进索引——没有任何声明可以反驳，也没有任何守卫能发现。
- 本仓今天已经踩到边：本轮派发报告提交时 git 直接告警 `LF will be replaced by CRLF`，说明工作区与索引的行尾去向只由本地配置决定，不由仓库决定。
- 跨平台协作与下游 clone 的 diff 噪音、`git blame` 断行、脚本 shebang 兼容问题都由此而来。

## What Changes

- **新增 `.gitattributes`（仓库根）**：`* text=auto eol=lf` 声明「文本一律 LF 入库、检出亦为 LF」；二进制后缀（`*.png` / `*.jpg` / `*.zip` / `*.gz` / `*.pdf` 等）显式 `binary` 退出归一；每条带一行理由注释（该文件即策略的声明面，自解释，不再另写文档）。
- **一轮归一**：`git add --renormalize .` 把索引面按新属性重算一次；预期零差异（索引已是 LF），若有差异则逐条核对是否为纯行尾差。
- **验收口径**：`git ls-files --eol` 无 `i/crlf`；文本文件 `w/lf`；`git status --porcelain` 为空；`git diff --ignore-cr-at-eol --stat` 为空（证明归一未改内容）。
- [禁止] 重写历史（不 `filter-branch`、不 `rebase -i` 改行尾）——只对新属性作用下的索引与工作区生效。
- [禁止] 顺手改 `.gitignore`（两回事）。

## Capabilities

### New Capabilities

（无——本项目不设 specs，见根 `AGENTS.md` §六.9；`.openspec.yaml` 声明 `skip_specs: true`）

### Modified Capabilities

（无）

## Impact

- `.gitattributes`（新增，仓库根）
- 索引面（一次 `--renormalize` 复核，预期零变更）
- 台账承接：F-26

## 上游引用

- 仓库工程约定的归属与放置规则：`openspec/config.yaml` 的 `context`（根目录只留 `AGENTS.md` 路由表与工程配置文件；本文件属工程配置）
- 变更-文档映射（本类无 docs 任务）：`norms/core/AGENTS-docs.md` §三
- 台账：F-26（12 件 `.dsh/skills` 假脏症状；本轮未复现，见 Why）

## 触碰路径

```text
.gitattributes
```
