# Proposal

## Why

仓库的 git 守卫机制已失去存在意义。白名单机制（`.gitignore` 的 `*`+白名单 + `.githooks/pre-commit` 的 `ALLOWED_PATTERNS`）最初是为了保护 opencode 配置目录中的敏感信息不进版本库；现在敏感信息不再置于该目录，白名单失去保护对象。同时 `.githooks/check-spec-consistency.sh`（15 条 grep/awk 机械检查）在 AI 编码时代已显薄弱——其全部检查项基本是 `audit-norms` 等 AI 审计技能八维度中"确定性脚本项"的弱小子集，而 AI 审计还能判定机械脚本无法覆盖的语义项（内部一致性、边界冲突等）。规范质量应从"每次提交的机械 grep"转向"AI 按需语义审计"。

## What Changes

- **删除 `.githooks/`**：`pre-commit`（白名单检查）、`check-spec-consistency.sh`（15 条规范自一致性机械检查）、`test-check-spec-consistency.sh`。
- **重写 `.gitignore`**：由"白名单准入制"（`*` + 例外）改为"常规排除制"——排除 `.opencode/`、`node_modules/`、敏感文件模式（`.env*`、`*.pem`、`*.key`、`credentials*`）、Python 缓存（`__pycache__/`、`*.pyc`）、`temp/`、`*.log` 等。
- **更新 `README.md`**：移除"仓库约束"白名单清单、"首次使用配置"中 `git config core.hooksPath .githooks` 安装步骤、"协作约定"中白名单绕过规则；改为常规仓库描述。
- **清理过期示例**：`AGENTS-project.md` 工具依赖举例中残留的 `.githooks/` 提及（非硬引用，顺带修正）。
- **BREAKING**：仓库不再有提交白名单与自动 pre-commit hook；`git config core.hooksPath .githooks` 配置失效，任何文件（未命中 .gitignore）均可正常提交。

## Capabilities

### New Capabilities

无。

### Modified Capabilities

无。

> 本 change 为仓库治理/配置变更，不涉及任何行为 spec 变更；按 `AGENTS.md` §六.9（规范/配置变更走 `skip_specs`，`openspec/specs` 仅保留 skill 行为契约）在 `.openspec.yaml` 声明 `skip_specs: true`。

## Impact

- **删除**：`.githooks/`（3 个文件）。
- **修改**：`.gitignore`（重写）、`README.md`（三处章节）、`AGENTS-project.md`（一处示例）。
- **系统/环境**：无运行系统影响；git 提交不再被 hook 拦截，提交流程回归常规。
- **测试**：机制移除本身即验收——验证删除 `.githooks/` 后 `git add` 任意合规文件并 `git commit` 不再被白名单 hook 拒绝；`.gitignore` 排除项可用 `git check-ignore` 抽查。
