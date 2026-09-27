# Design

## Context

本 change 将 `@andops/cli` 的 AGENTS.md 部署从"拷贝完整规范"改为"指针模板渲染"，并统一 install 执行位置。动机见 proposal.md - Why。现状：`copyAgentsMd` 直接 `fs.copyFile(仓库根 AGENTS.md → 目标)`；install 用位置参数 `<target>`、update 用当前目录，语义不一致；cli/ 无文档。

## Goals / Non-Goals

**Goals:**
- AGENTS.md 部署改为模板渲染（指针式，对齐团队现有 myagent 形态）
- 目标已有 AGENTS.md 时保守中断（防覆盖项目自定义规范）
- install 执行位置统一为方案 A（当前目录为目标）
- 补 cli/README.md 文档，解决"不知道怎么做"

**Non-Goals:**
- 不改 command 部署、skills 数组配置逻辑
- 不处理项目已有 AGENTS.md 的自动迁移（人工处理）
- 不改其他 skill

## Decisions

### D1 模板渲染替代拷贝

**决策**：`copyAgentsMd` 重写为：读 `cli/templates/AGENTS.md.template` → `replaceAll` 占位符 → 写目标 `AGENTS.md`。不再 `fs.copyFile` 仓库根 AGENTS.md。

**理由**：团队项目用指针式（myagent 一行指向用户级规范）；拷贝完整路由表（7094 字节）形态不匹配且与 AndOps 仓库内容耦合。模板渲染生成轻量指针，与 AndOps 仓库路径解耦（改路径只换占位符）。

**备选**：仍拷贝全文——形态不符、内容耦合，否决。

### D2 已有 AGENTS.md 中断

**决策**：目标已存在 AGENTS.md 时，AGENTS.md 步骤报错中断，提示"请人工先处理"，不覆盖不询问。

**理由**：项目可能自定义了规范声明（go-example、py-example）；自动覆盖丢内容风险高。保守中断让 AI/人显式决策，符合"AI 提方案、人拍板"基调。

**备选**：覆盖/保留选择——增加交互复杂度且已有 `--yes` 非交互冲突，否决。

### D3 install 执行位置：方案 A（当前目录为目标）

**决策**：`and install` 不再接受 `<target>` 位置参数，目标项目 = 当前工作目录（`process.cwd()`）。使用方式：`cd <项目> && and install --repo <AndOps>`。

**理由**：与 `and update` 一致（都作用于当前目录），语义统一；像 git 一样"在仓库里操作"；文档好写。批量场景可脚本 `cd` 循环。

**备选**：保留 `<target>` 参数——与 update 不一致、文档复杂，否决（用户明确选方案 A）。

### D4 文档放 cli/README.md

**决策**：新增 `cli/README.md`，含：安装（npm link / npm i -g）、使用（cd 目标 + and install --repo）、AGENTS.md 指针说明、模板自定义、注意事项（已有 AGENTS.md 中断）。

**理由**：文档就近 CLI 代码（cli/ 目录），随包发布；根 README 已介绍仓库整体，cli 细节归 cli/README。

## Risks / Trade-offs

- [模板占位符遗漏导致生成残缺指针] → tasks 含验证：生成文件含 `{{ANDOPS_REPO}}` 替换后的实际路径，无残留占位符
- [已有 AGENTS.md 中断影响批量部署] → 属预期保守行为；批量脚本可先人工清已有文件
- [install 改当前目录目标，旧 `and install <target>` 用法失效] → README 明确新用法；这是方案 A 的预期破坏性变更

## Migration Plan

1. apply：新增模板 + 重写 copyAgentsMd + 改 install 参数模型 + 写 cli/README.md
2. 验证：`cd 测试项目 && and install --repo D:/code/myagents.md` 生成指针 AGENTS.md；已有 AGENTS.md 中断
3. 归档同步主 spec andops-cli
4. 回滚：git 恢复旧 copyAgentsMd；已生成指针可手动还原

## Open Questions

无——模板位置、占位符、执行位置、中断行为、文档位置均已确认。
