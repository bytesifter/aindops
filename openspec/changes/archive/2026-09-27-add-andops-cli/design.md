# Design

## Context

本 change 为团队规范中心（规划更名 AndOps——AI Native for DevOps）新增自举安装器 CLI。动机见 proposal.md - Why。约束：Node/TS + npm 分发（参考 openspec 的 init/update 模式）；仅支持 opencode 目标、预留多 agent 扩展；解决 V2 skill slash 触发未实现（官方 issue #51427 not_planned）的 `/and-<skill>` 触发问题。

## Goals / Non-Goals

**Goals:**
- 独立 CLI 包 `@andops/cli`，提供 `and install` / `and update`
- 一条命令完成：AGENTS.md 拷贝、command 部署、skills 数组配置
- 幂等、可重复、团队各机器可一键安装

**Non-Goals:**
- 本 change 不改 skill 本体（`skills/` 命名 `and-xxx` 重命名属后续 change）
- 本 change 不做仓库改名（AndOps 品牌落地属独立 change）
- 不支持 opencode 以外的 agent（仅预留接口）
- 不实现 skill 生命周期（skill 内容仍由仓库 git 管理）

## Decisions

### D1 CLI 技术栈：Node/TS + npm 分发（bin `and`）

**决策**：`@andops/cli` 用 Node/TS 实现，npm 发布，bin 名为 `and`。

**理由**：与 openspec（Node/TS）技术栈一致，跨平台 npm 分发成熟；团队已有 bun 工具链（TS 原生支持）；命令实现（拷贝文件、写配置）标准库即可，无需重依赖。

**备选**：Python（仓库有 Python 生态但 CLI 分发弱）、Go（单二进制好但团队 CLI 惯例少）——否决。

### D2 命令结构：`and install <target>` / `and update`（参考 openspec init/update）

**决策**：两个命令：
- `and install <target-project>`：目标项目路径为必填，执行全部部署
- `and update`：重跑部署逻辑（覆盖为最新），无需目标参数（复用上次或默认当前目录）

**理由**：install 需要明确目标（AGENTS.md 拷到哪）；update 面向"已装好的环境刷新"，语义上以仓库最新为准。

### D3 command 部署位置与内容

**决策**：command 文件部署到 opencode 全局 `~/.config/opencode/commands/and-<skill>.md`（V2 的 command 发现目录）；内容为 frontmatter（description）+ 正文（指示模型加载对应 skill 并按流程执行）。

**理由**：V2 无 skill slash（not_planned），command 是唯一可靠的 `/and-xxx` 触发入口；全局位置使所有项目可用（与 skills 数组放全局同理）。command 只做"入口"，行为仍在 skill——skill 更新无需重装 command（除非 command 模板本身变更）。

**备选**：直接期望 V2 修复 slash——官方 not_planned，否决。

### D4 skills 数组配置：读改写 opencode.jsonc，幂等

**决策**：CLI 读取 `~/.config/opencode/opencode.json(c)`，检查顶层 `skills` 数组是否含 AndOps 仓库 `skills/` 路径；含则跳过，不含则追加后写回。仓库路径在安装时解析（默认 `D:/code/myagents.md/skills`，可用 `--repo` 覆盖）。

**理由**：JSONC 需保注释——直接字符串级安全插入（不整体重序列化，避免毁掉用户注释/尾逗号）；幂等避免重复添加。

### D5 多 agent 扩展：目标适配器接口

**决策**：命令接受可选 `--target <agent>`（默认 `opencode`）。部署逻辑按 target 分派到适配器；当前仅实现 opencode 适配器，其余报"暂不支持"。

**理由**：预留未来 Claude Code / Codex 支持，不阻塞当前 opencode-only；符合"现在只支持 opencode，保留扩展"的决策。

### D6 command 模板与 skill 注册清单

**决策**：CLI 内置 skill 注册清单（当前：`and-worktree-manage`；后续随 `and-xxx` 命名体系扩展），从清单生成 command。命令模板放 `cli/templates/command.md`（含占位符），避免模板逻辑散在代码里。

**理由**：注册清单单一权威，新增 skill 只改清单；模板与代码分离便于调整 command 文案。

## Risks / Trade-offs

- [V2 slash 未来若实现，command 与 slash 双入口并存] → command 与 skill slash 不冲突（slash 忽略时 command 兜底），无破坏
- [JSONC 字符串插入破坏格式] → 仅追加数组项，不重序列化；写入前备份原文件，失败可回滚
- [AGENTS.md 覆盖目标项目既有内容] → 确认提示兜底（spec 已要求），拒绝则跳过该项继续其余
- [全局 command 不随仓库分发，团队需各自跑 install] → 正是 CLI 存在意义（一键安装），README 说明
- [注册清单与 skill 目录漂移] → 清单为单一权威，`and update` 以清单为准重新生成

## Migration Plan

1. apply：创建 `cli/` 包骨架（package.json、src/、templates/），实现 install/update
2. 本地 `npm link` 或全局安装验证 `and install` 到测试目录
3. 正式发布 npm 包（`@andops/cli`），团队 `npm i -g` + `and install <project>`
4. 回滚：删除 command 文件、恢复 AGENTS.md 备份、移除 skills 数组项（CLI 可提供 `and uninstall` 留作未来）

## Open Questions

无——技术栈、命令结构、部署位置、扩展接口均已确认。
