# Proposal

## Why

`@andops/cli` 在真实使用中暴露多项安全与健壮性缺陷：

1. **源仓库自覆盖（P0，已发生事故）**：在 AndOps 源仓库内执行 `and install`（不传 `--repo` 时 `REPO_DEFAULT` 硬编码为 `D:/code/myagents.md`，targetDir 为当前目录），导致 targetDir == repoRoot，源 AGENTS.md 被模板覆盖成"指向自己的指针"。该事故已实际发生（用户已 git 回滚），CLI 无防护。
2. **`REPO_DEFAULT` 硬编码**：路径写死在代码里，仓库改名/不同用户路径变化后失效。
3. **目标目录无有效性校验**：install 直接写当前目录，不检查是否存在/可写/是目录。
4. **写操作无确认门禁**：除 `--yes` 外所有写操作直接执行，误执行即误写。
5. **skills 配置写入后无合法性验证**：正则字符串拼接，可能拼坏 JSON，仅备份不验证。
6. **`--repo` 可信度无校验**：任意路径被当 AndOps 仓库读取模板，模板可含任意内容写入目标。

## What Changes

- **P0 源仓库防护**：install/update 检测 `targetDir == repoRoot` → 报错"这是 AndOps 源仓库，无需 install；请到目标项目目录执行"，SHALL NOT 执行任何写操作
- **P0 目标目录有效性**：install/update 前校验当前目录存在、是目录、可写；不满足则报错停止
- **P1 REPO 来源去硬编码**：`--repo` 缺省时读环境变量 `ANDOPS_REPO`；仍缺失则报错要求提供（不再硬编码默认路径）
- **P1 写操作确认门禁**：无 `--yes` 时，AGENTS.md 生成、skills 配置改写前要求确认
- **P1 skills 写后验证**：skills 数组写入后解析配置 JSON 验证合法，失败则回滚备份
- **P2 `--repo` 可信度**：repoRoot 须含 `cli/templates/AGENTS.md.template` 才视为有效 AndOps 仓库，否则拒绝

## Capabilities

### New Capabilities

<!-- 无 -->

### Modified Capabilities

- `andops-cli`: 增加源仓库防护、目标目录校验、REPO 去硬编码（环境变量）、写操作确认门禁、skills 写后验证、repo 可信度校验

## Impact

- 修改：`cli/src/index.ts`（REPO 解析、源仓库/目标校验、确认门禁）、`cli/src/opencode.ts`（写后验证、模板可信度）
- 修改：`cli/README.md`（`ANDOPS_REPO` 环境变量说明、安全行为）
- 修改：主 spec `openspec/specs/andops-cli/spec.md`（安全需求）
- 不修改：其他 skill、规范正文、模板占位符结构
- 破坏性：`--repo` 不再有默认值——未设 `ANDOPS_REPO` 且未传 `--repo` 时报错（替代原硬编码默认）
