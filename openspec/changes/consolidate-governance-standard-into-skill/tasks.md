# Tasks

## 1. 治理标准迁移进 skill 内部

- [x] 1.1 新建 `skills/and-worktree-governance/references/governance-standards.md`：迁移 `norms/AGENTS-worktree-governance.md` 全文（双信号模型 / 固化 / 清理 / 回收 / change 门控 / 合并边界 / 停止纪律 / 报告要求），统一模态为 `[必须]/[禁止]/[推荐]` 清除全部 SHALL/MUST，保留「最后更新 / 版本」元数据并递增版本。验证：文件存在，正文无 SHALL/MUST，含八节结构
- [x] 1.2 在 standards 中内置默认值常量：`session_idle_days`（默认 15）与报告目录（默认 `dev-notes/governance`），标注「执行时经 `--idle-days` 等参数手动输入覆盖」。验证：standards 含默认值小节且不引用 agents-defaults.yaml

## 2. SKILL.md 与引用改向

- [x] 2.1 重写 `skills/and-worktree-governance/SKILL.md`：治理标准权威源由「经 AGENTS.md §二 抽取 ./norms/AGENTS-worktree-governance.md」改为「skill 内部 references/governance-standards.md」；默认值来源改为 skill 内置 + 执行时输入覆盖（`session_idle_days` 默认 15 内置，`--idle-days` 参数保留）。验证：SKILL.md 无 `./norms/AGENTS-worktree-governance` 引用，权威源声明指向 references/governance-standards.md
- [x] 2.2 重写 `skills/and-worktree-governance/references/norm-extraction.md`：由「运行时抽取外部规范」改为「skill 内部标准引用说明」，抽取链改为 skill 内 standards 定位。验证：文件无「经项目根 AGENTS.md §二」外部定位描述
- [x] 2.3 更新 `AGENTS.md` §二 触发层：移除 `AGENTS-worktree-governance.md` 行，治理标准条目改为指向 skill 内部 standards（或直接移除，注明治理标准属 skill 私有不进规范路由表）。验证：§二 触发层表无 AGENTS-worktree-governance 文件名残留
- [x] 2.4 更新 `norms/AGENTS-docs.md` §1.8：`dev-notes/governance/` 子域规则引用由 `./norms/AGENTS-worktree-governance.md` §八 改指 skill 内 `references/governance-standards.md`。验证：AGENTS-docs.md 无 AGENTS-worktree-governance 引用残留

## 3. 规范文件与默认值清理

- [x] 3.1 删除 `norms/AGENTS-worktree-governance.md`。验证：文件不存在，全仓 grep `AGENTS-worktree-governance` 仅剩历史产物（dev-notes/governance/ 报告、openspec/changes/archive/）与 .opencode/commands 说明
- [x] 3.2 移除 `norms/agents-defaults.yaml` 的 `worktree_governance` 段。验证：defaults.yaml 无 worktree_governance 键，且无规范/技能引用该段

## 4. spec 指针化

- [x] 4.1 应用本 change delta：`openspec/specs/and-worktree-governance/spec.md` 删除 17 条需求正文，替换为「行为标准权威指针」需求（采用声明 + 指向 skill 内 references/governance-standards.md），保留 Purpose 并注明「行为标准唯一权威见 skill 内部」。验证：spec.md 仅含采用声明与指针需求，无行为规则正文
- [x] 4.2 运行 `openspec validate --all` 确认全绿。验证：validate 无报错

## 5. 副本清理与集成验证

- [x] 5.1 删除 `.opencode/skills/` 副本（跟随 master 单一来源化，`and-skills-single-source` 已确立 `skills/` 为唯一权威源）：`and-worktree-governance/` 副本不再同步，`.opencode/skills/` 仅保留 openspec-* 官方 skill 与 `_shared` 保留文件（worktree_ops_gate.py / skill_cache.py）。验证：`.opencode/skills/` 下无 and-* 目录，治理标准唯一权威在 `skills/`
- [x] 5.2 集成验证：在无 norms/agents-defaults.yaml 的空目录模拟 skill 复制，运行 skill 入口 dry-run（或 Step 1 盘点），确认自包含可执行不因规范缺失卡死。验证：dry-run 无「治理规范缺失」停止；`.opencode/skills/` 不再承载 and-*（单一来源化一致）
