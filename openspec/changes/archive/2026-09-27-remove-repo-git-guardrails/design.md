# Design

## Context

本 change 移除 myagents.md 仓库的 git 守卫机制并重写 `.gitignore`。动机与范围见 proposal.md - Why / What Changes。当前仓库状态：`.gitignore` 为白名单准入制（`*` + 例外），`.githooks/` 含 pre-commit 白名单检查、check-spec-consistency.sh（15 条机械检查）及测试脚本，README 三处章节描述白名单与 hook 安装。仓库 openspec 治理活跃（6 个完成 change + 5 个 audit/validate 类 skill 行为 spec），规范质量已有 `audit-norms` 等 AI 审计技能承接。

## Goals / Non-Goals

**Goals:**
- 仓库回归常规 git 姿态：排除制 `.gitignore`，无白名单、无强制 hook。
- 敏感文件防护不丢：`.gitignore` 排除 `.opencode/` 与常见敏感模式。
- 规范质量守卫不丢：由"每次提交机械检查"转为"AI 按需语义审计"（audit-norms 等，已存在）。

**Non-Goals:**
- 不新建替代 hook（本 change 明确接受"无自动 hook"的姿势）。
- 不修改 audit-norms 等审计技能（它们是既有承接者，本 change 不触碰）。
- 不涉及任何项目代码（myagent 等）或 openspec/specs 行为契约。

## Decisions

### D1 删除整个 `.githooks/`，不保留任何替代 hook

**决策**：删除 `.githooks/` 下全部 3 个文件（pre-commit、check-spec-consistency.sh、test-check-spec-consistency.sh），不新建替代。
**理由**：`.githooks/` 内含两种守卫——白名单检查（安全）与规范自一致性检查（质量）。安全守卫由新 `.gitignore` 排除制承接；质量守卫由 audit-norms 等 AI 审计技能承接（其八维度覆盖并超越 15 条机械检查，且能判语义项）。保留任何 hook 都重新引入"自动机械守卫"这一被取代的模式。
**备选**：pre-commit 改跑 check-spec-consistency.sh——延续机械守卫模式，与 AI 审计定位相悖，否决。

### D2 `.gitignore` 由准入制改排除制

**决策**：重写 `.gitignore`，保留对 `.opencode/`（opencode 配置 + node_modules，工具依赖不进库）的排除，新增 `node_modules/`、敏感模式（`.env*`、`*.pem`、`*.key`、`credentials*`）、Python 缓存（`__pycache__/`、`*.pyc`）、`temp/`、`*.log`、`.DS_Store` 等常规排除项。
**理由**：仓库从"只收 AGENTS*/README/技能"变为常规开放仓库（后续将纳入 `docs/` 等文档），需以排除制管理；敏感模式接住原白名单的"防敏感"初衷。
**备选**：保留 `*` 白名单并仅加 `docs/` 例外——与"回归常规仓库"目标相悖，否决。

### D3 README 重写三处

**决策**：README 移除"仓库约束"白名单清单、"首次使用配置"中 hook 安装步骤、"协作约定"中白名单绕过与新增条目规则；如仍有可表述的约束（如 `.opencode/` 不进库）以常规说明承载。
**理由**：README 是白名单机制的宣传面，机制退役后相关内容即过期。
**备选**：保留 README 描述但标注过期——留下误导，否决。

### D4 顺带清理 AGENTS-project.md 过期示例

**决策**：AGENTS-project.md 工具依赖举例中 `.githooks/` 提及移除（该处仅作"工具依赖目录"示例，非硬引用）。
**理由**：删除 `.githooks/` 后该示例指向不存在的目录，属事实性过期。
**备选**：不动——保留过期示例，审计时被标"示例失效"，否决。

## Risks / Trade-offs

- [移除自动 hook 后规范结构漂移无提交时把关] → 由 audit-norms / audit-design-system 按需语义审计承接；AI 编码流程中写规范者本应遵循 AGENTS.md 自检，属可接受降级。
- [常规 .gitignore 可能漏掉某类敏感文件] → 排除清单覆盖常见敏感模式（.env/pem/key/credentials）；git 历史追溯与团队纪律兜底。
- [README 精简后"仓库只收哪些"信息消失] → 改为"仓库包含什么"的正面描述，语义等价且更常规。

## Migration Plan

1. 删除 `.githooks/`（3 个文件）。
2. 重写 `.gitignore`（排除制）。
3. 重写 README 三处章节。
4. 清理 AGENTS-project.md 过期示例。
5. 验证：`git add` 任意合规文件 + `git commit` 不被白名单 hook 拒绝；`git check-ignore` 抽查 `.opencode`、`node_modules`、`.env` 命中排除。

## Open Questions

无。
