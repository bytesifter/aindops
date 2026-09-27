# Design

## Context

本 change 将团队规范中心从 `myagents.md` 更名为 **AndOps**（AI Native for DevOps）。动机见 proposal.md - Why。约束：纯品牌/文档改名（skip_specs），不改任何 skill 行为契约、不改历史 change 记录。

## Goals / Non-Goals

**Goals:**
- README / docs / 根 AGENTS.md 中的项目自称统一为 AndOps
- 明确"当前仓库内改名 vs 仓库外目录/远端改名"的边界

**Non-Goals:**
- 本 change 不改本地目录名与 git 远端名（环境操作，用户手动）
- 本 change 不改历史 change 文档中的 myagents.md 引用（保留历史）
- 本 change 不做 skill 重命名（`and-xxx` 属独立 change rename-skills-and）

## Decisions

### D1 改名范围：仓库内文档自称，不含历史 change

**决策**：仅改"当前项目自称"的文档（README、docs/、根 AGENTS.md 如含自称）；历史 change（`openspec/changes/*`）中的 myagents.md 引用一律保留。

**理由**：历史文档记录当时事实，篡改破坏可审计性；当前自称才是品牌载体。

### D2 仓库外改名边界：目录 + 远端，用户手动处理

**决策**：本地目录 `D:/code/myagents.md` 与 git 远端 `bytesifter/myagents.md.git` 的改名不在本 change；README 增加迁移说明，提示改名后其他项目 `AGENTS.md` 指针与 opencode 配置 `references.agents.path`（当前指向 `D:/code/myagents.md`）需同步。

**理由**：目录/远端改名是环境级操作，涉及引用方联动（其他项目指针、opencode references），无法在仓库 change 内完成；先文档统一，再环境改名，顺序清晰。

### D3 命名体系一致性

**决策**：改名与 `and-xxx` skill 命名、`@andops/cli` 工具命名共用同一品牌语义：AndOps = AI Native for DevOps（A·N·D）。

**理由**：品牌、命令前缀（`and install`）、skill 前缀（`and-*`）、CLI 包名（`@andops/cli`）保持一致，避免碎片化。

## Risks / Trade-offs

- [文档改名后目录未改，出现"README 叫 AndOps、路径还是 myagents.md"的中间态] → 明确告知这是分两步的既定顺序（先文档后环境），README 注明"目录改名后本段可删"
- [其他项目引用 D:/code/myagents.md 指针失效] → README 迁移说明列出受影响点（项目 AGENTS.md 指针、opencode references），目录改名时逐项更新
- [搜索残留 myagents.md] → apply 阶段任务含全文扫描，区分"当前自称"（改）与"历史/示例引用"（留）

## Migration Plan

1. apply：更新 README 标题/描述、docs/process-vision.md 自称、根 AGENTS.md（如含）、其他当前文档自称
2. apply 后用户手动（仓库外）：目录改名 + 远端改名 + 引用方同步（按 README 迁移说明）
3. 回滚：git 历史可恢复文档原名；目录改名未发生前无额外回滚

## Open Questions

无——改名范围与边界已定。
