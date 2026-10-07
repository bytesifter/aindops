# Tasks

## 1. 声明式重构（内容）

- [x] 1.1 `skills/and-verify/SKILL.md`：删「执行步骤 Step0..7」→ 换「目标 / 执行入口 / 入参 / 安全红线 / 需要做的事 / 停止」六节；验证：文件含六节标题、无「执行步骤」节
- [x] 1.2 `skills/and-integrate/SKILL.md`：同上重构；验证：同上
- [x] 1.3 `skills/and-dev-governance/SKILL.md`：同上重构；验证：同上
- [x] 1.4 三 skill 的 `references/*-standards.md`：把「逐步骤流程」口径改为「终态 + 义务」口径（保留判据/规则）；验证：无"先…再…"式指令流程，义务可对应 SKILL 的清单

## 2. 入参 · 档位 · 安全红线

- [x] 2.1 三 `SKILL.md` 各增「入参」节：参数（`layers`/`only`/`idle_days`+`recycle_scope`）+ 档位（`delivery`/`smoke`；`apply`/`report-only`）+ 默认三级来源；验证：三文件均含入参节
- [x] 2.2 档位差异写入 `references/*-standards.md`（含 `smoke` 不改安全红线）；验证：档位差异表落地，与 design D3 一致
- [x] 2.3 新增安全红线共享块（`skills/_shared/references/`，新增文件或并入 `deploy-contract.md`）；三 skill 指针引用；验证：三 skill 均指针引用同一块，块内含「部署经项目入口·禁直连 k8s·不可逆确认·只写自己域」

## 3. 默认值迁移

- [x] 3.1 `norms/agents-defaults.yaml`：删除 `governance:` 段（`session_idle_days`）；验证：文件不再含 `session_idle_days`
- [x] 3.2 `and-dev-governance`（声明与 standards）写明 `idle_days` 的默认（skill 默认）+ 可经项目声明面覆盖；验证：不再指向 `agents-defaults.yaml`
- [x] 3.3 `skills/_shared/references/{gate-contract,classify-contract}.md`：`--idle-days` 默认来源表述改为 skill 默认/项目声明面；验证：不再指向 `agents-defaults.yaml`

## 4. 报告模板

- [x] 4.1 新增 `and-qualify` 分层测试报告模板至 `skills/_shared/templates/`；验证：文件存在，含 unit/系统内/e2e 分层小节 + 摘要/明细两层
- [x] 4.2 `integration-report.md` / `governance-report.md`：统一头部元信息（时间/应用/执行入口/标准版本/档位）+ 摘要/明细分层；验证：三模板头部字段一致
- [x] 4.3 同步 `.opencode/skills/_shared/templates/`；验证：与 `skills/` 版逐行一致

## 5. 项目声明面

- [x] 5.1 新增 `.opencode/andops.yaml`（约定文件 + 示例键：`deploy.entry` / `env.seed` / `test.{unit,integration,e2e}` / `skills.<name>.<param>`）；验证：文件存在且键齐全
- [x] 5.2 `skills/_shared/references/deploy-contract.md`：把「项目声明的部署入口」指向 `.opencode/andops.yaml`；验证：文本一致
- [x] 5.3 三 skill 的入参默认来源指向 `andops.yaml`；验证：与 5.1 键名一致

## 6. 标识改名（五处对齐）

- [x] 6.1 `git mv skills/and-verify skills/and-qualify` 并改 `SKILL.md` name；验证：目录名 == name
- [x] 6.2 `git mv skills/and-integrate skills/and-admit` 并改 name；验证：同上
- [x] 6.3 `git mv skills/and-dev-governance skills/and-tidy` 并改 name；验证：同上
- [x] 6.4 `git mv openspec/specs/and-verify|and-integrate|and-dev-governance` → 新 ID（3 个）；验证：spec 内容仅名字变更
- [x] 6.5 `.opencode/commands/and-verify|and-integrate|and-dev-governance.md` → 新名（3 个）；验证：command 名 == skill 名
- [x] 6.6 `.opencode/skills/` 三目录改名 + `_shared` 内容同步；验证：与 `skills/` 逐行一致
- [x] 6.7 全仓替换旧名引用：`AGENTS.md`、`norms/AGENTS-glossary.md`、`norms/AGENTS-docs.md`、`norms/AGENTS-openspec.md`、`docs/ops-skills-manual.md`、`docs/process-vision.md`、`skills/_shared/worktree_*.py`、`skills/and-release/SKILL.md`、`openspec/specs/andops-cli/spec.md`；验证：这些文件无旧名残留

## 7. 清理

- [x] 7.1 删除改名后遗留的旧 command / 旧 skill 目录 / 旧 spec 目录；验证：全仓无 `and-verify`/`and-integrate`/`and-dev-governance` 命名的文件或目录（历史区除外）
- [x] 7.2 清理 `.opencode/skills/` 旧副本残留（僵尸目录）；验证：`.opencode/skills/` 目录集 == `skills/` 目录集

## 8. 校验与集成

- [x] 8.1 旧名终检：`git grep` `and-verify|and-integrate|and-dev-governance`（排除 `openspec/changes/archive/**`、`articles/**`、`dev-notes/**`）= 0；验证：无命中
- [x] 8.2 五处对齐终检：skill 目录名 == SKILL.md name == spec ID == command 名 == `.opencode/skills` 目录名；验证：三组全部一致
- [x] 8.3 双副本一致终检：`skills/**` 与 `.opencode/skills/**` 对应文件无差异；验证：`git diff --no-index` 无输出
- [x] 8.4 `openspec validate restructure-closeout-skills`；验证：通过（`skip_specs`）
