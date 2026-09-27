# Design

## Context

本 change 修复 `@andops/cli` 的安全与健壮性缺陷。动机见 proposal.md - Why。最严重事故（已发生）：在 AndOps 源仓库内跑 `and install`，`REPO_DEFAULT` 硬编码导致 targetDir==repoRoot，源 AGENTS.md 被自覆盖成指向自己的指针，用户已 git 回滚。现状代码：index.ts 硬编码 `REPO_DEFAULT`、无源仓库/目标校验、写操作无确认、skills 写后无验证、repo 无可信度检查。

## Goals / Non-Goals

**Goals:**
- 杜绝源仓库自覆盖（P0，防再犯）
- 目标目录有效性校验（P0）
- `--repo` 去硬编码：环境变量 `ANDOPS_REPO`（P1）
- 写操作确认门禁（P1）
- skills 写后 JSON 验证 + 回滚（P1）
- repo 可信度校验（P2）

**Non-Goals:**
- 不改模板占位符结构、不改 skill 行为、不改其他 skill
- 不做跨 worktree 批量、不引入配置框架（env var 足够）

## Decisions

### D1 REPO 来源：环境变量 ANDOPS_REPO，缺省报错

**决策**：`--repo` 缺省时读 `process.env.ANDOPS_REPO`；两者皆缺则报错要求提供，删除硬编码 `REPO_DEFAULT`。

**理由**：仓库路径是用户级可变值（不同机器/改名），硬编码必然失效（已发生）。环境变量简单、跨机器可设、无默认猜测。

**备选**：配置文件（~/.config/andops/config.json）——多一层，暂不需要；自动探测——npm 全局安装后无法从安装位置推出仓库路径，否决。

### D2 源仓库防护：targetDir == repoRoot 拒绝

**决策**：install/update 在 deploy 前比较 `path.resolve(targetDir)` 与 `path.resolve(repoRoot)`，相等则报错停止。

**理由**：这是已发生事故的直接修复——在源仓库跑 install 语义不成立（源不需要指向自己的指针），且会覆盖源路由表。

### D3 目标目录有效性：存在/目录/可写

**决策**：deploy 前校验 `fs.access`（存在）、`stat.isDirectory`、可写；不满足则报错。

**理由**：install 以当前目录为目标，若不校验，误在非项目/只读目录执行会产生部分写入或报错混乱。

### D4 写操作确认门禁：无 --yes 时逐写确认

**决策**：AGENTS.md 生成、skills 配置改写两个写操作前，无 `--yes` 时请求确认；`--yes` 跳过。

**理由**：install 有副作用（写目标项目 + 改全局配置），确认门禁防误执行；`--yes` 保留给脚本化场景。

### D5 skills 写后验证：解析失败回滚

**决策**：skills 写入后，用 `JSON.parse` 验证配置（先剥 JSONC 注释或解析到 skills 字段）；失败则从 `.bak` 恢复并报错。

**理由**：正则字符串拼接可能拼坏 JSON，写后验证 + 回滚保证配置不损坏。

### D6 repo 可信度：含模板才有效

**决策**：deploy 前确认 repoRoot 含 `cli/templates/AGENTS.md.template`；不含则拒绝。

**理由**：模板从 repoRoot 读取并写入目标项目，若 repoRoot 是任意路径（误传/恶意），模板内容不可信。校验标志文件（AGENTS.md.template）作为"这是有效 AndOps 仓库"的信号。

## Risks / Trade-offs

- [移除默认 repo 破坏旧用法] → 属预期破坏性变更；README 说明 `ANDOPS_REPO` 环境变量；CI/脚本需显式传 `--repo`
- [确认门禁影响脚本化] → `--yes` 保留；文档强调非交互场景加 `--yes`
- [JSONC 解析难度] → 验证用宽松策略（剥离注释后 parse 到 skills 字段）或仅验证 skills 数组结构；若 parse 复杂，退化为"写后重新读回 skills 字段存在"的轻量验证

## Migration Plan

1. apply：改 index.ts（REPO 解析、源仓库/目标校验、确认门禁）+ opencode.ts（写后验证、可信度）+ README（ANDOPS_REPO 说明）
2. 验证：C1-C7 重跑 + 新增安全 case（源仓库拒绝、env 缺失报错、写后回滚）
3. 归档同步主 spec andops-cli
4. 回滚：git 恢复代码；`ANDOPS_REPO` 环境变量可随时移除

## Open Questions

无——REPO 来源、源仓库防护、目标校验、确认门禁、写后验证、可信度均已确认。
